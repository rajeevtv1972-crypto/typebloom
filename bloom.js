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

  // Split a translucent pane into radial shards at the click point.
  let pane;
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href="/typing"]');
    if (!link || !link.textContent.includes('Start Typing') || event.defaultPrevented ||
        event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey ||
        matchMedia('(prefers-reduced-motion: reduce)').matches || !Element.prototype.animate) return;
    event.preventDefault();
    if (pane) return;
    setTimeout(() => location.assign(link.href), 480);
    pane = document.createElement('div');
    pane.className = 'bloom-glass';
    pane.setAttribute('aria-hidden','true');
    document.body.append(pane);
    const box = link.getBoundingClientRect();
    const x = event.detail ? event.clientX : box.left + box.width / 2;
    const y = event.detail ? event.clientY : box.top + box.height / 2;
    const radius = Math.hypot(innerWidth,innerHeight);
    const count = innerWidth < 600 ? 12 : 18;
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
          {transform:'translate('+dx*6+'px,'+dy*6+'px)',opacity:.95,offset:.16},
          {transform:'translate('+dx*200+'px,'+(dy*200+110)+'px) rotateX('+Math.random()*95+'deg) rotateZ('+dx*35+'deg)',opacity:0}
        ],{duration:400+Math.random()*75,fill:'forwards'});
      });
    });
  });
  window.addEventListener('pageshow', () => { pane?.remove(); pane = null; });
})();
