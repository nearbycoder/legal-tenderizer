const $ = id => document.getElementById(id), still = matchMedia('(prefers-reduced-motion: reduce)').matches, rnd = (a, b) => a + Math.random() * (b - a);

// Cash on the counter. Click a bundle to throw it into Gus's mouth.
const cash = $('cash'), gus = $('gus'), TOTAL = 1e9;
let left = TOTAL;
try { left = +localStorage.bundlesLeft || left; } catch {}
const count = () => { $('left').textContent = left.toLocaleString('en-US'); };
count();

// Where his mouth is on the screen. The video is cropped to fill its box.
function mouth() {
  const r = gus.getBoundingClientRect(), k = Math.max(r.width / 1600, r.height / 900);
  return [r.left + r.width / 2, r.top + (r.height - 900 * k) * .82 + 900 * k * .69, k];
}
function shreds(x, y, k) {
  for (let i = 0; i < 18; i++) {
    const s = document.createElement('i'), a = rnd(0, Math.PI * 2), v = rnd(60, 190) * k, spin = rnd(-600, 600);
    s.className = 'shred';
    s.style.background = ['#8fce4a', '#6fb436', '#b7e67a', '#fff0cf'][i % 4];
    document.body.append(s);
    const at = t => `translate(${x + Math.cos(a) * v * t * 1.6}px, ${y + Math.sin(a) * v * t + 420 * k * t * t}px) rotate(${spin * t}deg)`;
    s.animate([0, .25, .5, .75, 1].map(t => ({ transform: at(t), opacity: t < .7 ? 1 : 0 })), { duration: rnd(700, 1200) }).finished.then(() => s.remove());
  }
}
function feed(b) {
  if (b.classList.contains('gone')) return;
  const r = b.getBoundingClientRect(), [x, y, k] = mouth(), f = document.createElement('div');
  const x0 = r.left + r.width / 2, y0 = r.top + r.height / 2, spin = rnd(-300, 300);
  f.className = 'flying';
  f.style.cssText = `width:${r.width}px;height:${r.height}px;background-image:${b.style.backgroundImage}`;
  document.body.append(f);
  b.classList.add('gone');
  b.classList.remove('new');
  const at = t => `translate(${x0 + (x - x0) * t - r.width / 2}px, ${y0 + (y - y0) * t - 640 * k * t * (1 - t) - r.height / 2}px) rotate(${spin * t}deg) scale(${1 - .62 * t})`;
  f.animate(Array.from({ length: 13 }, (_, i) => ({ transform: at(i / 12) })), { duration: still ? 1 : 620 }).finished.then(() => {
    f.remove();
    if (!still) shreds(x, y, k);
    left--;
    count();
    const n = TOTAL - left;
    $('say').textContent = n < 8 ? 'bundles to go.' : n < 20 ? 'bundles to go. The game has a shovel.' : 'bundles to go. The game has a vacuum.';
    try { localStorage.bundlesLeft = left; } catch {}
  });
  setTimeout(() => { b.classList.remove('gone'); b.classList.add('new'); }, rnd(2600, 5000));
}
function stack() {
  const w = Math.max(84, Math.min(190, innerWidth * .125)), rows = innerWidth < 560 ? [2, 1] : [3, 2, 1], all = [];
  for (const side of [-1, 1])
    rows.forEach((n, y) => {
      for (let i = 0; i < n; i++) {
        const b = document.createElement('div'), x = (i + .5 + y * .42) * w * .92 - w * .12;
        b.className = 'bundle';
        b.style.cssText = `--w:${w}px;left:${side < 0 ? x : innerWidth - x}px;bottom:${y * w * .27 - w * .1}px;background-image:url(img/cash${(i + y + (side > 0)) % 3}.webp)`;
        b.onclick = () => feed(b);
        all.push(b);
      }
    });
  cash.replaceChildren(...all);
}
stack();
let wide = innerWidth;
addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; stack(); } });

// Clips load and play only while they are on screen.
const seen = new IntersectionObserver(l => l.forEach(({ target: v, isIntersecting: on }) => {
  if (on && !v.src) v.src = v.dataset.src;
  if (on && !still) v.play().catch(() => {}); else v.pause();
}), { rootMargin: '120px' });
document.querySelectorAll('.floor video').forEach(v => seen.observe(v));
if (still) gus.pause();

// The game, in the page.
$('start').onclick = () => {
  if (matchMedia('(pointer: coarse)').matches || /Xbox/.test(navigator.userAgent)) return location.assign('play/'); // phones, tablets and consoles need the whole screen
  const f = Object.assign(document.createElement('iframe'), { src: 'play/', title: 'Legal Tenderizer', allow: 'fullscreen; gamepad; autoplay' });
  $('screen').replaceChildren(f);
  const b = Object.assign(document.createElement('button'), { className: 'btn quiet full', textContent: 'Full screen' });
  b.onclick = () => { f.requestFullscreen?.(); f.focus(); };
  if (f.requestFullscreen) $('screen').after(b);
  $('screen').scrollIntoView({ block: 'center' });
  f.onload = () => f.focus();
};

// Point at the right download.
const u = navigator.userAgent, os = /Android/i.test(u) ? 'android' : /Windows/.test(u) ? 'windows' : /Macintosh/.test(u) && navigator.maxTouchPoints < 2 ? 'mac' : /Linux/.test(u) ? 'linux' : '';
const mine = document.querySelector(`[data-os="${os}"]`);
if (mine) {
  mine.classList.add('mine');
  if (os === 'android') {
    $('get').href = '#droiddeck';
    $('get').textContent = 'Install on DroidDeck';
  } else {
    $('get').href = mine.querySelector('a').href;
    $('get').textContent = mine.querySelector('a').textContent;
  }
}

// One-tap copy for DroidDeck's Add -> GitHub flow.
document.querySelectorAll('[data-copy]').forEach(btn => {
  const label = btn.textContent;
  btn.addEventListener('click', () => {
    const text = btn.dataset.copy;
    const done = () => {
      btn.textContent = 'Copied ' + text;
      btn.classList.add('copied');
      clearTimeout(btn._t);
      btn._t = setTimeout(() => { btn.textContent = label; btn.classList.remove('copied'); }, 2400);
    };
    const fallback = () => {
      const ta = Object.assign(document.createElement('textarea'), { value: text, style: 'position:fixed;opacity:0' });
      document.body.append(ta); ta.select(); try { document.execCommand('copy'); } catch {} ta.remove(); done();
    };
    if (navigator.clipboard?.writeText) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
  });
});
