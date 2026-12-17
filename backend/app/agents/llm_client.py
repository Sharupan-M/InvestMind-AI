"""
The one place in the app that talks to Google Gemini.

All three agents (Bull, Bear, Judge) call `generate_structured()`. It sends
a prompt and asks Gemini to answer as JSON matching a Pydantic model, then
validates the answer. The agents therefore always get a proper Python
object back, never free text they would have to parse.

Errors are turned into three clear exception types so the rest of the app
can react to each:
    LLMNotConfiguredError -> API key or model missing from .env
    LLMRequestError       -> Gemini could not be reached or refused (after retries)
    LLMResponseError      -> Gemini answered, but not in the requested shape
"""

import logging
import time
from typing import TypeVar

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from app.config import settings
from app.schemas.news import SearchSupport, WebSearchResult, WebSource

logger = logging.getLogger(__name__)


def _timeout_errors() -> tuple[type[Exception], ...]:
    """The timeout exception classes the SDK may raise.

    The SDK sends requests with either `httpx` or its fork `httpx2`. Their
    classes are separate, so both must be caught (the SDK does the same).
    """
    classes = []
    for name in ("httpx", "httpx2"):
        try:
            classes.append(__import__(name).TimeoutException)
        except ImportError:
            pass
    return tuple(classes)


TIMEOUT_ERRORS = _timeout_errors()

# "T" stands for "whichever Pydantic model the caller asks for". It lets
# generate_structured(response_model=BullCase) return a BullCase.
T = TypeVar("T", bound=BaseModel)

# Retry on rate limits (429) and temporary server problems (5xx), not on
# mistakes in our own request (other 4xx), which would fail again anyway.
RETRYABLE_STATUS_CODES = [408, 429, 500, 502, 503, 504]

# When the main model still fails with one of these after its retries, the
# fallback model is tried: overloaded (429/5xx) or retired (404) models.
FALLBACK_STATUS_CODES = {404, *RETRYABLE_STATUS_CODES}


class LLMError(Exception):
    """Base class for every Gemini-related problem."""


class LLMNotConfiguredError(LLMError):
    """The API key or model name is missing."""


class LLMRequestError(LLMError):
    """The request failed: network problem, bad key, rate limit, outage."""


class LLMQuotaError(LLMRequestError):
    """Every model refused with 429: the API key's usage limit is used up."""


class LLMResponseError(LLMError):
    """Gemini replied, but the reply was empty, blocked or not valid JSON."""


class GeminiClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        fallback_model: str | None = None,
        *,
        temperature: float = 0.2,
        timeout_seconds: int = 60,
        attempts: int = 2,
        client: genai.Client | None = None,
    ):
        """
        api_key / model default to the values in backend/.env.
        temperature: 0 = most predictable, 1+ = more creative. Analysis should
                     be consistent, so it is kept low.
        timeout_seconds / attempts: a normal call takes 10-30 s. These limits
                     stop an overloaded model from blocking a research run
                     for many minutes before the fallback is tried.
        client: tests pass a fake client here so no real API call is made.
        """
        self.model = model or settings.gemini_model
        self.fallback_model = fallback_model or settings.gemini_fallback_model
        self.temperature = temperature
        self.last_model_used: str | None = None  # recorded in reports later
        # Set when the main model is overloaded or gone. Later calls on this
        # client (the rest of one research run) then go straight to the
        # fallback instead of waiting for the busy model again.
        self.main_model_failed = False

        if client is None:
            api_key = api_key or settings.gemini_api_key
            if not api_key:
                raise LLMNotConfiguredError("GEMINI_API_KEY is not set in backend/.env")
            if not self.model:
                raise LLMNotConfiguredError("GEMINI_MODEL is not set in backend/.env")
            client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(
                    timeout=timeout_seconds * 1000,  # the SDK uses milliseconds
                    retry_options=types.HttpRetryOptions(
                        attempts=attempts,
                        http_status_codes=RETRYABLE_STATUS_CODES,
                    ),
                ),
            )
        self._client = client

    def generate_structured(
        self,
        *,
        system_instruction: str,
        prompt: str,
        response_model: type[T],
    ) -> T:
        """Ask Gemini a question and get back a validated `response_model`.

        system_instruction: the agent's role and rules ("You are a Bear Analyst...").
        prompt:             the actual task and data for this request.
        response_model:     the Pydantic class the answer must match.
        """
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=self.temperature,
            response_mime_type="application/json",
            response_schema=response_model,  # Gemini must follow this shape
        )

        response = self._call_with_fallback(prompt, config)
        text = response.text
        if not text:
            raise LLMResponseError(
                f"Gemini returned no text (finish reason: {_finish_reason(response)})"
            )

        # Validate even though we asked for this schema: the model could
        # still return something incomplete, e.g. when cut off by a length limit.
        try:
            return response_model.model_validate_json(text)
        except ValidationError as error:
            raise LLMResponseError(
                f"Gemini's answer did not match {response_model.__name__} "
                f"(finish reason: {_finish_reason(response)}): {error}"
            ) from error


    def search_web(self, *, system_instruction: str, prompt: str) -> WebSearchResult:
        """Ask Gemini to answer using Google Search ("grounding").

        Returns the answer text together with the web pages Google Search
        returned and which part of the text each page supports, so the
        caller can keep only statements that have a real source.
        """
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=self.temperature,
            tools=[types.Tool(google_search=types.GoogleSearch())],
        )
        response = self._call_with_fallback(prompt, config)
        if not response.text:
            raise LLMResponseError(
                f"Gemini returned no text (finish reason: {_finish_reason(response)})"
            )
        return _search_result(response)

    def _call_with_fallback(
        self, prompt: str, config: types.GenerateContentConfig
    ) -> types.GenerateContentResponse:
        """Try the main model; if it is overloaded or gone, try the fallback."""
        has_fallback = bool(self.fallback_model) and self.fallback_model != self.model
        if has_fallback and self.main_model_failed:
            models = [self.fallback_model]
        elif has_fallback:
            models = [self.model, self.fallback_model]
        else:
            models = [self.model]

        failures = []
        quota_errors = 0
        for model in models:
            started = time.monotonic()
            try:
                response = self._client.models.generate_content(
                    model=model, contents=prompt, config=config
                )
                logger.info("Gemini %s answered in %.1fs", model, time.monotonic() - started)
                self.last_model_used = model
                return response
            except errors.APIError as error:
                failures.append(f"{model}: {error.code} {error.message}")
                quota_errors += error.code == 429
                logger.warning("Gemini %s failed after %.1fs: %s %s", model,
                               time.monotonic() - started, error.code, error.message)
                if error.code not in FALLBACK_STATUS_CODES:
                    break  # e.g. a bad API key: another model would fail too
                self._note_failure(model)
            except TIMEOUT_ERRORS as error:
                # Too slow, probably overloaded: the fallback may be faster.
                failures.append(f"{model}: timed out ({type(error).__name__})")
                logger.warning("Gemini %s timed out after %.1fs", model,
                               time.monotonic() - started)
                self._note_failure(model)
            except Exception as error:  # network errors, ...
                failures.append(f"{model}: {type(error).__name__}: {error}")
                logger.warning("Gemini %s failed: %s", model, error)
                break  # the network is down for every model

        message = "Gemini request failed. " + " | ".join(failures)
        if quota_errors and quota_errors == len(failures):
            raise LLMQuotaError(message)
        raise LLMRequestError(message)

    def _note_failure(self, model: str) -> None:
        if model == self.model and self.fallback_model and not self.main_model_failed:
            self.main_model_failed = True
            logger.warning("Using the fallback model %s for the rest of this run",
                           self.fallback_model)


def _finish_reason(response: types.GenerateContentResponse) -> str:
    """Why Gemini stopped writing, e.g. STOP (normal), MAX_TOKENS or SAFETY."""
    try:
        return response.candidates[0].finish_reason.name
    except (AttributeError, IndexError, TypeError):
        return "unknown"


def _search_result(response: types.GenerateContentResponse) -> WebSearchResult:
    """Copy what we need out of the SDK's grounding metadata."""
    try:
        metadata = response.candidates[0].grounding_metadata
    except (AttributeError, IndexError, TypeError):
        metadata = None
    if metadata is None:
        return WebSearchResult(text=response.text)

    # Keep one entry per chunk, in order: supports refer to chunks by
    # position. A chunk that is not a web page gets an empty uri and is
    # ignored later.
    sources = [
        WebSource(title=chunk.web.title or "", domain=chunk.web.domain or "",
                  uri=chunk.web.uri or "")
        if chunk.web is not None else WebSource(uri="")
        for chunk in metadata.grounding_chunks or []
    ]
    supports = [
        SearchSupport(text=support.segment.text or "",
                      source_indices=list(support.grounding_chunk_indices or []))
        for support in metadata.grounding_supports or []
        if support.segment is not None
    ]
    return WebSearchResult(text=response.text, sources=sources, supports=supports,
                           queries=list(metadata.web_search_queries or []))
