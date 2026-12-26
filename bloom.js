(() => {
  const root = document.documentElement;
  const toggle = document.querySelector('[data-bloom-theme]');
  if (toggle) {
    function sync() {
      toggle.textContent = root.dataset.theme === 'dark' ? 'Light theme' : 'Dark theme';
    }
    sync();
    toggle.onclick = () => {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('typebloom-theme', root.dataset.theme); } catch {}
      sync();
    };
  }

  // One disclosure controls the mobile challenge list; the desktop list is always visible.
  const options = document.querySelector('#practiceOptions');
  const optionsButton = document.querySelector('#practiceOptionsToggle');
  if (options && optionsButton) {
    const small = matchMedia('(max-width: 720px)');
    function setOptions(open) {
      options.hidden = small.matches && !open;
      optionsButton.hidden = !small.matches;
      optionsButton.setAttribute('aria-expanded', String(!options.hidden));
    }
    setOptions(false);
    small.addEventListener('change', () => setOptions(false));
    optionsButton.addEventListener('click', () => setOptions(options.hidden));
    // The app focuses the writing field when a challenge is selected; close the
    // mobile list only on that transition, not during custom-text input.
    document.querySelector('#typingInput').addEventListener('focus', () => {
      if (small.matches && !options.hidden) {
        setOptions(false);
        document.querySelector('#typingInput').scrollIntoView({block:'nearest'});
      }
    });
  }

  // Phone-sized lesson chooser keeps the visual keyboard close to the active exercise.
  const lessons = document.querySelector('#lessonList');
  const lessonButton = document.querySelector('#lessonOptionsToggle');
  if (lessons && lessonButton) {
    const small = matchMedia('(max-width: 760px)');
    const setLessons = open => {
      lessons.hidden = small.matches && !open;
      lessonButton.hidden = !small.matches;
      lessonButton.setAttribute('aria-expanded', String(!lessons.hidden));
    };
    setLessons(false);
    small.addEventListener('change', () => setLessons(false));
    lessonButton.addEventListener('click', () => setLessons(lessons.hidden));
    lessons.addEventListener('click', event => {
      if (!small.matches || !event.target.closest('.lesson-choice')) return;
      setLessons(false);
      const title = document.querySelector('#lessonTitle');
      title.focus({preventScroll:true});
      title.scrollIntoView({block:'nearest'});
    });
  }

  // A single selection rail animates between difficulty controls. Event/resize-driven,
  // with no per-frame polling and no change to the existing challenge logic.
  const modes = document.querySelector('.mode-tabs');
  if (modes) {
    const marker = document.createElement('span');
    marker.className = 'mode-glider';
    marker.setAttribute('aria-hidden', 'true');
    modes.prepend(marker);
    const align = () => {
      const selection = modes.querySelector('button[aria-pressed=true]');
      if (!selection || !selection.offsetWidth) { marker.hidden = true; return; }
      marker.hidden = false;
      marker.style.width = selection.offsetWidth + 'px';
      marker.style.height = selection.offsetHeight + 'px';
      marker.style.transform = 'translate(' + selection.offsetLeft + 'px,' + selection.offsetTop + 'px)';
      modes.classList.add('glider-ready');
    };
    let raf;
    const queue = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(align); };
    new MutationObserver(queue).observe(modes, {subtree:true, attributes:true, attributeFilter:['aria-pressed']});
    new ResizeObserver(queue).observe(modes);
    queue();
  }

  // Split a translucent pane into radial shards at the click point.
  let pane;
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href="/typing"]');
    if (!link || !link.textContent.includes('Start Typing') || event.defaultPrevented ||
        event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey ||
        matchMedia('(prefers-reduced-motion: reduce)').matches || !Element.prototype.animate) return;
    event.preventDefault();
    if (pane) return;
    setTimeout(() => location.assign(link.href), 320);
    pane = document.createElement('div');
    pane.className = 'bloom-glass';
    pane.setAttribute('aria-hidden','true');
    document.body.append(pane);
    const box = link.getBoundingClientRect();
    const x = event.detail ? event.clientX : box.left + box.width / 2;
    const y = event.detail ? event.clientY : box.top + box.height / 2;
    const radius = Math.hypot(innerWidth,innerHeight);
    const count = innerWidth < 600 ? 7 : 11;
    const point = (a,r) => (x+r*Math.cos(a))+'px '+(y+r*Math.sin(a))+'px';
    const rays = Array.from({length:count}, (_,i) => ({
      angle:(i+Math.random()*.5)*2*Math.PI/count, joint:radius*(.09+.17*Math.random())
    }));
    rays.forEach(({angle:a,joint:r},i) => {
      const {angle:b,joint:s} = rays[(i+1)%count];
      const mid = a + Math.PI/count;
      const u = point(a,r), v = point(b,s);
      [[point(a,0),u,v],[u,v,point(b,2*radius),point(a,2*radius)]].forEach((vertices,j) => {
        const shard = document.createElement('i');
        shard.style.clipPath = 'polygon('+vertices.join(',')+')';
        shard.style.transformOrigin = point(mid,j ? radius*.4 : r*.5);
        pane.append(shard);
        const dx = Math.cos(mid), dy = Math.sin(mid);
        shard.animate([
          {transform:'translate(0,0)',opacity:.25},
          {transform:'translate('+dx*6+'px,'+dy*6+'px)',opacity:.58,offset:.16},
          {transform:'translate('+dx*200+'px,'+(dy*200+110)+'px) rotateX('+Math.random()*95+'deg) rotateZ('+dx*35+'deg)',opacity:0}
        ],{duration:235+Math.random()*70,fill:'forwards'});
      });
    });
  });
  window.addEventListener('pageshow', () => { pane?.remove(); pane = null; });
})();
