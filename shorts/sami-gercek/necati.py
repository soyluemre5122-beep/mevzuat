"""Pırlantalı yüzüğü Necati'nin gaga parçasıyla değiştirir: scratch/nf/*.png -> scratch/ng/*.png"""
import cv2, numpy as np, os, sys
D = sys.argv[1]; os.makedirs(D + "/ng", exist_ok=True); im = lambda f: cv2.imread(f"{D}/nf/{f:03d}.png")
G={40:(375,650),44:(375,633),48:(369,589),52:(367,569),56:(353,569),60:(342,569),64:(344,528),68:(361,514),72:(386,517),76:(397,539),80:(408,553),88:(444,572),96:(481,611),104:(525,694),112:(542,767),120:(555,808),128:(580,858),136:(614,897),144:(583,892),152:(497,861),160:(431,878),168:(408,828),176:(389,806),184:(381,797),192:(372,794)}
K = sorted(G); g = lambda f: np.array([np.interp(f, K, [G[k][i] for k in K]) for i in (0, 1)])
# (yüzük merkezi x, genişlik, üst, alt) — 280'lik yakın plan ölçüleri
O = {66:(158,80,100,165),68:(152,85,110,175),72:(142,85,120,188),76:(142,99,96,180),80:(142,105,93,180),84:(138,110,100,195),92:(140,130,93,205),100:(138,150,43,180),108:(137,163,95,245),116:(139,168,48,205),124:(161,182,75,232),132:(148,190,62,222),136:(136,188,60,222),140:(157,185,60,222),148:(155,170,52,200),156:(117,140,95,205),164:(130,105,102,205),172:(135,90,92,175),180:(133,90,90,172),188:(138,87,85,170),190:(138,84,85,170),192:(138,84,85,170)}
A = {f: np.array([g(f)[0] + (cx - 140) / 2, g(f)[1] + (b - 140) / 2, w / 2, (b - t) / 2]) for f, (cx, w, t, b) in O.items()}   # x, alt y, genişlik, yükseklik
P = {}; ks = sorted(A)
for a, b in zip(ks, ks[1:]):   # ara kareler: optik akış + sürüklenme düzeltmesi
    y = [A[a][:2].copy()]; p = cv2.cvtColor(im(a), cv2.COLOR_BGR2GRAY)
    for f in range(a + 1, b + 1):
        q = cv2.cvtColor(im(f), cv2.COLOR_BGR2GRAY); c = y[-1]; m = np.zeros_like(p); w = int(A[a][2] * .7); m[max(0, int(c[1]) - w):int(c[1]) + w, max(0, int(c[0]) - w):int(c[0]) + w] = 255; s = cv2.goodFeaturesToTrack(p, 50, .01, 4, mask=m); n, ok, _ = cv2.calcOpticalFlowPyrLK(p, q, s, None, winSize=(25, 25), maxLevel=3); d = (n - s)[ok[:, 0] == 1].reshape(-1, 2); y.append(c + np.median(d, 0)); p = q
    e = A[b][:2] - y[-1]; 
    for i, f in enumerate(range(a, b + 1)): u = i / (b - a); P[f] = np.concatenate([y[i] + e * u, A[a][2:] * (1 - u) + A[b][2:] * u])
F = sorted(P); X = np.array([P[f] for f in F]); k = np.array([1, 2, 3, 2, 1]) / 9; Xs = np.stack([np.convolve(np.pad(X[:, i], 2, mode="edge"), k, "valid") for i in range(4)], 1); P = {f: np.concatenate([X[i, :2] * .6 + Xs[i, :2] * .4, Xs[i, 2:]]) for i, f in enumerate(F)}
CIK = {57: (366, 577), 58: (367, 571), 59: (364, 565), 60: (362, 556), 61: (357, 547), 62: (357, 541), 63: (359, 538), 64: (360, 535), 65: (361, 534), 66: (362, 533)}   # kanat parçayı çekerken
for f, q in CIK.items(): u = (f - 57) / 10; P[f] = np.array([*q, 42 * (.80 + .20 * min(1, u * 2)), 31.])
u_ = {f: P[f][:2].copy() for f in range(57, 72)}
for f in range(58, 71): P[f][:2] = (u_[f - 1] + 2 * u_[f] + u_[f + 1]) / 4
# gaga parçası (kare 168; 3x koordinat, taban kırık)
S = 4; pol = np.array([(345,92),(420,137),(490,187),(546,250),(573,308),(579,350),(566,396),(546,439),(537,402),(500,391),(432,386),(384,372),(338,344),(290,322),(313,288),(293,252),(325,216),(301,180),(337,143),(317,112)], float) / 3; org = im(168)[490:690, 260:480]; b_ = cv2.resize(org, None, fx=S, fy=S, interpolation=cv2.INTER_LANCZOS4).astype(np.float32); al = np.zeros(b_.shape[:2], np.uint8); cv2.fillPoly(al, [np.int32(pol * S)], 255, cv2.LINE_AA); al = cv2.GaussianBlur(cv2.erode(al, np.ones((5, 5))), (0, 0), 2.2).astype(np.float32) / 255
kir = np.array([(345,92),(317,112),(337,143),(301,180),(325,216),(293,252),(313,288),(290,322)], float) / 3 * S; h = np.zeros(al.shape, np.uint8); cv2.polylines(h, [np.int32(kir)], False, 255, int(5 * S)); h = cv2.GaussianBlur(h, (0, 0), 1.4 * S).astype(np.float32)[..., None] / 255; b_ = b_ * (1 - .62 * h) + np.array([92, 128, 150], np.float32) * .62 * h   # kırık yüz: kemik rengi
b_ = np.clip((b_ - 20) * 1.10 + 16, 0, 255); tb = np.array([310, 215.]) / 3 * S; uc = np.array([560, 330.]) / 3 * S; ek = uc - tb; ac0 = np.arctan2(ek[1], ek[0]); boy = np.hypot(*ek)
SOL = {34: (381, 650), 36: (380, 645), 38: (380, 642), 40: (378, 638), 42: (376, 635), 44: (374, 630), 46: (373, 622), 48: (372, 612), 50: (366, 587), 52: (362, 577), 54: (364, 577), 56: (364, 575)}; SAG = {48: (397, 602), 50: (390, 580), 52: (388, 572), 54: (388, 570), 56: (387, 570)}
def metal(I, x, y, R_, parlak=88, doy=88):
    hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[:I.shape[0], :I.shape[1]]; m = ((hsv[..., 1] < doy) & (hsv[..., 2] > parlak) & (np.hypot(xx - x, yy - y) < R_)).astype(np.uint8); return cv2.dilate(m, np.ones((5, 5)))
def sil(I, f):   # gagadayken görünen metal parıltısını kaldır
    J = I.copy()
    for G2, R_ in ((SOL, 15), (SAG, 11)):
        k = sorted(G2)
        if not k[0] <= f <= k[-1]: continue
        x, y = (np.interp(f, k, [G2[q][i] for q in k]) for i in (0, 1)); m = metal(J, x, y, R_); B = cv2.inpaint(J, m, 4, cv2.INPAINT_TELEA); B = cv2.addWeighted(B, .8, np.full_like(B, (38, 74, 96)), .2, 0) if G2 is SOL else B; w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.3)[..., None]; J = (J * (1 - w) + B * w).astype(np.uint8)
    return J
def onde(I, x, y):   # Sami'nin üst gagası: parçanın önünde kalır
    hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); m = ((hsv[..., 0] > 9) & (hsv[..., 0] < 32) & (hsv[..., 1] > 92) & (hsv[..., 2] > 92)).astype(np.uint8); m[int(y) + 6:] = 0; m[:, int(x) + 34:] = 0; m[:, :int(x) - 150] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5))); n, lb, st, _ = cv2.connectedComponentsWithStats(m); return cv2.GaussianBlur((lb == 1 + np.argmax(st[1:, 4])).astype(np.float32), (0, 0), 1.1) if n > 1 else m * 0.
# elle işaretlenen kalıntılar: kare -> (x, y, rx, ry)
IZ = [{45: (401, 616, 8, 10), 46: (400, 611, 9, 12), 48: (397, 603, 11, 15), 50: (391, 584, 11, 17), 52: (387, 571, 11, 18), 54: (387, 570, 12, 19), 56: (388, 570, 12, 18), 58: (387, 560, 11, 16), 60: (380, 547, 10, 14), 62: (374, 538, 8, 10)},
      {50: (367, 592, 9, 8), 52: (366, 584, 11, 8), 54: (366, 580, 12, 9), 56: (363, 578, 12, 9), 58: (356, 566, 11, 10)},
      {53: (361, 572, 8, 12), 54: (359, 566, 9, 16), 56: (358, 557, 9, 20), 58: (353, 556, 10, 18), 59: (348, 552, 10, 16), 60: (346, 544, 10, 16), 61: (343, 540, 10, 16), 62: (341, 534, 9, 16), 63: (342, 526, 9, 16), 64: (342, 520, 9, 17), 65: (343, 517, 9, 17), 66: (343, 517, 9, 16), 67: (344, 520, 7, 12)}]
def kazi(I, f):
    J = I.copy(); hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); sar = ((hsv[..., 0] > 12) & (hsv[..., 0] < 32) & (hsv[..., 1] > 88) & (hsv[..., 2] > 110)).astype(np.uint8); sar = cv2.morphologyEx(sar, cv2.MORPH_OPEN, np.ones((5, 5)))
    for n, Q in enumerate(IZ):
        k = sorted(Q)
        if not k[0] <= f <= k[-1]: continue
        x, y, a, b = (np.interp(f, k, [Q[q][i] for q in k]) for i in range(4)); m = np.zeros(I.shape[:2], np.uint8); cv2.ellipse(m, (round(x), round(y)), (round(a), round(b)), 0, 0, 360, 1, -1); m[sar > 0] = 0
        if n == 0:   # sağda düz arka plan: aynı satırın sağındaki renkle doldur
            w_ = 26; ref = cv2.GaussianBlur(J[:, round(x + a) + 5:round(x + a) + 5 + w_].astype(np.float32).mean(1, keepdims=True), (1, 15), 0); B = np.repeat(ref[:, None] if ref.ndim == 2 else ref, J.shape[1], 1)
        else: B = cv2.GaussianBlur(cv2.inpaint(J, m, 7, cv2.INPAINT_TELEA), (0, 0), 1.6).astype(np.float32)
        w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]; J = np.clip(J * (1 - w) + B * w + np.random.default_rng(f).normal(0, 1.2, J.shape) * w, 0, 255).astype(np.uint8)
    return J
def tak(I, f, on=1):
    x, y, w, hh = P[f]; cikis = f < 72; ust = np.zeros(I.shape[:2], np.float32) if cikis else None
    J = I.copy(); m = np.zeros(I.shape[:2], np.uint8); cv2.ellipse(m, (int(x), int(y - hh * .28)), (int(w * .62), int(hh * .62)), 0, 0, 360, 255, -1); cv2.ellipse(m, (int(x + w * .06), int(y - hh * .84)), (int(w * .38), int(hh * .32)), 0, 0, 360, 255, -1)
    R = I[int(y):int(y) + 1, :]; hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[:I.shape[0], :I.shape[1]]; ty = ((hsv[..., 1] < 105) & (hsv[..., 2] < 118) & (yy > y - hh * .20) & (np.abs(xx - x) < w * 1.4)).astype(np.uint8) * 255; ty = cv2.morphologyEx(ty, cv2.MORPH_OPEN, np.ones((5, 5))); ty = cv2.morphologyEx(ty, cv2.MORPH_CLOSE, np.ones((9, 9))); nn, lb, st, _ = cv2.connectedComponentsWithStats(ty); ty = (lb == (1 + np.argmax(st[1:, 4]))).astype(np.uint8) * 255 if nn > 1 else ty
    m[ty > 0] = 0
    if f < 67: m[:] = 0
    if cikis: m[ust > .5] = 0
    J = cv2.inpaint(I, m, 5, cv2.INPAINT_TELEA); br = cv2.GaussianBlur(J, (0, 0), 3); mm = cv2.GaussianBlur(m, (0, 0), 2)[..., None] / 255.; J = J * (1 - mm) + br * mm
    s = 1.40 * w / boy; aci = -np.pi * .47 - ac0; c, sn = np.cos(aci) * s, np.sin(aci) * s; hx, hy = x + w * .13, y + hh * .17; M = np.array([[c, -sn, hx - c * tb[0] + sn * tb[1]], [sn, c, hy - sn * tb[0] - c * tb[1]]], np.float32); H, W = I.shape[:2]; a = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_AREA); col = cv2.warpAffine(b_, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.GaussianBlur(a, (0, 0), .7); tm = cv2.GaussianBlur(cv2.threshold(cv2.GaussianBlur(ty, (0, 0), 5), 127, 255, cv2.THRESH_BINARY)[1], (0, 0), 1.4) / 255.; a = a * (1 - tm) * np.clip((y + hh * .13 - yy) / 4 + .5, 0, 1)
    if cikis: a = a * (1 - ust)
    gol = cv2.GaussianBlur(np.roll(a, (5, 3), (0, 1)), (0, 0), 5) * .35 * tm; J = J * (1 - gol[..., None]); a = (a * on * {57: .4, 58: .8}.get(f, 1))[..., None]; return np.clip(J * (1 - a) + col * a, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    from multiprocessing import Pool
    def yap(f): I = im(f); I = kazi(sil(I, f), f); J = tak(I, f) if f >= 57 else I; cv2.imwrite(f"{D}/ng/{f:03d}.png", J)
    with Pool(4) as p: p.map(yap, range(1, 193))
    M_ = lambda f: tuple(int(np.interp(f, (34, 38, 46, 48, 50, 56, 60, 66, 72), v)) for v in ((381, 380, 373, 375, 372, 370, 362, 354, 378), (645, 635, 615, 605, 582, 570, 548, 522, 515)))
    def z(f): x, y = M_(f); return cv2.putText(cv2.resize(cv2.imread(f"{D}/ng/{f:03d}.png")[y - 45:y + 45, x - 45:x + 45], (250, 250), interpolation=cv2.INTER_CUBIC), str(f), (4, 22), 0, .7, (0, 0, 255), 2)
    L = [36, 40, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 70, 71, 72, 73, 74]; cv2.imwrite(D + "/p4.png", np.vstack([np.hstack([z(f) for f in L[i:i + 8]]) for i in range(0, 32, 8)]))
