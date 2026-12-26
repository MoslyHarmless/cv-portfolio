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

/* Silent product loops. Native controls are the baseline; no autoplay attribute. */
(() => {
  'use strict';
  const clips = Array.from(document.querySelectorAll('video[data-motion]'));
  if (!clips.length || !('matchMedia' in window)) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const otherVideos = Array.from(document.querySelectorAll('video:not([data-motion])'));
  const controllers = new Map();
  const observer = 'IntersectionObserver' in window ? new IntersectionObserver(entries => {
    entries.forEach(({target}) => controllers.get(target)?.reconcile());
  }, {threshold:[0,.08,.16,.25,.35,.45,.5,.6,.75,.95,1]}) : null;
  function inView(v) {
    const r = v.getBoundingClientRect();
    const visible = Math.max(0,Math.min(innerHeight,r.bottom)-Math.max(0,r.top));
    return r.width>0 && r.height>0 && r.right>0 && r.left<innerWidth &&
      visible>=.45*Math.min(innerHeight,r.height);
  }
  const enabled = () => !reduced.matches && !navigator.connection?.saveData;
  for (const video of clips) {
    const button = document.querySelector('[data-motion-control="'+video.id+'"]');
    if (!button || !video.play) continue;
    const label = button.querySelector('.motion-icon path');
    let explicitPause = false, manual = false, rejected = false, pending = false, failed = false;
    function face() {
      const on = !video.paused && !video.ended;
      label.setAttribute('d',on ? 'M3 2h3v12H3zm7 0h3v12h-3z' : 'M3 2l10 6-10 6z');
      for(const x of button.querySelectorAll('[data-word]')) x.hidden = x.dataset.word !== (on?'pause':'play');
    }
    function pause() { if (!video.paused) video.pause(); }
    async function start() {
      if (pending || failed || !video.paused) return;
      pending = true;
      try { await video.play(); }
      catch(e) { if(e.name!=='AbortError') rejected = true; }
      finally { pending=false; face(); }
    }
    function reconcile(){
      if(failed) return;
      if(document.hidden || !inView(video)){pause();return;}
      if(explicitPause || rejected || (!manual && (!observer || !enabled() || otherVideos.some(v=>!v.paused&&!v.ended))))return;
      start();
    }
    function preference(){
      manual=false;
      if(reduced.matches){pause();if(video.readyState>0)video.currentTime=0;}
      else reconcile();
    }
    function degrade(){
      failed = true;pause();button.hidden=true;video.controls=true;
      const description=document.getElementById(video.getAttribute('aria-describedby'));
      if(description){description.classList.remove('sr');description.classList.add('sr-note');}
    }
    controllers.set(video,{reconcile,preference,pause});
    button.addEventListener('click',()=>{
      if(!video.paused&&!video.ended){explicitPause=true;manual=false;pause();}
      else{
        explicitPause=false;manual=true;rejected=false;
        otherVideos.forEach(v=>{if(!v.paused)v.pause();});
        start();
      }
    });
    video.addEventListener('play',()=>{
      if(document.hidden || !inView(video)){pause();return;}
      for(const v of clips)if(v!==video&&!v.paused)v.pause();
      face();
    });
    ['pause','ended','loadedmetadata'].forEach(n=>video.addEventListener(n,face));
    video.addEventListener('error',degrade);
    if(video.error){degrade();continue;}
    video.muted=true;video.controls=false;button.hidden=false;face();observer?.observe(video);
    requestAnimationFrame(reconcile);
  }
  function refresh(){controllers.forEach(c=>c.reconcile());}
  document.addEventListener('visibilitychange',refresh);
  window.addEventListener('pageshow',refresh);
  if(reduced.addEventListener)reduced.addEventListener('change',()=>controllers.forEach(c=>c.preference()));
  else reduced.addListener(()=>controllers.forEach(c=>c.preference()));
  otherVideos.forEach(v=>{
    v.addEventListener('play',()=>controllers.forEach(c=>c.pause()));
    v.addEventListener('ended',refresh);
  });
})();
