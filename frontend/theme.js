const STORAGE_KEY = 'theme';

const MOON_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8Z"/></svg>';
const SUN_ICON  = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2.5v2.5M12 19v2.5M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M2.5 12H5M19 12h2.5M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>';

/**
 * Reads the saved theme from localStorage and applies it to <html>
 * before first paint. Call this as early as possible on each page.
 */
export function initTheme() {
  const saved = localStorage.getItem(STORAGE_KEY);
  const theme = saved === 'dark' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', theme);
  return theme;
}

/**
 * Wires a button element to toggle between light and dark themes,
 * persists the choice to localStorage, and swaps the icon (moon ⇄ sun).
 */
export function wireThemeToggle(button) {
  if (!button) return;

  const sync = () => {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    button.innerHTML = isDark ? SUN_ICON : MOON_ICON;
    button.title = isDark ? 'Switch to light mode' : 'Switch to dark mode';
  };

  sync();

  button.addEventListener('click', () => {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const next = isDark ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem(STORAGE_KEY, next);
    sync();
  });
}
