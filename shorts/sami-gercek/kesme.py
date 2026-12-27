"""Kare 33-73 arası ustanın yüzüne kesme: scratch/ng -> scratch/nk"""
import cv2, numpy as np, os, shutil, sys
D = sys.argv[1]; os.makedirs(D + "/nk", exist_ok=True); A, B = 33, 73
for f in range(1, 193):
    if not A <= f < B: shutil.copy(f"{D}/ng/{f:03d}.png", f"{D}/nk/{f:03d}.png"); continue
    u = (f - A) / (B - A); w = 312 - 16 * u; h = w * 16 / 9; x, y = 720 - w, 338 - 4 * u; M = np.float32([[720 / w, 0, -x * 720 / w], [0, 720 / w, -y * 720 / w]]); im = cv2.imread(f"{D}/nf/{f:03d}.png"); im = cv2.warpAffine(im, M, (720, 1280), flags=cv2.INTER_LANCZOS4); im = cv2.bilateralFilter(im, 5, 12, 3); b = cv2.GaussianBlur(im, (0, 0), 2.4); im = cv2.addWeighted(im, 1.55, b, -.55, 0); im = np.clip(im + np.random.default_rng(f).normal(0, 2.2, im.shape[:2])[..., None], 0, 255); cv2.imwrite(f"{D}/nk/{f:03d}.png", im)
T = [cv2.resize(cv2.imread(f"{D}/nk/{f:03d}.png"), (250, 444), interpolation=cv2.INTER_AREA) for f in (30, 32, 33, 38, 46, 52, 58, 64, 70, 72, 73, 74, 78, 84, 92, 100)]; cv2.imwrite(D + "/p5.png", np.vstack([np.hstack(T[:8]), np.hstack(T[8:])]))
