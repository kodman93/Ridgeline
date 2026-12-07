/* Ridgeline figure engine: draws and animates the exercise figures from window.RL_FIGS.
   Joint order: 0 head,1 neck,2 elbow1,3 hand1,4 elbow2,5 hand2,6 hip,7 knee1,8 ankle1,9 toe1,10 knee2,11 ankle2,12 toe2.
   Each keyframe stores joint positions; angles and lengths are worked out here and blended between keyframes,
   with the keyframe's pin joint (p) held in place so planted feet and hands don't slide. */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const dimOf = c => c.v === 'f' ? [c.sw || 12, c.hw || 8] : [0, 0];
  const el = (n, a, p) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; };
  const seg = (a, b) => ({ a: Math.atan2(b[0] - a[0], b[1] - a[1]), l: Math.hypot(b[0] - a[0], b[1] - a[1]) });
  function roots(neck, hip, ux, uy, dim) {
    const px = -uy, py = ux, sw = dim[0], hw = dim[1];
    return { s1: [neck[0] - px * sw, neck[1] - py * sw], s2: [neck[0] + px * sw, neck[1] + py * sw],
             h1: [hip[0] - px * hw, hip[1] - py * hw], h2: [hip[0] + px * hw, hip[1] + py * hw], px, py };
  }
  function prep(fr, dim) {
    const j = []; for (let i = 0; i < 13; i++) j.push([fr.j[2 * i], fr.j[2 * i + 1]]);
    const hip = j[6], neck = j[1], t = seg(hip, neck), R = roots(neck, hip, Math.sin(t.a), Math.cos(t.a), dim);
    return { j, ta: t.a, tl: t.l, c: fr.c || 0, p: fr.p,
      s: [seg(neck, j[0]), seg(R.s1, j[2]), seg(j[2], j[3]), seg(R.s2, j[4]), seg(j[4], j[5]),
          seg(R.h1, j[7]), seg(j[7], j[8]), seg(j[8], j[9]), seg(R.h2, j[10]), seg(j[10], j[11]), seg(j[11], j[12])] };
  }
  const lerpA = (a, b, t) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return a + d * t; };
  function pose(A, B, t, dim) {
    const ta = lerpA(A.ta, B.ta, t), tl = A.tl + (B.tl - A.tl) * t, ux = Math.sin(ta), uy = Math.cos(ta);
    const hip = [0, 0], neck = [ux * tl, uy * tl], R = roots(neck, hip, ux, uy, dim);
    const S = A.s.map((x, i) => ({ a: lerpA(x.a, B.s[i].a, t), l: x.l + (B.s[i].l - x.l) * t }));
    const go = (p, k) => [p[0] + Math.sin(S[k].a) * S[k].l, p[1] + Math.cos(S[k].a) * S[k].l];
    const head = go(neck, 0), e1 = go(R.s1, 1), w1 = go(e1, 2), e2 = go(R.s2, 3), w2 = go(e2, 4);
    const k1 = go(R.h1, 5), a1 = go(k1, 6), t1 = go(a1, 7), k2 = go(R.h2, 8), a2 = go(k2, 9), t2 = go(a2, 10);
    const J = [head, neck, e1, w1, e2, w2, hip, k1, a1, t1, k2, a2, t2], pi = B.p;
    const dx = A.j[pi][0] + (B.j[pi][0] - A.j[pi][0]) * t - J[pi][0], dy = A.j[pi][1] + (B.j[pi][1] - A.j[pi][1]) * t - J[pi][1];
    const m = p => [p[0] + dx, p[1] + dy];
    return { J: J.map(m), s1: m(R.s1), s2: m(R.s2), h1: m(R.h1), h2: m(R.h2), c: A.c + (B.c - A.c) * t, px: R.px, py: R.py };
  }
  const pts = a => a.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');

  function build(svg) {
    svg.setAttribute('viewBox', '0 0 320 200'); svg.setAttribute('class', 'rlfig');
    const g = {};
    const defs = el('defs', {}, svg), mk = el('marker', { id: 'rlah', viewBox: '0 0 10 10', refX: 5, refY: 5, markerWidth: 4, markerHeight: 4, orient: 'auto-start-reverse' }, defs);
    el('path', { d: 'M0,0 L10,5 L0,10 z', class: 'ah' }, mk);
    g.floor = el('line', { x1: 6, y1: 180.5, x2: 314, y2: 180.5, class: 'fl' }, svg);
    g.wall = el('line', { y1: 14, y2: 180, class: 'pr wl' }, svg);
    g.box = el('rect', { rx: 3, class: 'pr bx' }, svg);
    const far = el('g', { class: 'far' }, svg);
    g.arm2 = el('polyline', { class: 'lb ar' }, far); g.leg2 = el('polyline', { class: 'lb lg' }, far);
    g.db2 = el('circle', { r: 6.5, class: 'db' }, far);
    g.torso = el('path', { class: 'lb ts' }, svg);
    g.tf = el('polygon', { class: 'tf' }, svg);
    g.neck = el('line', { class: 'lb nk' }, svg);
    g.head = el('circle', { r: 9.5, class: 'hd' }, svg);
    g.leg1 = el('polyline', { class: 'lb lg' }, svg); g.arm1 = el('polyline', { class: 'lb ar' }, svg);
    g.db1 = el('circle', { r: 6.5, class: 'db' }, svg);
    g.arrows = el('g', { class: 'arw' }, svg);
    g.far = far;
    return g;
  }
  /* Frame the picture around this clip: all keyframes, props and arrows, floor at the bottom, 16:10. */
  function fit(svg, g, c) {
    let x0 = 1e9, x1 = -1e9, y0 = 1e9;
    c.f.forEach(f => { for (let i = 0; i < 26; i += 2) { x0 = Math.min(x0, f.j[i]); x1 = Math.max(x1, f.j[i]); y0 = Math.min(y0, f.j[i + 1]); } });
    if (c.box) { x0 = Math.min(x0, c.box[0]); x1 = Math.max(x1, c.box[0] + c.box[2]); y0 = Math.min(y0, c.box[1]); }
    if (c.wall) { x0 = Math.min(x0, c.wall); x1 = Math.max(x1, c.wall); }
    (c.ar || []).forEach(a => { y0 = Math.min(y0, a[1], a[3]); });
    x0 -= 22; x1 += 22; y0 -= 22; const y1 = 188;
    let w = x1 - x0, h = y1 - y0;
    if (w / h < 1.6) { const nw = h * 1.6; x0 -= (nw - w) / 2; w = nw; } else { const nh = w / 1.6; y0 = y1 - nh; h = nh; }
    svg.setAttribute('viewBox', [x0, y0, w, h].map(v => v.toFixed(1)).join(' '));
    g.floor.setAttribute('x1', x0 + 4); g.floor.setAttribute('x2', x0 + w - 4);
    g.wall.setAttribute('y1', y0);
  }
  function setClip(g, c, svg) {
    const front = c.v === 'f';
    if (svg) fit(svg, g, c);
    g.far.setAttribute('opacity', front ? 1 : 0.42);
    g.wall.style.display = c.wall ? '' : 'none'; if (c.wall) { g.wall.setAttribute('x1', c.wall); g.wall.setAttribute('x2', c.wall); }
    g.box.style.display = c.box ? '' : 'none';
    if (c.box) { g.box.setAttribute('x', c.box[0]); g.box.setAttribute('y', c.box[1]); g.box.setAttribute('width', c.box[2]); g.box.setAttribute('height', c.box[3]); }
    g.db1.style.display = c.db ? '' : 'none'; g.db2.style.display = c.db && c.db !== 'n' ? '' : 'none'; /* db:'n' = near hand only */
    g.torso.style.display = front ? 'none' : ''; g.tf.style.display = front ? '' : 'none';
    g.arrows.textContent = '';
    (c.ar || []).forEach(a => el('line', { x1: a[0], y1: a[1], x2: a[2], y2: a[3], 'marker-end': 'url(#rlah)' }, g.arrows));
  }
  function draw(g, P, front) {
    const J = P.J;
    g.arm1.setAttribute('points', pts([front ? P.s1 : J[1], J[2], J[3]]));
    g.arm2.setAttribute('points', pts([front ? P.s2 : J[1], J[4], J[5]]));
    g.leg1.setAttribute('points', pts([front ? P.h1 : J[6], J[7], J[8], J[9]]));
    g.leg2.setAttribute('points', pts([front ? P.h2 : J[6], J[10], J[11], J[12]]));
    const hip = J[6], neck = J[1], mx = (hip[0] + neck[0]) / 2 + P.px * P.c * -1, my = (hip[1] + neck[1]) / 2 + P.py * P.c * -1;
    g.torso.setAttribute('d', `M${hip[0].toFixed(1)},${hip[1].toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${neck[0].toFixed(1)},${neck[1].toFixed(1)}`);
    g.tf.setAttribute('points', pts([P.s1, P.s2, P.h2, P.h1]));
    g.neck.setAttribute('x1', neck[0]); g.neck.setAttribute('y1', neck[1]); g.neck.setAttribute('x2', J[0][0]); g.neck.setAttribute('y2', J[0][1]);
    g.head.setAttribute('cx', J[0][0]); g.head.setAttribute('cy', J[0][1]);
    g.db1.setAttribute('cx', J[3][0]); g.db1.setAttribute('cy', J[3][1]);
    g.db2.setAttribute('cx', J[5][0]); g.db2.setAttribute('cy', J[5][1]);
  }
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const reduce = () => { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };

  /* Play a move's clips in a container. Returns { pause(), play(), toggle(), stop() }. */
  function play(box, clips, onLabel) {
    box.textContent = '';
    const svg = el('svg', {}, box), g = build(svg);
    const C = clips.map(c => ({ c, front: c.v === 'f', dim: dimOf(c), F: c.f.map(f => prep(f, dimOf(c))) }));
    let ci = 0, t0 = performance.now(), raf = 0, paused = false, pausedAt = 0;
    const seq = K => K.c.f.map(f => [f.h ?? K.c.h ?? 300, f.d ?? K.c.d ?? 900]);
    const len = K => seq(K).reduce((a, s) => a + s[0] + s[1], 0);
    const start = i => { ci = i; setClip(g, C[ci].c, svg); onLabel && onLabel(C[ci].c.l || ''); };
    start(0);
    function frame(now) {
      let e = Math.max(0, now - t0), K = C[ci];
      if (C.length > 1 && e >= Math.max(len(K) * 2, 3600)) { start((ci + 1) % C.length); t0 = now; e = 0; K = C[ci]; }
      const n = K.F.length, S = seq(K); let x = e % len(K), i = 0;
      for (; i < n - 1; i++) { if (x < S[i][0] + S[i][1]) break; x -= S[i][0] + S[i][1]; }
      const h = S[i][0], d = S[i][1];
      let t = x < h ? 0 : Math.min(1, (x - h) / d); t = reduce() ? 0 : (K.c.lin ? t : ease(t));
      draw(g, pose(K.F[i], K.F[(i + 1) % n], t, K.dim), K.front);
      raf = requestAnimationFrame(frame);
    }
    raf = requestAnimationFrame(frame);
    const api = {
      pause() { if (!paused) { paused = true; pausedAt = performance.now(); cancelAnimationFrame(raf); } },
      play() { if (paused) { paused = false; t0 += performance.now() - pausedAt; raf = requestAnimationFrame(frame); } },
      toggle() { paused ? api.play() : api.pause(); return paused; },
      stop() { cancelAnimationFrame(raf); },
      get paused() { return paused; }
    };
    return api;
  }
  /* Draw one still pose (for checking): clip c, keyframe i, blend t toward the next keyframe. */
  function still(box, c, i, t) {
    box.textContent = ''; const svg = el('svg', {}, box), g = build(svg), front = c.v === 'f';
    const F = c.f.map(f => prep(f, dimOf(c))); setClip(g, c, svg); draw(g, pose(F[i], F[(i + 1) % F.length], t || 0, dimOf(c)), front);
  }
  window.RLFig = { play, still };
})();
