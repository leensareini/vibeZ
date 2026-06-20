const API_BASE_DEFAULT = 'http://127.0.0.1:8000';

/**
 * Wires up the shared bottom-navigation bar markup that's duplicated on
 * every page: the search overlay (open/close/run search) and the
 * notifications unread red-dot. `getToken` must return a fresh ID token.
 */
export function wireBottomNav({ getToken, apiBase = API_BASE_DEFAULT } = {}) {
  wireSearchOverlay(apiBase, getToken);
  checkUnreadNotifications(apiBase, getToken);
}

function wireSearchOverlay(apiBase, getToken) {
  const btn      = document.getElementById('bn-search-btn');
  const overlay  = document.getElementById('bn-search-overlay');
  const closeBtn = document.getElementById('bn-search-close');
  const input    = document.getElementById('bn-search-input');
  const results  = document.getElementById('bn-search-results');
  if (!btn || !overlay || !input || !results) return;

  let timer = null;

  const open = () => {
    overlay.classList.add('open');
    input.value = '';
    results.innerHTML = '';
    setTimeout(() => input.focus(), 50);
  };
  const close = () => overlay.classList.remove('open');

  btn.addEventListener('click', open);
  if (closeBtn) closeBtn.addEventListener('click', close);
  overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && overlay.classList.contains('open')) close();
  });

  input.addEventListener('input', () => {
    const q = input.value.trim();
    clearTimeout(timer);
    if (!q) { results.innerHTML = ''; return; }
    timer = setTimeout(() => runSearch(q), 300);
  });

  async function runSearch(query) {
    try {
      const res = await fetch(`${apiBase}/api/users/search/?q=${encodeURIComponent(query)}`, {
        headers: { Authorization: `Bearer ${await getToken()}` }
      });
      if (!res.ok) return;
      const users = await res.json();

      if (!Array.isArray(users) || !users.length) {
        results.innerHTML = '<div class="bn-search-empty">No users found.</div>';
        return;
      }

      results.innerHTML = users.map(u => {
        const initial = (u.username ?? '?')[0].toUpperCase();
        return `
          <a class="bn-search-result-item" href="profile.html?username=${encodeURIComponent(u.username)}">
            <span class="bn-search-avatar">${escHtml(initial)}</span>
            ${escHtml(u.username)}
          </a>
        `;
      }).join('');
    } catch (_) {}
  }
}

async function checkUnreadNotifications(apiBase, getToken) {
  const dot = document.getElementById('bn-notif-dot');
  if (!dot) return;
  try {
    const res = await fetch(`${apiBase}/api/social/notifications/`, {
      headers: { Authorization: `Bearer ${await getToken()}` }
    });
    if (!res.ok) return;
    const notifications = await res.json();
    const hasUnread = Array.isArray(notifications) && notifications.some(n => !n.is_read);
    dot.classList.toggle('show', hasUnread);
  } catch (_) {}
}

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
