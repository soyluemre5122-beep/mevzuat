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
for f, q in CIK.items(): u = (f - 57) / 10; P[f] = np.array([*q, 42 * (.62 + .38 * u ** .8), 31.])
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
def tak(I, f, on=1):
    x, y, w, hh = P[f]; cikis = f < 72; ust = onde(I, x, y) if cikis else None; asil = I
    if f < 67: q = metal(I, x - 2, y - 16, 27, 70, 80); yy, xx = np.mgrid[:I.shape[0], :I.shape[1]]; q[:, :int(x) - 16] = 0; I = np.where(cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1)[..., None] > .3, cv2.inpaint(I, q, 4, cv2.INPAINT_TELEA), I)
    J = I.copy(); m = np.zeros(I.shape[:2], np.uint8); cv2.ellipse(m, (int(x), int(y - hh * .28)), (int(w * .62), int(hh * .62)), 0, 0, 360, 255, -1); cv2.ellipse(m, (int(x + w * .06), int(y - hh * .84)), (int(w * .38), int(hh * .32)), 0, 0, 360, 255, -1)
    R = I[int(y):int(y) + 1, :]; hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[:I.shape[0], :I.shape[1]]; ty = ((hsv[..., 1] < 105) & (hsv[..., 2] < 118) & (yy > y - hh * .20) & (np.abs(xx - x) < w * 1.4)).astype(np.uint8) * 255; ty = cv2.morphologyEx(ty, cv2.MORPH_OPEN, np.ones((5, 5))); ty = cv2.morphologyEx(ty, cv2.MORPH_CLOSE, np.ones((9, 9))); nn, lb, st, _ = cv2.connectedComponentsWithStats(ty); ty = (lb == (1 + np.argmax(st[1:, 4]))).astype(np.uint8) * 255 if nn > 1 else ty
    m[ty > 0] = 0
    if f < 67: m[:] = 0
    if cikis: m[ust > .5] = 0
    J = cv2.inpaint(I, m, 5, cv2.INPAINT_TELEA); br = cv2.GaussianBlur(J, (0, 0), 3); mm = cv2.GaussianBlur(m, (0, 0), 2)[..., None] / 255.; J = J * (1 - mm) + br * mm
    s = 1.40 * w / boy; aci = -np.pi * .47 - ac0; c, sn = np.cos(aci) * s, np.sin(aci) * s; hx, hy = x + w * .13, y + hh * .17; M = np.array([[c, -sn, hx - c * tb[0] + sn * tb[1]], [sn, c, hy - sn * tb[0] - c * tb[1]]], np.float32); H, W = I.shape[:2]; a = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_AREA); col = cv2.warpAffine(b_, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.GaussianBlur(a, (0, 0), .7); tm = cv2.GaussianBlur(cv2.threshold(cv2.GaussianBlur(ty, (0, 0), 5), 127, 255, cv2.THRESH_BINARY)[1], (0, 0), 1.4) / 255.; a = a * (1 - tm) * np.clip((y + hh * .13 - yy) / 4 + .5, 0, 1)
    if cikis: a = a * (1 - ust)
    gol = cv2.GaussianBlur(np.roll(a, (5, 3), (0, 1)), (0, 0), 5) * .35 * tm; J = J * (1 - gol[..., None]); a = (a * on * min(1, (f - 56) / 3))[..., None]; return np.clip(J * (1 - a) + col * a, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    from multiprocessing import Pool
    def yap(f): I = im(f); J = tak(I, f) if f >= 57 else sil(I, f); cv2.imwrite(f"{D}/ng/{f:03d}.png", J)
    with Pool(4) as p: p.map(yap, range(1, 193))
    z = lambda L: np.hstack([cv2.putText(cv2.resize(cv2.imread(f"{D}/ng/{f:03d}.png")[430:690, 250:450], (200, 260)), str(f), (4, 22), 0, .7, (0, 0, 255), 2) for f in L]); cv2.imwrite(D + "/p2.png", np.vstack([z(range(34, 54, 2)), z(range(53, 63)), z(range(63, 73))]))
