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
# gaga parçası (kare 168; 3x koordinat, taban kırık)
S = 4; pol = np.array([(345,92),(420,137),(490,187),(546,250),(573,308),(579,350),(566,396),(546,439),(537,402),(500,391),(432,386),(384,372),(338,344),(290,322),(313,288),(293,252),(325,216),(301,180),(337,143),(317,112)], float) / 3; org = im(168)[490:690, 260:480]; b_ = cv2.resize(org, None, fx=S, fy=S, interpolation=cv2.INTER_LANCZOS4).astype(np.float32); al = np.zeros(b_.shape[:2], np.uint8); cv2.fillPoly(al, [np.int32(pol * S)], 255, cv2.LINE_AA); al = cv2.GaussianBlur(cv2.erode(al, np.ones((5, 5))), (0, 0), 2.2).astype(np.float32) / 255
kir = np.array([(345,92),(317,112),(337,143),(301,180),(325,216),(293,252),(313,288),(290,322)], float) / 3 * S; h = np.zeros(al.shape, np.uint8); cv2.polylines(h, [np.int32(kir)], False, 255, int(5 * S)); h = cv2.GaussianBlur(h, (0, 0), 1.4 * S).astype(np.float32)[..., None] / 255; b_ = b_ * (1 - .62 * h) + np.array([92, 128, 150], np.float32) * .62 * h   # kırık yüz: kemik rengi
b_ = np.clip((b_ - 20) * 1.10 + 16, 0, 255); tb = np.array([310, 215.]) / 3 * S; uc = np.array([560, 330.]) / 3 * S; ek = uc - tb; ac0 = np.arctan2(ek[1], ek[0]); boy = np.hypot(*ek)
def tak(I, f, on=1):
    x, y, w, hh = P[f]; J = I.copy(); m = np.zeros(I.shape[:2], np.uint8); cv2.ellipse(m, (int(x), int(y - hh * .28)), (int(w * .62), int(hh * .62)), 0, 0, 360, 255, -1); cv2.ellipse(m, (int(x + w * .06), int(y - hh * .84)), (int(w * .38), int(hh * .32)), 0, 0, 360, 255, -1)
    R = I[int(y):int(y) + 1, :]; hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[:I.shape[0], :I.shape[1]]; ty = ((hsv[..., 1] < 105) & (hsv[..., 2] < 118) & (yy > y - hh * .20) & (np.abs(xx - x) < w * 1.4)).astype(np.uint8) * 255; ty = cv2.morphologyEx(ty, cv2.MORPH_OPEN, np.ones((5, 5))); ty = cv2.morphologyEx(ty, cv2.MORPH_CLOSE, np.ones((9, 9))); nn, lb, st, _ = cv2.connectedComponentsWithStats(ty); ty = (lb == (1 + np.argmax(st[1:, 4]))).astype(np.uint8) * 255 if nn > 1 else ty
    m[ty > 0] = 0; J = cv2.inpaint(I, m, 5, cv2.INPAINT_TELEA); br = cv2.GaussianBlur(J, (0, 0), 3); mm = cv2.GaussianBlur(m, (0, 0), 2)[..., None] / 255.; J = J * (1 - mm) + br * mm
    s = 1.40 * w / boy; aci = -np.pi * .47 - ac0; c, sn = np.cos(aci) * s, np.sin(aci) * s; hx, hy = x + w * .13, y + hh * .17; M = np.array([[c, -sn, hx - c * tb[0] + sn * tb[1]], [sn, c, hy - sn * tb[0] - c * tb[1]]], np.float32); H, W = I.shape[:2]; a = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_AREA); col = cv2.warpAffine(b_, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.GaussianBlur(a, (0, 0), .7); tm = cv2.GaussianBlur(cv2.threshold(cv2.GaussianBlur(ty, (0, 0), 5), 127, 255, cv2.THRESH_BINARY)[1], (0, 0), 1.4) / 255.; a = a * (1 - tm) * np.clip((y + hh * .13 - yy) / 4 + .5, 0, 1); gol = cv2.GaussianBlur(np.roll(a, (5, 3), (0, 1)), (0, 0), 5) * .35 * tm; J = J * (1 - gol[..., None]); a = (a * on)[..., None]; return np.clip(J * (1 - a) + col * a, 0, 255).astype(np.uint8)
OF = {34: (0, -14), 40: (0, -12), 44: (0, -8), 48: (2, 26), 52: (-4, 6), 56: (12, 2), 60: (18, -34), 64: (12, -20), 66: (8, -8)}; ok_ = sorted(OF)
def boya(I, f):   # gagadayken görünen metal parıltısını kemik-sarıya çevir
    x, y = g(f) + np.array([np.interp(f, ok_, [OF[k][i] for k in ok_]) for i in (0, 1)]); R_ = 25 if f < 58 else 31; hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV).astype(np.float32); yy, xx = np.mgrid[:I.shape[0], :I.shape[1]]; bol = np.exp(-(((xx - x) / R_) ** 2 + ((yy - y) / R_) ** 2) ** 3); gri = np.clip((112 - hsv[..., 1]) / 30, 0, 1) * np.clip((hsv[..., 2] - 70) / 40, 0, 1); k = cv2.GaussianBlur((gri * bol).astype(np.float32), (0, 0), 1.6)[..., None]; L = cv2.GaussianBlur(hsv[..., 2], (0, 0), 1.6)[..., None] / 255; L = .30 + .58 * L; sari = np.concatenate([L * 70, L * 165, L * 212], -1); return np.clip(I * (1 - k) + sari * k, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    from multiprocessing import Pool
    def yap(f): I = im(f); J = tak(I, f) if f >= 67 else boya(I, f) if f >= 34 else I; cv2.imwrite(f"{D}/ng/{f:03d}.png", J)
    with Pool(4) as p: p.map(yap, range(1, 193))
    T = []
    for f in (40,48,52,56,60,64,67,68,72,76,84,92,100,108,116,124,132,140,148,156,164,172,184,192): x, y = map(int, g(f)); I = cv2.copyMakeBorder(cv2.imread(f"{D}/ng/{f:03d}.png"), 130, 130, 130, 130, cv2.BORDER_REPLICATE)[y:y + 260, x:x + 260]; cv2.putText(I, str(f), (6, 26), 0, .8, (0, 0, 255), 2); T.append(I)
    cv2.imwrite(D + "/n6.png", np.vstack([np.hstack(T[i:i + 8]) for i in range(0, 24, 8)]))
