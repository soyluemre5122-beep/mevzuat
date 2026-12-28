"""Karınca, fil ve yolcu uçağını işaretli uzaklık alanıyla (SDF) modeller -> /model/<ad>.bin  (n, m, konum, normal, indeks)"""
import os, sys
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
from scipy.ndimage import map_coordinates, gaussian_filter
A = np.array
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rot(ax, d):
    c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return {'x': A([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': A([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': A([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]
class Alan:   # P: (...,3)
    def __init__(s, lo, hi, h):
        g = [np.arange(a, b, h, np.float32) for a, b in zip(lo, hi)]; s.P = np.stack(np.meshgrid(*g, indexing='ij'), -1); s.lo, s.h = A(lo), h
    def elips(s, c, r, R=None):
        q = s.P - A(c, np.float32); q = q @ R.astype(np.float32) if R is not None else q; r = A(r, np.float32)
        k0 = np.sqrt(((q / r) ** 2).sum(-1)) + 1e-9; k1 = np.sqrt(((q / r ** 2) ** 2).sum(-1)) + 1e-9; return k0 * (k0 - 1) / k1
    def koni(s, a, b, r1, r2):   # yuvarlak uçlu koni
        a, b = A(a, np.float32), A(b, np.float32); d = b - a; q = s.P - a; t = np.clip(q @ d / (d @ d), 0, 1); return np.sqrt(((q - t[..., None] * d) ** 2).sum(-1)) - (r1 + (r2 - r1) * t)
    def yol(s, pts, rs, k=.02):
        o = None
        for i in range(len(pts) - 1): e = s.koni(pts[i], pts[i + 1], rs[i], rs[i + 1]); o = e if o is None else smin(o, e, k)
        return o
    def yaz(s, f, ad, hedef, ayna=False):
        v, t, _, _ = marching_cubes(f.astype(np.float32), 0); g = np.stack(np.gradient(f.astype(np.float32)), -1)
        if len(t) > hedef: v, t = fs.simplify(v.astype(np.float32), t.astype(np.int32), 1 - hedef / len(t))
        n = np.stack([map_coordinates(g[..., i], v.T, order=1) for i in range(3)], -1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; p = v * s.h + s.lo
        a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
        if (np.cross(b - a, c - a) * n[t[:, 0]]).sum() < 0: t = t[:, ::-1]
        with open(os.path.join(os.path.dirname(__file__), '..', 'model', ad + '.bin'), 'wb') as d: d.write(np.array([len(p), len(t) * 3], np.uint32).tobytes() + p.astype(np.float32).tobytes() + n.astype(np.float32).tobytes() + t.astype(np.uint32).tobytes())
        print(ad, len(p), len(t))
def karinca():   # z ileri, y yukarı; boy ~2
    s = Alan((-1.15, -.02, -1.25), (1.15, 1.25, 1.35), .0085); P = s.P; ay = s.P.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay
    kafa = s.elips((0, .62, .72), (.235, .2, .25), rot('x', 25)); kafa = smin(kafa, s.elips((.115, .70, .60), (.125, .125, .14)), .07); kafa = smax(kafa, -s.elips((0, .83, .50), (.05, .12, .1)), .06)
    kafa = smin(kafa, s.elips((.06, .515, .885), (.075, .05, .07)), .05)
    goz = s.elips((.205, .655, .79), (.036, .05, .05)); cene = s.yol([(.1, .5, .90), (.15, .475, 1.0), (.115, .455, 1.09), (.035, .445, 1.125)], [.036, .034, .025, .009], .015)
    for q in range(4): cene = smin(cene, s.koni((.12 - q * .021, .457 - q * .003, 1.075 + q * .013), (.082 - q * .021, .452 - q * .003, 1.055 + q * .013), .012, .004), .006)
    boyun = s.koni((0, .60, .55), (0, .60, .40), .055, .07); gogus = s.elips((0, .66, .30), (.135, .15, .185), rot('x', -12)); gogus = smin(gogus, s.elips((0, .61, .06), (.115, .125, .17)), .06); gogus = smin(gogus, s.elips((0, .57, -.12), (.10, .12, .13)), .05); gogus = smin(gogus, s.elips((.06, .50, .14), (.075, .085, .2)), .06)
    bel = s.elips((0, .53, -.295), (.05, .105, .05), rot('x', -8)); bel = smin(bel, s.koni((0, .49, -.2), (0, .49, -.42), .034, .04), .035)
    karin = s.elips((0, .57, -.74), (.265, .25, .36), rot('x', 10)); 
    z = (P[..., 2] + .74) * np.cos(np.radians(10)) + (P[..., 1] - .57) * np.sin(np.radians(10)); 
    for b in (.17, -.03, -.20, -.30): karin = karin + .010 * np.exp(-((z - b) / .011) ** 2)
    f = smin(kafa, boyun, .035); f = smin(f, gogus, .05); f = smin(f, bel, .03); f = smin(f, karin, .025); f = np.minimum(f, goz); f = smin(f, cene, .02)
    ant = s.yol([(.075, .69, .885), (.30, .93, 1.02)], [.022, .017]); ant = smin(ant, s.yol([(.30, .93, 1.02), (.37, .87, 1.12), (.42, .78, 1.21), (.44, .69, 1.27)], [.017, .018, .021, .02], .008), .008); f = smin(f, ant, .012)
    for (b, c, d, e) in [((.09, .49, .27), (.44, .80, .50), (.66, .30, .74), (.78, .02, .92)), ((.09, .47, .09), (.52, .82, .06), (.80, .30, .06), (.98, .02, .10)), ((.085, .46, -.08), (.48, .86, -.36), (.72, .32, -.66), (.86, .02, -.92))]:
        b, c, d, e = map(A, (b, c, d, e)); f = smin(f, s.koni(b, b + (c - b) * .22 + A([0, -.03, 0]), .055, .034), .025); u = b + (c - b) * .22 + A([0, -.03, 0]); f = smin(f, s.yol([u, u + (c - u) * .5, c], [.026, .041, .026], .02), .014); f = smin(f, s.yol([c, c + (d - c) * .6, d], [.024, .03, .017], .02), .012)
        m = [d + (e - d) * q for q in (0, .3, .55, .78, 1)]; 
        for q in range(4): f = smin(f, s.koni(m[q], m[q + 1], .013, .016 - q * .001), .004)
        f = smin(f, s.koni(e, e + A([.045, .0, .03]), .011, .003), .006); f = np.minimum(f, s.koni(d, d + A([.02, -.09, .03]), .009, .002))
    s.yaz(f, 'karinca', 150000)
def fil():   # boy (yükseklik) ~3.1 m
    s = Alan((-1.5, -.03, -2.7), (1.5, 3.5, 3.1), .021); P0 = s.P; ay = P0.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay
    f = s.elips((0, 1.95, -.35), (.80, .93, 1.35)); f = smin(f, s.elips((0, 2.12, .62), (.66, .82, .72)), .3); f = smin(f, s.elips((0, 2.05, -1.25), (.68, .80, .62)), .3); f = smin(f, s.elips((0, 2.5, -.3), (.34, .46, 1.15)), .3)
    f = smin(f, s.koni((0, 2.3, 1.0), (0, 2.5, 1.45), .52, .42), .25); kaf = s.elips((0, 2.62, 1.6), (.47, .58, .5), rot('x', 15)); kaf = smin(kaf, s.elips((.17, 3.02, 1.52), (.25, .22, .27)), .16); kaf = smin(kaf, s.elips((.25, 2.35, 1.86), (.2, .24, .25)), .15); f = smin(f, kaf, .16)
    hort = s.yol([(0, 2.55, 1.95), (0, 2.2, 2.2), (0, 1.75, 2.33), (0, 1.25, 2.37), (0, .8, 2.38), (0, .48, 2.46), (0, .36, 2.63), (0, .44, 2.77)], [.33, .27, .22, .18, .145, .12, .10, .085], .1); hort = hort + .004 * np.sin(P0[..., 1] * 48) * np.clip((P0[..., 2] - 1.95) * 4, 0, 1); f = smin(f, hort, .14); f = smin(f, s.koni((0, 2.12, 1.75), (0, 1.93, 2.0), .2, .09), .12)
    for z, zt in ((.72, .78), (-1.32, -1.42)): 
        arka = z < 0; f = smin(f, s.yol([(.42, 1.75, z), (.45, 1.05, z + (.12 if arka else .02)), (.45, .5, zt), (.45, .13, zt + .02)], [.40 if arka else .34, .265, .215, .235], .1), .17); ayak = s.koni((.45, .10, zt + .04), (.45, .16, zt + .04), .27, .25); f = smin(f, smax(ayak, -P0[..., 1], .02), .07)
        for q in range(4): f = smin(f, s.elips((.45 + .20 * np.sin(-.75 + q * .5), .075, zt + .04 + .225 * np.cos(-.75 + q * .5)), (.055, .065, .04)), .012)
    # kulak: ince, kenarı dalgalı levha
    R = rot('y', -28) @ rot('z', 6); q = (s.P - A((.40, 2.62, 1.42), np.float32)) @ R.astype(np.float32); u, v, w = q[..., 0], q[..., 1], q[..., 2]; w = w + .09 * np.sin(u * 5 + v * 2.2) * np.clip(u, 0, 1) + .22 * u ** 2; lev = np.sqrt(((u - .52) / .74) ** 2 + ((v + .22 + .28 * (u - .4)) / (.95 - .14 * u)) ** 2) - 1; k = smax(lev * .55, np.abs(w) - .024, .03); f = smin(f, k, .05)
    f = np.minimum(f, s.elips((.405, 2.66, 1.93), (.04, .05, .05))); f = smin(f, s.koni((0, 2.2, -1.85), (0, 1.35, -2.16), .07, .035), .06); f = smin(f, s.koni((0, 1.35, -2.16), (0, 1.05, -2.18), .035, .055), .03)
    rng = np.random.default_rng(4); n1 = gaussian_filter(rng.standard_normal(f.shape).astype(np.float32), (2.6, 2.0, 2.6)); n2 = gaussian_filter(rng.standard_normal(f.shape).astype(np.float32), (9, 6, 9)); f = f + .0021 * n1 / n1.std() * (np.abs(f) < .2) + .006 * n2 / n2.std()
    dis = s.yol([(.23, 2.18, 1.93), (.32, 1.75, 2.2), (.33, 1.5, 2.52), (.27, 1.48, 2.84)], [.085, .075, .058, .02], .05); s.yaz(f, 'fil', 170000); s.yaz(dis, 'disler', 8000)
def ucak():   # iki motorlu geniş gövde; uzunluk 64, kanat 60 (yarı ölçek ızgara)
    s = Alan((-31, -6, -34), (31, 13, 34), .165); P0 = s.P; ay = P0.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay; X, Y, Z = s.P[..., 0], s.P[..., 1], s.P[..., 2]
    on, ar = np.clip((Z - 24) / 8.5, 0, 1), np.clip((-8 - Z) / 24, 0, 1); r = 3.1 * np.sqrt(np.clip(1 - on ** 2.1, 1e-4, 1)) * (1 - .93 * ar ** 1.7); yc = -.75 * on ** 2 + 2.3 * ar ** 1.8; f = (np.sqrt(X ** 2 + (Y - yc) ** 2) - r) * .8; f = np.maximum(f, np.abs(Z) - 32.5)
    f = smin(f, s.elips((0, -2.1, 1), (2.6, 1.5, 10)), .9)
    def kanat(x0, x1, y0, y1, z0, z1, c0, c1, t0, t1, ter=False):   # yönelim: x (veya dikeyde y) boyunca konik profil
        a = Y if ter else X; b = X if ter else Y; q = np.clip((a - x0) / (x1 - x0), 0, 1); c = c0 + (c1 - c0) * q; t = t0 + (t1 - t0) * q; le = z0 + (z1 - z0) * q; n = np.clip((le - Z) / c, 0, 1); prof = t * 2.6 * (np.sqrt(n + 1e-6) * .42 - .15 * n - .27 * n ** 2) + .085; prof = np.where((Z > le) | (Z < le - c), -np.maximum(Z - le, le - c - Z), prof); yo = 0 if ter else y0 + (y1 - y0) * q ** 1.25; return np.maximum(np.maximum((np.abs(b - yo) - prof) * .75, a - x1), x0 - a)
    f = smin(f, kanat(0, 29.5, -1.7, 1.9, 9.5, -8.5, 12.5, 2.4, 1.75, .42), .55); f = smin(f, kanat(0, 10.5, 2.1, 3.0, -23.2, -30, 6.2, 2.1, .72, .3), .3); f = smin(f, kanat(1.5, 12.6, 0, 0, -20.5, -29.5, 9.2, 3.2, .8, .4, True), .35)
    mz = Z - 7.2; rm = np.sqrt((X - 9.6) ** 2 + (Y + 3.05) ** 2); dr = 1.95 - .12 * np.clip(mz / 2.6, -1, 1) ** 2 - .62 * np.clip((-mz - .3) / 3.2, 0, 1) ** 1.6; m = np.maximum(rm - dr, np.abs(mz) - 3.1); m = smax(m, -np.maximum(rm - 1.62, 1.35 - mz), .12); m = np.minimum(m, s.koni((9.6, -3.05, 8.3), (9.6, -3.05, 9.5), .6, .1)); m = np.minimum(m, s.koni((9.6, -3.05, 4.4), (9.6, -3.05, 2.6), .75, .12)); f = np.minimum(f, m); pil = np.maximum(np.maximum(np.abs(X - 9.6) - .24, np.abs(Z - 4.6) - 3.2), np.abs(Y + 1.35) - .75); f = smin(f, pil, .25)
    s.yaz(f, 'ucak', 260000)
for a in sys.argv[1:]: globals()[a]()
