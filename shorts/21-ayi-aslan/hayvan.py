"""Ayı ve aslan: SDF heykel (ağız açık yontulur, pozda çene kapanır) -> model/<ad><lod>.bin
uint32 [n, m, P] | P*n*(konum3, normal3) | n*4 ek (tür, kıl boyu, yele, koyuluk) | indeks.  tür: 0 kürk 1 göz 2 burun/deri 3 ağız içi 4 diş/tırnak"""
import os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K + '/../20-goril-kedi')
import importlib.util
sp = importlib.util.spec_from_file_location('h20', K + '/../20-goril-kedi/hayvan.py'); h = importlib.util.module_from_spec(sp); sp.loader.exec_module(h)
Alan, smin, smax, rot, A, ag, normal, agirlik, pozla, yansi, sn, cs = h.Alan, h.smin, h.smax, h.rot, np.array, h.ag, h.normal, h.agirlik, h.pozla, h.yansi, h.sn, h.cs
st = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def yaz(ad, s, parcalar, B, pozlar, hedefler, yum, kil, isle):
    f = None
    for i, p in parcalar: f = p if f is None else np.minimum(f, p)
    for j, hd in enumerate(hedefler):
        p, t = ag(s, f, hd); q = ((p - s.lo) / s.h).T; d = np.stack([map_coordinates(a.astype(np.float32), q, order=1, mode='nearest') for _, a in parcalar], 1); tur = A([i for i, _ in parcalar])[d.argmin(1)].astype(float)
        w = isle(p, tur, agirlik(p, B, yum), list(B)); P = [p] + [pozla(p, w, B, r) for r in pozlar]; ek = np.stack([tur, kil(p, tur), *([np.zeros(len(p))] * 2)], 1); ek[:, 2] = getattr(kil, 'yele', lambda p: 0 * p[:, 0])(p)
        with open(f'{K}/../model/{ad}{j}.bin', 'wb') as o: o.write(A([len(p), len(t) * 3, len(P)], np.uint32).tobytes() + np.stack([np.concatenate([r, normal(r, t)], 1) for r in P]).astype(np.float32).tobytes() + ek.astype(np.float32).tobytes() + t.astype(np.uint32).tobytes())
        print(ad, j, len(p), len(t), len(P))
def cene_isle(cizgi, z0):   # alt çene/ağız altı yalnızca çene kemiğine, üstü kafaya
    def f(p, tur, w, ad):
        c, k = ad.index('cene'), ad.index('kafa'); y = cizgi(p[:, 2]); alt = (p[:, 1] < y) & (p[:, 2] > z0); ust = (p[:, 1] >= y) & (p[:, 2] > z0 - .1); w[ust, k] += w[ust, c]; w[ust, c] = 0
        o = st(z0, z0 + .06, p[:, 2]) * (w[:, c] + w[:, k]); w[alt, k] = ((w[:, c] + w[:, k]) - o)[alt]; w[alt, c] = o[alt]; return w
    return f
def pozlar(kap, rr=1.0):   # kap: çeneyi kapatan açı
    P = []; C = lambda a: (kap * (1 - a), 0, 0)
    for i in range(8):   # dörtnal
        a = i * 45; q = {'bel': (-7 * sn(a), 0, 0), 'gogus': (13 * sn(a), 0, 0), 'boyun': (-4 * sn(a) + 6, 0, 0), 'kafa': (-4 * sn(a) + 4, 0, 0), 'k1': (24 + 10 * sn(a + 60), 0, 0), 'k2': (16 * sn(a), 0, 0), 'cene': C(.35), 'yer': False}
        for y, d in (('L', 0), ('R', 32)):
            u, v = a + d, a + 190 + d; q[y + 'kol'] = (6 - 40 * cs(u) * rr, 0, 0); q[y + 'onk'] = (-8 - 52 * max(0, sn(u + 180)), 0, 0); q[y + 'pat'] = (46 * max(0, sn(u + 180)), 0, 0)
            q[y + 'but'] = (4 - 36 * cs(v) * rr, 0, 0); q[y + 'bal'] = (6 + 36 * max(0, sn(v + 180)), 0, 0); q[y + 'aya'] = (-30 * max(0, sn(v + 180)) + 12 * cs(v), 0, 0)
        q['kay'] = (0, -.05 + .15 * max(0, sn(a + 200)), 0); P.append(q)
    P.append({'cene': C(0)}); P.append({'cene': C(1), 'boyun': (-4, 0, 0), 'kafa': (0, 0, 0), 'gogus': (-3, 0, 0), 'Lkol': (-10, 0, 3), 'Rkol': (4, 0, -3)})                     # 9 ayakta, 10 kükreme
    dik = {'bel': (-50, 0, 0), 'gogus': (-6, 0, 0), 'boyun': (24, 0, 0), 'kafa': (22, 0, 0), 'Lbut': (36, 0, 7), 'Rbut': (36, 0, -7), 'Lbal': (16, 0, 0), 'Rbal': (16, 0, 0), 'Laya': (2, 0, 0), 'Raya': (2, 0, 0), 'k1': (40, 0, 0)}
    P.append({**dik, 'cene': C(1), 'Lkol': (-86, 0, 40), 'Lonk': (-30, 0, 0), 'Rkol': (-30, 0, -14), 'Ronk': (-46, 0, 0)}); P.append({**dik, 'gogus': (8, -30, 0), 'cene': C(1), 'Lkol': (-52, -14, -6), 'Lonk': (-8, 0, 0), 'Lpat': (30, 0, 0), 'Rkol': (-24, 0, -20), 'Ronk': (-50, 0, 0)})   # 11, 12 dikilip pençe
    P.append({'bel': (-6, 0, 0), 'gogus': (-12, 24, 0), 'boyun': (4, 0, 0), 'cene': C(.7), 'Rkol': (-62, 0, -38), 'Ronk': (-34, 0, 0), 'Lkol': (4, 0, 0)}); P.append({'bel': (4, 0, 0), 'gogus': (2, -28, 0), 'cene': C(.9), 'Rkol': (-58, 26, 22), 'Ronk': (-4, 0, 0), 'Rpat': (30, 0, 0), 'Lkol': (12, 0, 0)})   # 13, 14 yandan pençe
    P.append({'bel': (4, 0, 0), 'gogus': (12, 0, 0), 'boyun': (16, 0, 0), 'kafa': (-26, 0, 0), 'cene': C(1), 'Lkol': (-32, 0, 5), 'Rkol': (-20, 0, -5), 'Lbut': (24, 0, 0), 'Rbut': (18, 0, 0)})                                           # 15 ısırma hamlesi
    P.append({'gogus': (4, 18, 10), 'boyun': (-6, 26, 0), 'kafa': (0, 14, 12), 'cene': C(.8), 'Lkol': (14, 0, 16), 'Rkol': (-16, 0, -4), 'Lbut': (-10, 0, 6)})                                                                                # 16 darbe yeme
    yat = {'bel': (0, 0, 0), 'Lkol': (-58, 0, 8), 'Rkol': (-58, 0, -8), 'Lonk': (-26, 0, 0), 'Ronk': (-26, 0, 0), 'Lpat': (0, 0, 0), 'Rpat': (0, 0, 0), 'Lbut': (-62, 0, 16), 'Rbut': (-62, 0, -16), 'Lbal': (100, 0, 0), 'Rbal': (100, 0, 0), 'Laya': (-34, 0, 0), 'Raya': (-34, 0, 0), 'k1': (24, 30, 0), 'k2': (-10, 40, 0)}
    P.append({**yat, 'gogus': (6, 0, 0), 'boyun': (32, 0, 0), 'kafa': (-4, 0, 0), 'cene': C(0)}); P.append({**yat, 'cene': C(.25), 'boyun': (4, 0, 0)})                                                                                       # 17 uyku/pes, 18 yatıp bakma
    return P
def kemik(hip, diz, bil, aya, om, dir_, el, pat, bas, cene, ry, kuy):
    return yansi({'bel': (None, (0, hip[1], -.1), (0, hip[1], hip[2]), .30, 0), 'gogus': ('bel', (0, hip[1], -.05), (0, hip[1], .45), .32, 0), 'boyun': ('gogus', (0, bas[1] - .20, .55), (0, bas[1] - .06, bas[2] - .16), .22, 0), 'kafa': ('boyun', (0, bas[1] - .04, bas[2] - .12), (0, bas[1], bas[2] + .16), .19, 0), 'cene': ('kafa', cene[0], cene[1], .08, 0),
        '_kol': ('gogus', om, dir_, ry[0], 1), '_onk': ('_kol', dir_, el, ry[1], 1), '_pat': ('_onk', el, pat, ry[2], 1), '_but': ('bel', hip, diz, ry[3], 1), '_bal': ('_but', diz, bil, ry[4], 1), '_aya': ('_bal', bil, aya, ry[5], 1), 'k1': ('bel', kuy[0], kuy[1], .06, 0), 'k2': ('k1', kuy[1], kuy[2], .06, 0)})
def pence(s, f, x, y, z, gen, r, n, tir):   # parmaklar ve tırnaklar
    T = None
    for q in range(n):
        u = (q / (n - 1) - .5) * gen; dz = -.35 * abs(u); f = smin(f, s.elips((x + u, y, z + dz), (r, r * .85, r * 1.5)), r * .5); k = s.yol([(x + u, y + r * .25, z + dz + r * 1.25), (x + u, y + r * .15, z + dz + r * 1.25 + tir * .6), (x + u, y - r * .5, z + dz + r * 1.25 + tir)], [r * .28, r * .2, r * .05], .004); T = k if T is None else np.minimum(T, k)
    return f, T
def pur(sekil, sig, tohum, ): n = gaussian_filter(np.random.default_rng(tohum).standard_normal(sekil).astype(np.float32), sig); return n / n.std()

def aslan():
    s = Alan((-.50, -.02, -1.62), (.50, 1.72, 1.42), .0105); P0 = s.P; ay = P0.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay; Y, Z = ay[..., 1], ay[..., 2]
    f = s.elips((0, .87, .32), (.215, .30, .38)); f = smin(f, s.elips((0, .87, -.16), (.185, .225, .46)), .14); f = smin(f, s.elips((0, .92, -.60), (.185, .23, .28)), .14); f = smin(f, s.elips((.11, .98, .38), (.11, .20, .20)), .10); f = smin(f, s.koni((0, 1.00, .50), (0, 1.17, .84), .21, .165), .12)
    k = s.elips((0, 1.235, .97), (.128, .125, .17)); k = smin(k, s.koni((0, 1.205, 1.05), (0, 1.168, 1.225), .080, .060), .06); k = smin(k, s.koni((0, 1.275, 1.08), (0, 1.205, 1.235), .034, .028), .03); k = smin(k, s.elips((.040, 1.160, 1.225), (.046, .040, .050)), .03); k = smin(k, s.elips((.085, 1.20, 1.0), (.065, .075, .10)), .05); k = smin(k, s.yol([(.030, 1.285, 1.115), (.085, 1.287, 1.075)], [.026, .028], .02), .03)
    kul = s.elips((.135, 1.365, .90), (.052, .055, .026), rot('z', -28)); kul = smax(kul, -s.elips((.140, 1.368, .925), (.034, .038, .022), rot('z', -28)), .012); k = smin(k, kul, .025); k = smax(k, -s.elips((.0565, 1.240, 1.146), (.028, .0165, .028)), .010)
    cen = s.yol([(.055, 1.095, .98), (.045, 1.030, 1.10), (.018, .998, 1.185)], [.046, .036, .030], .03); cen = smin(cen, s.elips((0, 1.02, 1.12), (.052, .026, .09)), .03); f = smin(smin(f, k, .05), cen, .025)
    agz = s.koni((0, 1.112, 1.03), (0, 1.085, 1.24), .034, .058); f = smax(f, -np.maximum(agz, .02 - Z + 1.02), .010); agi = np.abs(agz) + .0; agi = np.where((np.abs(f) < .02) & (agz < .012), f - .004, 9)
    dil = s.elips((0, 1.052, 1.12), (.030, .012, .085), rot('x', 12)); dis = None
    for a, b, r in (((.040, 1.128, 1.225), (.041, 1.062, 1.232), .0125), ((.032, 1.030, 1.185), (.034, 1.085, 1.197), .0105), ((.050, 1.128, 1.13), (.050, 1.096, 1.13), .011), ((.043, 1.050, 1.10), (.043, 1.080, 1.10), .010)): e = s.koni(a, b, r, .002); dis = e if dis is None else np.minimum(dis, e)
    for q in range(3): dis = np.minimum(dis, s.koni((.007 + q * .012, 1.128, 1.248), (.007 + q * .012, 1.110, 1.250), .006, .004)); dis = np.minimum(dis, s.koni((.006 + q * .009, 1.030, 1.200), (.006 + q * .009, 1.046, 1.203), .005, .003))
    bur = s.elips((0, 1.214, 1.262), (.030, .016, .022)); bur = smin(bur, s.elips((0, 1.194, 1.268), (.012, .020, .013)), .012); bur = smax(bur, -s.elips((.017, 1.206, 1.284), (.008, .005, .012)), .004); goz = s.elips((.0555, 1.240, 1.118), (.0245, .0245, .0245))
    f = smin(f, s.yol([(.13, .90, .40), (.165, .60, .32), (.15, .20, .40)], [.125, .085, .056], .05), .08); f = smin(f, s.yol([(.15, .20, .40), (.15, .075, .44)], [.056, .056], .02), .03); f = smin(f, s.elips((.15, .055, .485), (.070, .052, .088)), .03); f, t1 = pence(s, f, .15, .040, .555, .105, .025, 4, .028)
    f = smin(f, s.yol([(.115, .88, -.58), (.155, .60, -.42)], [.165, .098], .05), .09); f = smin(f, s.yol([(.155, .60, -.42), (.145, .30, -.735), (.145, .085, -.665)], [.082, .046, .048], .03), .04); f = smin(f, s.elips((.145, .050, -.60), (.062, .048, .088)), .03); f, t2 = pence(s, f, .145, .038, -.53, .095, .023, 4, .02)
    f = smin(f, s.yol([(0, 1.02, -.84), (0, .84, -1.06), (0, .56, -1.20), (0, .36, -1.34), (0, .30, -1.46)], [.045, .032, .026, .024, .022], .03), .05); f = smin(f, s.elips((0, .30, -1.48), (.042, .05, .09)), .03); f = f + .0022 * pur(f.shape, (1.5, 2.5, 3), 4) * (Y < 1.1)
    B = kemik((.115, .86, -.58), (.155, .60, -.42), (.145, .30, -.735), (.145, .05, -.56), (.13, .92, .40), (.165, .60, .32), (.15, .18, .41), (.15, .05, .53), (0, 1.235, .97), ((0, 1.10, .96), (0, 1.01, 1.18)), (.105, .070, .062, .135, .070, .058), ((0, 1.00, -.86), (0, .62, -1.17), (0, .30, -1.50)))
    def yele(p):   # yüzün arkasında ve göğüste
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; yuz = np.sqrt((x / .125) ** 2 + ((y - 1.20) / .165) ** 2 + ((z - 1.17) / .20) ** 2); m = st(1.0, 1.35, yuz) * st(.28, .62, z + .55 * (y - 1.0)) * st(.52, .74, y); m[np.sqrt(((x - .137) / .055) ** 2 + ((y - 1.368) / .06) ** 2 + ((z - .91) / .04) ** 2) < 1.2] *= .15; m *= 1 - st(1.0, 1.06, z) * st(1.16, 1.10, y); return np.maximum(m, st(.10, .0, np.sqrt(x ** 2 + (y - .30) ** 2 + (z + 1.48) ** 2)) * .45)
    def kil(p, tur): x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; b = .013 * st(.05, .5, y) + .006; b = np.where((z > .98) & (y > .96), .0055, b); return np.where(tur == 0, b + .125 * yele(p), 0)
    kil.yele = yele; yaz('aslan', s, [(0, f), (3, agi), (3, dil), (4, dis), (2, bur), (1, goz), (4, np.minimum(t1, t2))], B, pozlar(-31), (34000, 7000, 1500, 420), .12, kil, cene_isle(lambda z: 1.105 - .10 * (z - 1.0), .99))
def ayi():
    s = Alan((-.60, -.02, -1.10), (.60, 1.62, 1.52), .0105); P0 = s.P; ay = P0.copy(); ay[..., 0] = np.abs(ay[..., 0]); s.P = ay; Y, Z = ay[..., 1], ay[..., 2]
    f = s.elips((0, .86, .28), (.32, .36, .42)); f = smin(f, s.elips((0, .80, -.18), (.325, .345, .48)), .16); f = smin(f, s.elips((0, .86, -.58), (.30, .32, .32)), .16); f = smin(f, s.elips((0, 1.13, .28), (.17, .17, .27)), .14); f = smin(f, s.elips((.18, .98, .40), (.15, .22, .22)), .10); f = smin(f, s.koni((0, .98, .55), (0, 1.08, .86), .25, .19), .13)
    k = s.elips((0, 1.135, .97), (.165, .150, .175)); k = smin(k, s.elips((.09, 1.09, .96), (.10, .10, .12)), .06); k = smin(k, s.koni((0, 1.095, 1.08), (0, 1.070, 1.29), .092, .062), .07); k = smin(k, s.elips((.028, 1.040, 1.29), (.040, .032, .050)), .03); k = smin(k, s.yol([(.040, 1.195, 1.105), (.085, 1.190, 1.07)], [.026, .024], .02), .035)
    kul = s.elips((.142, 1.285, .885), (.055, .058, .032), rot('z', -30)); kul = smax(kul, -s.elips((.147, 1.288, .915), (.033, .036, .024), rot('z', -30)), .012); k = smin(k, kul, .03); k = smax(k, -s.elips((.066, 1.152, 1.132), (.020, .015, .022)), .016)
    cen = s.yol([(.060, .985, .99), (.045, .925, 1.12), (.018, .895, 1.255)], [.050, .036, .027], .03); cen = smin(cen, s.elips((0, .915, 1.15), (.048, .026, .10)), .03); f = smin(smin(f, k, .05), cen, .025)
    agz = s.koni((0, 1.000, 1.06), (0, .968, 1.31), .032, .054); f = smax(f, -np.maximum(agz, .02 - Z + 1.05), .010); agi = np.where((np.abs(f) < .02) & (agz < .012), f - .004, 9); dil = s.elips((0, .945, 1.16), (.028, .012, .095), rot('x', 13)); dis = None
    for a, b, r in (((.034, 1.010, 1.290), (.035, .950, 1.298), .0115), ((.030, .925, 1.245), (.031, .975, 1.257), .010), ((.044, 1.012, 1.18), (.044, .985, 1.18), .011), ((.038, .945, 1.15), (.038, .970, 1.15), .010)): e = s.koni(a, b, r, .002); dis = e if dis is None else np.minimum(dis, e)
    for q in range(3): dis = np.minimum(dis, s.koni((.006 + q * .010, 1.010, 1.318), (.006 + q * .010, .994, 1.320), .0055, .004)); dis = np.minimum(dis, s.koni((.005 + q * .008, .922, 1.262), (.005 + q * .008, .938, 1.265), .005, .003))
    bur = s.elips((0, 1.098, 1.340), (.036, .028, .026)); bur = smax(bur, -s.elips((.016, 1.094, 1.366), (.009, .008, .014)), .004); goz = s.elips((.0635, 1.152, 1.118), (.0165, .0165, .0165))
    f = smin(f, s.yol([(.19, .88, .42), (.235, .54, .35), (.215, .18, .40)], [.165, .118, .090], .06), .09); f = smin(f, s.yol([(.215, .18, .40), (.215, .09, .43)], [.090, .078], .02), .03); f = smin(f, s.elips((.215, .062, .485), (.092, .058, .105)), .04); f, t1 = pence(s, f, .215, .046, .575, .145, .027, 5, .062)
    f = smin(f, s.yol([(.17, .80, -.56), (.22, .48, -.42), (.205, .15, -.62)], [.205, .135, .086], .07), .10); f = smin(f, s.yol([(.205, .075, -.65), (.21, .058, -.45)], [.070, .066], .03), .05); f, t2 = pence(s, f, .21, .042, -.375, .13, .025, 5, .042); f = smin(f, s.koni((0, .98, -.87), (0, .90, -.95), .055, .04), .04); f = f + .0035 * pur(f.shape, (2, 3.5, 4), 7) * (Z < .95)
    B = kemik((.17, .80, -.56), (.22, .48, -.42), (.205, .13, -.64), (.21, .055, -.42), (.19, .90, .42), (.235, .54, .35), (.215, .16, .41), (.215, .055, .55), (0, 1.135, .97), ((0, .99, .98), (0, .905, 1.25)), (.145, .105, .092, .175, .108, .078), ((0, .98, -.86), (0, .92, -.93), (0, .88, -1.0)))
    def kil(p, tur): x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; b = .022 + .048 * st(.10, .55, y) + .03 * st(1.02, 1.25, y) * st(.62, .3, np.abs(z - .1)); b = np.where(z > .86, b * (1 - .90 * st(.88, 1.08, z)), b); return np.where(tur == 0, b, 0)
    yaz('ayi', s, [(0, f), (3, agi), (3, dil), (4, dis), (2, bur), (1, goz), (4, np.minimum(t1, t2))], B, pozlar(-27, .85), (34000, 7000, 1500, 420), .12, kil, cene_isle(lambda z: .995 - .10 * (z - 1.05), 1.02))
if __name__ == '__main__': [globals()[a]() for a in (sys.argv[1:] or ['aslan', 'ayi'])]
