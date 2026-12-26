(function () {   // the jewels: each picture's cut (points of every facet) is data, and the page lights it
  var J = window.CO_JEWELS, cv = document.querySelector('.jewels canvas'), g = cv.getContext('2d');
  var WIDE = [['genre-rose', .03, 195], ['pagoda', .152, 218], ['genre-sunflower', .303, 236], ['genre-stained-glass', .5, 408], ['genre-clownfish', .7, 250], ['genre-diamond', .842, 182], ['genre-maple-leaf', .979, 200]];
  var SLIM = [['genre-sunflower', .1, 150], ['genre-stained-glass', .5, 262], ['genre-clownfish', .9, 150]];
  var BASE = -Math.PI * .7, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var W, H, k, set, light = 0, want = 0, swing = 0, speed = 0, seen = false, busy = false, lastY = scrollY, last = 0;
  var mix = function (a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
  var css = function (c, a) { return 'rgba(' + Math.round(c[0]) + ',' + Math.round(c[1]) + ',' + Math.round(c[2]) + ',' + (a == null ? 1 : a) + ')'; };
  var white = [255, 255, 255], dark = [6, 6, 20], GOLD = '#ecca72', SHADE = '#4a3712';
  function ring(p, u) { for (var i = 0; i < p.length; i += 2) g[i ? 'lineTo' : 'moveTo'](p[i] * u, p[i + 1] * u); g.closePath(); }
  function gold(draw, w) { g.lineJoin = g.lineCap = 'round'; g.beginPath(); draw(); g.lineWidth = 2.3 * w; g.strokeStyle = SHADE; g.stroke(); g.lineWidth = 1.15 * w; g.strokeStyle = GOLD; g.stroke(); }
  function picture(p, u, turn) {   // the light stays where it is while the picture turns
    var L = BASE + light - turn, w = Math.max(.7, Math.min(1.7, u / 13));
    p.j.forEach(function (j) {
      g.save(); g.beginPath(); j.o.forEach(function (r) { ring(r, u); });
      if (!j.f) { g.fillStyle = css(j.c); g.fill('evenodd'); g.restore(); return; }
      g.clip('evenodd');
      j.f.forEach(function (f) {
        var l = Math.cos(f[4] - L), b = l * .5 + f[5] * .16, c = b > 0 ? mix(j.c, white, Math.min(.72, b * .95)) : mix(j.c, dark, Math.min(.66, -b * 1.15));
        if (l > .965) c = mix(c, white, .5);
        g.beginPath(); g.moveTo(f[0] * u, f[1] * u); g.lineTo(f[2] * u, f[3] * u); g.lineTo(j.m[0] * u, j.m[1] * u); g.closePath(); g.fillStyle = css(c); g.fill();
      });
      var x = j.m[0] * u, y = j.m[1] * u, o = j.o[0], a = light - turn, d = j.d * u, s = g.createLinearGradient(x - Math.cos(a) * d, y - Math.sin(a) * d, x + Math.cos(a) * d, y + Math.sin(a) * d);
      s.addColorStop(0, css(mix(j.c, white, .42), .88)); s.addColorStop(1, css(j.c, .82));
      g.beginPath(); for (var i = 0; i < o.length; i += 2) g[i ? 'lineTo' : 'moveTo'](x + (o[i] * u - x) * .52, y + (o[i + 1] * u - y) * .52);
      g.closePath(); g.fillStyle = s; g.fill(); g.restore();
    });
    gold(function () { p.j.forEach(function (j) { j.o.forEach(function (r) { ring(r, u); }); }); p.l.forEach(function (l) { g.moveTo(l[0] * u, l[1] * u); g.lineTo(l[2] * u, l[3] * u); }); }, w);
    p.b.forEach(function (b) { var r = Math.max(2.5 * w, u * .25); [[r + .7 * w, GOLD], [r, '#14151c']].forEach(function (c) { g.beginPath(); g.arc(b[0] * u, b[1] * u, c[0], 0, 7); g.fillStyle = c[1]; g.fill(); }); });
  }
  function top(p) {   // where the picture hangs: its highest edge above its middle
    var y = 99; p.j.forEach(function (j) { var r = j.o[0]; for (var i = 0; i < r.length; i += 2) { var a = [r[i], r[i + 1]], b = [r[(i + 2) % r.length], r[(i + 3) % r.length]];
      if (a[0] === 0) y = Math.min(y, a[1]); if ((a[0] < 0) !== (b[0] < 0)) y = Math.min(y, a[1] + (b[1] - a[1]) * -a[0] / (b[0] - a[0])); } }); return y;
  }
  var at = function (t) { var q = 2 * t - 1; return H * .055 + H * .19 * (1 - q * q); };   // the wire
  function draw() {
    g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, W, H);
    gold(function () { for (var i = -2; i <= 62; i++) g[i > -2 ? 'lineTo' : 'moveTo'](W * i / 60, at(i / 60)); }, 1.7);
    var z = W < 700 ? Math.min(1.12, W / 390) : Math.min(1.12, W / 1440);
    set.forEach(function (c, i) {
      var p = J[c[0]], u = c[2] * z / Math.max(p.w, p.h), turn = swing * (1 + (i % 3) * .22) * (i % 2 ? 1 : .82), r = 5.5 * z, drop = (i % 2 ? 26 : 15) * z, y = top(p) * u;
      g.save(); g.translate(W * c[1], at(c[1])); g.rotate(turn);
      gold(function () { g.moveTo(0, 2 * r); g.lineTo(0, drop + 2 * r); g.moveTo(r, r * .6); g.arc(0, r * .6, r, 0, 7); }, 1.5);
      g.translate(0, drop + 2 * r - y); picture(p, u, turn); g.restore();
    });
  }
  function size() { W = cv.clientWidth; H = cv.clientHeight; k = Math.min(2, devicePixelRatio || 1); cv.width = W * k; cv.height = H * k; set = W < 700 ? SLIM : WIDE; draw(); }
  function step(now) {
    var d = Math.min(.04, (now - last) / 1000 || .016); last = now;
    light += (want - light) * Math.min(1, d * 5); speed += (-swing * 30 - speed * 2.2) * d; swing += speed * d; draw();
    busy = seen && (Math.abs(want - light) > .003 || Math.abs(swing) > .0006 || Math.abs(speed) > .002);
    if (busy) requestAnimationFrame(step);
  }
  function wake() { if (seen && !busy && !still) { busy = true; last = performance.now(); requestAnimationFrame(step); } }
  new IntersectionObserver(function (e) { seen = e[0].isIntersecting; lastY = scrollY; wake(); }).observe(cv);
  addEventListener('scroll', function () {
    if (!seen) return; var r = cv.getBoundingClientRect(), d = scrollY - lastY; lastY = scrollY;
    want = ((r.top + r.height / 2) / innerHeight - .5) * 1.9; speed = Math.max(-.45, Math.min(.45, speed + d * .0016)); wake();
  }, { passive: true });
  cv.parentNode.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') { want = (e.clientX / innerWidth - .5) * 2.2; wake(); } });
  new ResizeObserver(size).observe(cv);
})();
