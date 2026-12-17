"""
API endpoint for the news page: the latest news for every company, read
from saved analyses. Nothing here searches the web; news is only searched
while an analysis runs (see agents/news.py).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.news import CompanyNews
from app.services.research_store import latest_news

router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("", response_model=list[CompanyNews])
def read_news(db: Session = Depends(get_db)) -> list[CompanyNews]:
    """Each company's news from its latest analysis, newest analysis first."""
    return latest_news(db)
