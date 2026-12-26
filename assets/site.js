/* The two languages and cases work without JS. This enhances appearance and menus only. */
(() => {
  const root = document.documentElement;
  const theme = document.querySelector('[data-theme-toggle]');
  const system = window.matchMedia('(prefers-color-scheme: dark)');
  function explicit() {
    try { const x = localStorage.getItem('theme'); return x === 'light' || x === 'dark' ? x : null; }
    catch (_) { return null; }
  }
  function apply(value) {
    root.dataset.theme = value;
    theme?.setAttribute('aria-pressed', String(value === 'dark'));
  }
  apply(explicit() || (system.matches ? 'dark' : 'light'));
  theme?.addEventListener('click', () => {
    const x = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', x); } catch (_) {}
    apply(x);
  });
  system.addEventListener?.('change', () => { if (!explicit()) apply(system.matches ? 'dark' : 'light'); });
  const menu = document.querySelector('.mobile-menu');
  menu?.addEventListener('click', e => {
    const anchor = e.target.closest('a[href^="#"]');
    if (anchor) {
      menu.open = false;
      const section = document.getElementById(anchor.hash.slice(1));
      if (section) { section.tabIndex = -1; section.focus({preventScroll:true}); }
    }
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary').focus(); }
  });
})();
