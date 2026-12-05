# /// script
# dependencies = ["numpy","pillow","scipy"]
# ///
"""Tileable stylised surface detail: grunge masks + normal maps (stone facets, brushed metal, knit, leather)."""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
OUT = sys.argv[1]; N = 1024; rng = np.random.default_rng(5)
def fbm(beta=2.0, lo=2, hi=N, seed=0):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(N)*N; fx, fy = np.meshgrid(f, f); k = np.hypot(fx, fy); k[0, 0] = 1
    amp = k**(-beta/2); amp[(k < lo) | (k > hi)] = 0
    a = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N)))*amp).real; a = (a-a.mean())/a.std(); return a
def worley(n, seed, k=2, jitter=None):
    r = np.random.default_rng(seed); p = r.random((n, 2)); P = np.concatenate([p+[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); ids = np.tile(np.arange(n), 9)
    g = (np.stack(np.meshgrid(np.arange(N), np.arange(N), indexing='ij'), -1)+.5)/N
    if jitter is not None: g = g+jitter
    d, i = cKDTree(P).query(g.reshape(-1, 2), k=k); return d.reshape(N, N, k), ids[i].reshape(N, N, k), g, P, i.reshape(N, N, k)
def norm01(a, p=1): lo, hi = np.percentile(a, [p, 100-p]); return np.clip((a-lo)/(hi-lo), 0, 1)
def save_n(h, s, name):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*s; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*s
    n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(f'{OUT}/{name}.png')
# --- chiselled stone facets: each worley cell is a randomly tilted plane, softened
jit = np.stack([fbm(2.6, 2, 40, 11), fbm(2.6, 2, 40, 12)], -1)*.012
d, ids, g, P, pi = worley(46, 3, 2, jit); r = np.random.default_rng(9); tilt = r.normal(size=(46, 2))*.9; off = r.random(46)*.05
rel = g-P[pi[..., 0]]; h = (rel*tilt[ids[..., 0]]).sum(-1)+off[ids[..., 0]]
edge = np.clip((d[..., 1]-d[..., 0])/.018, 0, 1); h = gaussian_filter(h, 5, mode='wrap')*1.0 - (1-edge)**2*.010
d2, id2, *_ = worley(700, 21, 2); pits = np.clip(1-d2[..., 0]/.010, 0, 1)*(np.random.default_rng(1).random(700)[id2[..., 0]] > .72)
stone = h + fbm(2.2, 8, 220, 4)*.0016 - gaussian_filter(pits, 1.2, mode='wrap')*.008
save_n(stone*N, .42, 'StoneN')
# --- brushed metal
br = gaussian_filter(rng.normal(size=(N, N)), (0.6, 90), mode='wrap'); br /= br.std(); save_n(br+fbm(2, 3, 30, 8)*1.5, .06, 'MetalN')
# --- leather: small worley bumps
d3, *_ = worley(5200, 31, 2); lea = np.clip((d3[..., 1]-d3[..., 0])*60, 0, 1); save_n(gaussian_filter(lea, 1.3, mode='wrap'), 1.1, 'LeatherN')
# --- knit: V stitches
y, x = np.mgrid[0:N, 0:N]/N; c = 32; u = (x*c) % 1; v = (y*c*1.0 + np.abs(u-.5)*1.1) % 1
knit = np.sin(v*np.pi)**.7*np.clip(1-(np.abs(np.abs(u-.5)-.25)*3.4)**2, 0, 1); save_n(gaussian_filter(knit, 1.2, mode='wrap'), 2.2, 'KnitN')
# --- packed mask: R clouds, G grain, B scratches/streaks, A cracks+pits
R = norm01(fbm(2.4, 2, 60, 2)); G = norm01(gaussian_filter(rng.normal(size=(N, N)), .9, mode='wrap')*.7+fbm(1.0, 20, 400, 6)*.5)
S = np.zeros((N, N)); r = np.random.default_rng(77)
for _ in range(420):
    L = int(r.integers(30, 260)); a = r.normal(0, .5)+(0 if r.random() < .7 else 1.5); px, py = r.random(2)*N; t = np.arange(L); cur = r.normal(0, .0008)
    X = (px+np.cos(a+cur*t)*t).astype(int) % N; Y = (py+np.sin(a+cur*t)*t).astype(int) % N; S[Y, X] = np.maximum(S[Y, X], r.random()*np.sin(t/L*np.pi))
S = np.clip(gaussian_filter(S, .7, mode='wrap')*2.2, 0, 1); A = np.clip((1-edge)*.9*(norm01(fbm(2, 2, 12, 15)) > .55)+pits, 0, 1)
Image.fromarray((np.stack([R, G, S, 1-A], -1)*255).astype(np.uint8)).save(f'{OUT}/Grunge.png'); print('ok')
