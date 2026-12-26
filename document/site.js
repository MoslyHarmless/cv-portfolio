(() => {
  'use strict';
  const html = document.documentElement;
  const uk = document.querySelector('#uk');
  const changeLanguage = () => {
    if (!uk) return;
    html.lang = uk.checked ? 'uk' : 'en';
    document.title = uk.checked ? 'Максим Касьянов — QA-інженер та розробник продуктів' : 'Maksym Kasianov — QA engineer & product developer';
  };
  if (uk) {
    if (new URLSearchParams(location.search).get('lang') === 'uk') uk.checked = true;
    uk.form?.addEventListener('reset',changeLanguage);
    document.querySelector('.languages').addEventListener('change',changeLanguage);
    window.addEventListener('pageshow', changeLanguage);
    changeLanguage();
  } else {
    // Retain the active case when changing the public URL or opening local files.
    const languages = document.querySelectorAll('.choices a');
    const localize = () => languages.forEach(link => {
      if (!link.dataset.home) link.dataset.home = link.getAttribute('href');
      const base = location.protocol === 'file:' ? link.dataset.home : link.dataset.home.replace(/index\.html$/, '');
      link.setAttribute('href', base + location.hash);
    });
    window.addEventListener('hashchange', localize);
    localize();
  }

  const media = [...document.querySelectorAll('video')];
  for (const clip of media) {
    if (clip.hasAttribute('data-motion')) continue;
    const btn = document.querySelector('button[aria-controls="' + clip.id + '"]');
    if (!btn || !clip.play) continue;
    const face = btn.querySelector('path');
    const triangle = face.getAttribute('d');
    const message = document.getElementById(clip.getAttribute('aria-describedby'));
    const error = message.parentElement.querySelector('[role=status]');
    const render = () => {
      const playing = !clip.paused && !clip.ended;
      const state = clip.ended ? 'replay' : playing ? 'pause' : clip.currentTime > 0 ? 'resume' : 'play';
      btn.querySelectorAll('[data-action]').forEach(item => item.hidden = item.dataset.action !== state);
      face.setAttribute('d',playing ? 'M2 1h4v14H2zm8 0h4v14h-4z' : triangle);
    };
    const controls = () => {
      clip.controls = true;
      clip.removeAttribute('data-cover');
      clip.removeEventListener('click', toggle);
    };
    const fallback = () => {
      controls();
      btn.hidden = true;
      error.hidden = false;
      message.classList.remove('sr');
      message.classList.add('sr-note');
    };
    async function toggle() {
      if (!clip.paused && !clip.ended) { clip.pause(); return; }
      controls();
      if (clip.ended) clip.currentTime = 0;
      const r = clip.getBoundingClientRect();
      if (r.top < 0 || r.bottom > innerHeight) clip.scrollIntoView({block:'center',behavior:'instant'});
      try { await clip.play(); } catch (e) { if (e.name !== 'AbortError') fallback(); }
    }
    const dark = clip.querySelector('[media]');
    if (clip.dataset.small) {
      const narrow = matchMedia(dark ? dark.media : '(max-width:46rem)');
      const large = clip.getAttribute('poster');
      const setPoster = () => {
        clip.poster = narrow.matches ? clip.dataset.small : large;
      };
      setPoster();
      narrow.addEventListener?.('change', () => {
        if (!clip.hasAttribute('data-cover')) return;
        setPoster();
        if (dark) clip.load();
      });
    }
    btn.addEventListener('click', toggle);
    clip.addEventListener('play', () => {
      controls();
      for (const other of media) if (other !== clip && !other.paused) other.pause();
    });
    ['play','pause','ended','seeked'].forEach(name => clip.addEventListener(name,render));
    clip.addEventListener('error', fallback);
    if (clip.error) { fallback(); continue; }
    clip.controls = false;
    clip.dataset.cover = '';
    clip.addEventListener('click',toggle);
    btn.hidden = false;
  }
})();
