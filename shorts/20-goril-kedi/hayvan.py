"""Kedi ve goril: SDF heykel + kemik + poz listesi -> model/<ad>.bin
biçim: uint32 [n, m, P] | poz*n*(konum3, normal3) float32 | indeks uint32.  0. poz = dinlenme (doku koordinatı)."""
import importlib.util, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
import fast_simplification as fs
K = os.path.dirname(os.path.abspath(__file__))
_a, sys.argv = sys.argv, sys.argv[:1]; sp = importlib.util.spec_from_file_location("heykel", f"{K}/../19-karinca/heykel.py"); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H); sys.argv = _a
Alan, smin, smax, rot, A = H.Alan, H.smin, H.smax, H.rot, np.array

def ag(s, f, hedef):
    f = f.astype(np.float32); v, t, _, _ = marching_cubes(f, 0); v, t = fs.simplify(v.astype(np.float32), t.astype(np.int32), 1 - hedef / len(t)); p = v * s.h + s.lo
    a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]; hacim = (np.cross(a, b) * c).sum(); return p, (t if hacim > 0 else t[:, ::-1])
def normal(p, t):
    n = np.zeros_like(p); q = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    for i in range(3): np.add.at(n, t[:, i], q)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def parca_uz(p, a, b): d = b - a; u = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - u[:, None] * d, axis=1)
def agirlik(p, B, yum):   # B: ad -> (ebeveyn, baş, son, yarıçap, yan)
    D = np.stack([parca_uz(p, A(b[1], float), A(b[2], float)) / b[3] + (0 if not b[4] else 6 * np.clip(-p[:, 0] * b[4] / b[3], 0, 9)) for b in B.values()], 1)
    w = np.exp(-(D - D.min(1, keepdims=True)) / yum); w[w < .02] = 0; return w / w.sum(1, keepdims=True)
def pozla(p, w, B, poz):
    M = {}; ad = list(B)
    for k, (e, a, *_ ) in B.items():
        r = poz.get(k, (0, 0, 0)); R = rot('y', r[1]) @ rot('x', r[0]) @ rot('z', r[2]); a = A(a, float); m = np.eye(4); m[:3, :3] = R; m[:3, 3] = a - R @ a; M[k] = M[e] @ m if e else m
    q = sum(w[:, i:i + 1] * (p @ M[k][:3, :3].T + M[k][:3, 3]) for i, k in enumerate(ad))
    if poz.get('yer', True): q[:, 1] -= q[:, 1].min()
    return q + A(poz.get('kay', (0, 0, 0)), float)
def yaz(ad, s, f, B, pozlar, hedefler, yum):
    for j, h in enumerate(hedefler):
        p, t = ag(s, f, h); w = agirlik(p, B, yum); P = [p] + [pozla(p, w, B, q) for q in pozlar]
        with open(f"{K}/../model/{ad}{j}.bin", "wb") as d: d.write(np.array([len(p), len(t) * 3, len(P)], np.uint32).tobytes() + np.stack([np.concatenate([q, normal(q, t)], 1) for q in P]).astype(np.float32).tobytes() + t.astype(np.uint32).tobytes())
        print(ad, j, len(p), len(t), len(P))
def yansi(B): 
    o = {}
    for k, b in B.items():
        if k[0] != '_': o[k] = b; continue
        for s, y in ((1, 'L'), (-1, 'R')): m = lambda v: (v[0] * s, v[1], v[2]); e = b[0]; o[y + k[1:]] = (y + e[1:] if e and e[0] == '_' else e, m(b[1]), m(b[2]), b[3], s)
    return o
sn, cs = lambda d: np.sin(np.radians(d)), lambda d: np.cos(np.radians(d))

def kedi():
    s = Alan((-.13, -.012, -.50), (.13, .44, .34), .0036); P0 = s.P; ay = P0.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay
    f = s.elips((0, .235, .085), (.056, .068, .095)); f = smin(f, s.elips((0, .228, -.04), (.055, .062, .12)), .05); f = smin(f, s.elips((0, .235, -.155), (.056, .068, .085)), .05)
    f = smin(f, s.koni((0, .255, .12), (0, .315, .205), .048, .040), .04)
    k = s.elips((0, .335, .228), (.054, .048, .051)); k = smin(k, s.elips((.018, .318, .262), (.022, .017, .022)), .018); k = smin(k, s.elips((0, .322, .270), (.014, .013, .018)), .014); k = smin(k, s.elips((.026, .322, .238), (.026, .024, .028)), .02)
    kul = s.koni((.030, .365, .218), (.041, .418, .212), .021, .004); kul = smax(kul, -s.elips((.040, .397, .236), (.013, .030, .014)), .006); f = smin(smin(f, k, .025), kul, .010)
    f = smin(f, s.yol([(.034, .235, .095), (.040, .140, .078), (.038, .045, .098), (.038, .018, .102)], [.036, .021, .0165, .0165], .02), .03); f = smin(f, s.elips((.038, .014, .110), (.018, .015, .025)), .012)
    f = smin(f, s.yol([(.036, .230, -.155), (.046, .150, -.115)], [.054, .033], .02), .03); f = smin(f, s.yol([(.046, .150, -.115), (.044, .072, -.190), (.042, .022, -.172)], [.030, .0175, .0165], .012), .016); f = smin(f, s.elips((.042, .014, -.152), (.0175, .014, .028)), .012)
    f = smin(f, s.yol([(0, .262, -.215), (0, .262, -.30), (0, .285, -.375), (0, .335, -.43), (0, .395, -.45)], [.022, .0185, .017, .016, .012], .01), .02)
    B = yansi({'bel': (None, (0, .235, -.03), (0, .235, -.17), .062, 0), 'gogus': ('bel', (0, .235, -.02), (0, .24, .11), .062, 0), 'boyun': ('gogus', (0, .26, .13), (0, .31, .195), .045, 0), 'kafa': ('boyun', (0, .32, .205), (0, .34, .26), .052, 0),
        '_kol': ('gogus', (.036, .215, .095), (.040, .140, .078), .026, 1), '_onk': ('_kol', (.040, .140, .078), (.038, .045, .098), .018, 1), '_pat': ('_onk', (.038, .040, .098), (.038, .012, .125), .016, 1),
        '_but': ('bel', (.038, .215, -.155), (.046, .150, -.115), .036, 1), '_bal': ('_but', (.046, .150, -.115), (.044, .072, -.190), .022, 1), '_aya': ('_bal', (.044, .072, -.190), (.042, .014, -.145), .017, 1),
        'k1': ('bel', (0, .262, -.215), (0, .262, -.30), .02, 0), 'k2': ('k1', (0, .262, -.30), (0, .285, -.375), .018, 0), 'k3': ('k2', (0, .285, -.375), (0, .395, -.45), .016, 0)})
    P = []
    for i in range(8):   # dörtnal
        a = i * 45; q = {'bel': (-10 * sn(a), 0, 0), 'gogus': (20 * sn(a), 0, 0), 'kafa': (-10 * sn(a) + 6, 0, 0), 'boyun': (14, 0, 0), 'k1': (20 + 12 * sn(a + 60), 0, 0), 'k2': (-10 * sn(a), 0, 0), 'k3': (-14, 0, 0), 'yer': False}
        for y, d in (('L', 0), ('R', 28)):
            u, v = a + d, a + 185 + d; q[y + 'kol'] = (8 - 48 * cs(u), 0, 0); q[y + 'onk'] = (-10 - 48 * max(0, sn(u + 180)), 0, 0) ; q[y + 'pat'] = (40 * max(0, sn(u + 180)), 0, 0)
            q[y + 'but'] = (6 - 42 * cs(v), 0, 0); q[y + 'bal'] = (8 + 34 * max(0, sn(v + 180)), 0, 0); q[y + 'aya'] = (-26 * max(0, sn(v + 180)) + 12 * cs(v), 0, 0)
        q['kay'] = (0, -.012 + .045 * max(0, sn(a + 200)), 0); P.append(q)
    P.append({})                                                                                                                                    # 9 ayakta
    P.append({'bel': (-8, 0, 0), 'gogus': (-10, 0, 0), 'kafa': (-8, 0, 0), 'Lkol': (-95, 0, 14), 'Rkol': (-95, 0, -14), 'Lbut': (62, 0, 0), 'Rbut': (62, 0, 0), 'Lbal': (-35, 0, 0), 'Rbal': (-35, 0, 0), 'k1': (-15, 0, 0), 'yer': False})   # 10 sıçrama
    P.append({'gogus': (6, 0, 0), 'kafa': (-12, 0, 0), 'Lkol': (-42, 0, 48), 'Rkol': (-42, 0, -48), 'Lonk': (10, 0, -46), 'Ronk': (10, 0, 46), 'Lbut': (20, 0, 46), 'Rbut': (20, 0, -46), 'Lbal': (0, 0, -40), 'Rbal': (0, 0, 40), 'yer': False, 'kay': (0, -.15, 0)})   # 11 tutunma
    P.append({'gogus': (42, 0, 0), 'bel': (-30, 0, 0), 'kafa': (25, 0, 0), 'Lkol': (-50, 0, 25), 'Rkol': (-20, 0, -30), 'Lbut': (-50, 0, 20), 'Rbut': (-15, 0, -25), 'Lbal': (30, 0, 0), 'k1': (50, 0, 0), 'k2': (30, 0, 0), 'yer': False, 'kay': (0, -.22, 0)})   # 12 savrulma
    ot = {'bel': (-46, 0, 0), 'gogus': (-6, 0, 0), 'boyun': (18, 0, 0), 'kafa': (32, 0, 0), 'Lkol': (47, 0, 0), 'Rkol': (47, 0, 0), 'Lbut': (-46, 0, 9), 'Rbut': (-46, 0, -9), 'Lbal': (62, 0, 0), 'Rbal': (62, 0, 0), 'Laya': (28, 0, 0), 'Raya': (28, 0, 0), 'k1': (62, 0, 0), 'k2': (-14, 30, 0), 'k3': (-30, 40, 0)}; P.append(ot)   # 13 oturma
    P.append({'gogus': (10, 0, 0), 'boyun': (34, 0, 0), 'kafa': (-6, 18, 14), 'Lkol': (-62, 0, 0), 'Rkol': (-62, 0, 0), 'Lonk': (-24, 0, -20), 'Ronk': (-24, 0, 20), 'Lbut': (-72, 0, 14), 'Rbut': (-72, 0, -14), 'Lbal': (100, 0, 0), 'Rbal': (100, 0, 0), 'Laya': (-32, 0, 0), 'Raya': (-32, 0, 0), 'k1': (20, 50, 0), 'k2': (-20, 60, 0), 'k3': (-40, 60, 0)})   # 14 uyku
    P.append({'bel': (-16, 0, 0), 'gogus': (38, 0, 0), 'boyun': (-6, 0, 0), 'kafa': (-14, 0, 0), 'Lkol': (-24, 0, 4), 'Rkol': (-24, 0, -4), 'Lbut': (14, 0, 6), 'Rbut': (14, 0, -6), 'k1': (-70, 0, 0), 'k2': (-20, 0, 0), 'k3': (20, 0, 0)})   # 15 kabarma
    yaz('kedi', s, f, B, P, (9000, 900, 260), .16)

def goril():
    s = Alan((-.72, -.03, -.86), (.72, 1.62, 1.0), .0125); P0 = s.P; ay = P0.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay
    f = s.elips((0, .96, .16), (.33, .34, .36), rot('x', 20)); f = smin(f, s.elips((0, .80, -.16), (.30, .30, .36), rot('x', 25)), .18); f = smin(f, s.elips((0, .70, -.43), (.25, .22, .22)), .15); f = smin(f, s.elips((.20, 1.07, .28), (.20, .17, .20)), .12); f = smin(f, s.elips((0, 1.14, .10), (.24, .15, .26)), .14)
    f = smin(f, s.koni((0, 1.10, .30), (0, 1.24, .50), .23, .165), .12)
    k = s.elips((0, 1.29, .56), (.135, .165, .165)); k = smin(k, s.elips((0, 1.45, .49), (.055, .10, .13), rot('x', -25)), .07); k = smin(k, s.elips((0, 1.18, .70), (.100, .085, .105)), .06); k = smin(k, s.yol([(0, 1.335, .698), (.055, 1.338, .690), (.105, 1.31, .645)], [.030, .031, .026], .02), .025); k = smin(k, s.elips((.085, 1.13, .60), (.055, .075, .09)), .05)
    k = smax(k, -s.elips((.050, 1.292, .738), (.030, .020, .030)), .018); k = smin(k, s.elips((.027, 1.235, .775), (.030, .023, .028)), .012); k = smax(k, -s.elips((.026, 1.228, .806), (.011, .009, .014)), .006); k = smax(k, -s.elips((0, 1.155, .812), (.066, .0065, .10)), .008); k = np.minimum(k, s.elips((.050, 1.292, .712), (.021, .021, .021))); k = smin(k, s.elips((.152, 1.285, .535), (.018, .038, .028)), .012); f = smin(f, k, .045)
    f = smin(f, s.yol([(.33, 1.04, .30), (.43, .66, .30), (.40, .30, .40)], [.150, .118, .085], .07), .09); f = smin(f, s.elips((.43, .56, .33), (.115, .17, .125)), .07); f = smin(f, s.yol([(.40, .30, .40), (.39, .13, .45)], [.082, .076], .03), .04)
    for q in range(4): f = smin(f, s.yol([(.335 + q * .036, .115, .46), (.335 + q * .036, .055, .515), (.335 + q * .036, .032, .455)], [.027, .027, .022], .008), .013)
    f = smin(f, s.yol([(.17, .66, -.42), (.27, .40, -.22), (.25, .12, -.40)], [.170, .118, .070], .06), .09); f = smin(f, s.yol([(.25, .06, -.44), (.27, .05, -.20)], [.062, .058], .03), .05); f = smin(f, s.elips((.21, .035, -.17), (.030, .030, .075), rot('y', -35)), .02)
    rng = np.random.default_rng(2); n = gaussian_filter(rng.standard_normal(f.shape).astype(np.float32), (1.3, 3.2, 1.8)); kil = 1 - np.exp(-np.clip(np.sqrt((P0[..., 0]) ** 2 + (P0[..., 1] - 1.25) ** 2 + (P0[..., 2] - .76) ** 2) - .13, 0, 9) / .04); f = f + .0055 * n / n.std() * kil * (P0[..., 1] > .17)
    B = yansi({'kalca': (None, (0, .72, -.40), (0, .74, -.36), .24, 0), 'bel': ('kalca', (0, .76, -.30), (0, .86, -.05), .28, 0), 'gogus': ('bel', (0, .90, -.02), (0, 1.05, .24), .30, 0), 'boyun': ('gogus', (0, 1.13, .34), (0, 1.22, .47), .19, 0), 'kafa': ('boyun', (0, 1.22, .48), (0, 1.29, .66), .17, 0),
        'cene': ('kafa', (0, 1.125, .60), (0, 1.095, .74), .075, 0), '_kol': ('gogus', (.32, 1.04, .30), (.43, .66, .30), .125, 1), '_onk': ('_kol', (.43, .66, .30), (.40, .30, .40), .105, 1), '_el': ('_onk', (.40, .28, .40), (.39, .06, .48), .085, 1), '_but': ('kalca', (.18, .64, -.40), (.27, .40, -.22), .135, 1), '_bal': ('_but', (.27, .40, -.22), (.25, .13, -.40), .095, 1), '_aya': ('_bal', (.25, .11, -.41), (.26, .05, -.20), .068, 1)})
    P = []
    for i in range(8):   # parmak eklemi üstünde yürüyüş
        a = i * 45; q = {'kalca': (0, 5 * sn(a), 3 * cs(a)), 'gogus': (2 * sn(2 * a), -8 * sn(a), 0), 'kafa': (-4 * sn(2 * a), 4 * sn(a), 0)}
        for y, d in (('L', 0), ('R', 180)):
            u, v = a + d, a + d + 200; q[y + 'kol'] = (-27 * cs(u), 0, 0); q[y + 'onk'] = (-34 * max(0, sn(u + 180)), 0, 0); q[y + 'el'] = (38 * max(0, sn(u + 180)), 0, 0); q[y + 'but'] = (-26 * cs(v) - 6, 0, 0); q[y + 'bal'] = (32 * max(0, sn(v + 180)) + 4, 0, 0); q[y + 'aya'] = (14 * cs(v), 0, 0)
        P.append(q)
    dik = {'kalca': (-36, 0, 0), 'bel': (-14, 0, 0), 'gogus': (-6, 0, 0), 'boyun': (20, 0, 0), 'kafa': (26, 0, 0), 'Lbut': (22, 0, 10), 'Rbut': (22, 0, -10), 'Lbal': (4, 0, 0), 'Rbal': (4, 0, 0), 'Laya': (10, 0, 0), 'Raya': (10, 0, 0)}
    kol = lambda L, R: {**{'L' + k: v for k, v in zip(('kol', 'onk', 'el'), L)}, **{'R' + k: (v[0], -v[1], -v[2]) for k, v in zip(('kol', 'onk', 'el'), R)}}
    G1, G2 = [(-6, 0, 26), (-78, -72, 0), (0, 0, 0)], [(-34, 0, 44), (-70, -30, 0), (0, 0, 0)]
    P.append({**dik, 'boyun': (22, 0, 0), 'kafa': (22, 0, 0), 'cene': (30, 0, 0), **kol([(-24, 0, 62), (-50, 10, 40), (0, 0, 0)], [(-24, 0, 62), (-50, 10, 40), (0, 0, 0)])})   # 9 kükreme
    P.append({**dik, **kol(G1, G2)}); P.append({**dik, **kol(G2, G1)})                                                                          # 10, 11 göğüs
    yar = {'kalca': (-14, 0, 0), 'bel': (-8, 0, 0), 'boyun': (10, 0, 0), 'kafa': (8, 0, 0), 'Lbut': (8, 0, 6), 'Rbut': (8, 0, -6)}
    P.append({**yar, 'gogus': (-6, 34, 0), **kol([(-18, 0, 88), (-26, 0, 10), (0, 0, 0)], [(-10, 0, 6), (-6, 0, 0), (0, 0, 0)])}); P.append({**yar, 'gogus': (4, -42, 0), **kol([(-82, 20, 20), (-20, 0, 0), (0, 0, 0)], [(6, 0, 12), (-10, 0, 0), (0, 0, 0)])})   # 12, 13 sol savuruş
    P.append({**yar, 'gogus': (-6, -34, 0), **kol([(-10, 0, 6), (-6, 0, 0), (0, 0, 0)], [(-18, 0, 88), (-26, 0, 10), (0, 0, 0)])}); P.append({**yar, 'gogus': (4, 42, 0), **kol([(6, 0, 12), (-10, 0, 0), (0, 0, 0)], [(-82, 20, 20), (-20, 0, 0), (0, 0, 0)])})   # 14, 15 sağ savuruş
    P.append({'kalca': (-42, 0, 0), 'bel': (10, 0, 0), 'gogus': (22, 0, 0), 'boyun': (22, 0, 0), 'kafa': (22, 0, 6), **kol([(20, 0, 14), (-34, -10, 0), (10, 0, 0)], [(14, 0, 18), (-28, -10, 0), (10, 0, 0)]), 'Lbut': (-34, 0, 22), 'Rbut': (-34, 0, -22), 'Lbal': (44, 0, 0), 'Rbal': (44, 0, 0), 'Laya': (-4, 0, 0), 'Raya': (-4, 0, 0)})   # 16 bitkin oturuş
    P.append({**dik, 'gogus': (0, 38, 8), 'kafa': (20, 20, 0), **kol([(-20, 0, 70), (-40, 0, 0), (0, 0, 0)], [(-20, 0, 60), (-50, 0, 0), (0, 0, 0)])}); P.append({**dik, 'gogus': (0, -38, -8), 'kafa': (20, -20, 0), **kol([(-20, 0, 60), (-50, 0, 0), (0, 0, 0)], [(-20, 0, 70), (-40, 0, 0), (0, 0, 0)])})   # 17, 18 silkinme
    yaz('goril', s, f, B, P, (26000, 7000, 1500), .14)
if __name__ == "__main__": kedi(); goril()
