const FADE_OUT_MS = 200;
const STYLE_ID = 'page-transition-styles';

const TRANSITION_CSS = `
  body {
    opacity: 0;
    transition: opacity 0.3s ease;
  }
  body.loaded {
    opacity: 1;
  }
`;

function injectStyles() {
  if (document.getElementById(STYLE_ID)) return;
  const style = document.createElement('style');
  style.id = STYLE_ID;
  style.textContent = TRANSITION_CSS;
  document.head.appendChild(style);
}

function fadeIn() {
  // Double rAF: lets the browser paint the initial opacity:0 state
  // before the 'loaded' class flips it, so the transition actually runs.
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      document.body.classList.add('loaded');
    });
  });
}

function isInternalHtmlLink(anchor) {
  if (!anchor || !anchor.href) return false;
  if (anchor.target && anchor.target !== '_self') return false;
  if (anchor.hasAttribute('download')) return false;

  let url;
  try {
    url = new URL(anchor.href, window.location.href);
  } catch (_) {
    return false;
  }

  if (url.origin !== window.location.origin) return false;
  return /\.html(?:[?#]|$)/i.test(url.pathname);
}

function wireLinkInterception() {
  document.addEventListener('click', (e) => {
    if (e.defaultPrevented || e.button !== 0) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;

    const anchor = e.target.closest('a');
    if (!isInternalHtmlLink(anchor)) return;

    e.preventDefault();
    const destination = anchor.href;

    document.body.classList.remove('loaded');
    setTimeout(() => {
      window.location.href = destination;
    }, FADE_OUT_MS);
  });
}

/**
 * Sets up the shared page-fade transition: injects the fade CSS,
 * fades the body in on load, and intercepts internal .html link
 * clicks to fade out before navigating.
 */
export function init() {
  injectStyles();
  fadeIn();
  wireLinkInterception();
}
