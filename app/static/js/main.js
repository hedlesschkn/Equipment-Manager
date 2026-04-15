/**
 * Equipment Manager — Main JS
 */

document.addEventListener('DOMContentLoaded', () => {

  // ── Auto-dismiss alerts after 5s ──────────────────────────────────
  document.querySelectorAll('.alert.alert-success, .alert.alert-info').forEach(el => {
    setTimeout(() => {
      const bsAlert = new bootstrap.Alert(el);
      bsAlert.close();
    }, 5000);
  });

  // ── Confirm delete forms ──────────────────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  // ── Search debounce helper ────────────────────────────────────────
  function debounce(fn, delay) {
    let t;
    return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), delay); };
  }

  // ── Live search for user/item select fields ───────────────────────
  const userSearchInput = document.getElementById('user_search');
  if (userSearchInput) {
    userSearchInput.addEventListener('input', debounce(async (e) => {
      const q = e.target.value.trim();
      if (q.length < 2) return;
      const res = await fetch(`/api/users/search?q=${encodeURIComponent(q)}`);
      const users = await res.json();
      const sel = document.getElementById('user_id');
      if (!sel) return;
      sel.innerHTML = '<option value="">— Select user —</option>';
      users.forEach(u => {
        const o = document.createElement('option');
        o.value = u.id;
        o.textContent = `${u.name} (${u.email})`;
        sel.appendChild(o);
      });
    }, 300));
  }

  // ── Render markdown-content divs using simple replacements ───────
  // (Full markdown rendered server-side via python-markdown filter)

  // ── Tooltip init ──────────────────────────────────────────────────
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el);
  });

  // ── Popover init ──────────────────────────────────────────────────
  document.querySelectorAll('[data-bs-toggle="popover"]').forEach(el => {
    new bootstrap.Popover(el);
  });

});
