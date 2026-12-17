// Light / dark theme.
//
// The theme is a "dark" class on <html>. index.html sets it before the page
// is drawn; this file lets the theme button change it and lets components
// (such as charts, which need real colour values) know which theme is on.

import { useSyncExternalStore } from 'react'

const KEY = 'investmind-theme'
const root = document.documentElement

export function setTheme(theme) {
  root.classList.toggle('dark', theme === 'dark')
  try {
    localStorage.setItem(KEY, theme)
  } catch {
    // Private browsing can block storage; the theme still changes for now.
  }
}

// Re-render when the class on <html> changes.
function subscribe(onChange) {
  const observer = new MutationObserver(onChange)
  observer.observe(root, { attributes: true, attributeFilter: ['class'] })
  return () => observer.disconnect()
}

export function useIsDark() {
  return useSyncExternalStore(subscribe, () => root.classList.contains('dark'))
}
