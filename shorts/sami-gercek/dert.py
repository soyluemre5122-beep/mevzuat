"""Sami "Dert ortağı": yalnızca Flow klibinin kurgusu -> marti-sami-dert.mp4"""
import asyncio, os, subprocess, numpy as np
import certifi; certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts; SR = 48000; S = "build/s1.mp4"; sh = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, capture_output=True).stdout
pcm = lambda f, af: np.frombuffer(sh("-i", f, "-af", af, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"), np.float32).copy()
# (kaynak baş, son, yavaşlatma, kırpma x,y,w, yakınlaşma)
P = [(6.95, 7.62, 2.3, 0, 350, 452, .05), (.05, .92, 3.1, 292, 128, 420, .13), (.92, 1.40, 1.25, 292, 128, 420, .02), (2.50, 3.86, 1, 262, 150, 410, .03), (7.50, 8.0, 3.0, 18, 372, 400, .05)]
sure = [round((b - a) * k * 24) / 24 for a, b, k, *_ in P]; bas = np.cumsum([0] + sure); T = bas[-1]; print("kesmeler", bas.round(2))
Q = []
for i, (a, b, k, x, y, w, z) in enumerate(P):
    n = round(sure[i] * 24); h = w * 16 / 9; f = f"setpts=(PTS-STARTPTS)*{k}" + (",minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=12" if k > 1 else ",fps=24,tpad=stop_mode=clone:stop=4") + f",scale=2160:3840:flags=lanczos,zoompan=z='{2160 / (w * 3):.4f}*(1+{z}*on/{n})':x='{(x + w / 2) * 3}-iw/zoom/2':y='{(y + h * .42) * 3}-ih/zoom*.42':d=1:s=1080x1920:fps=24,unsharp=5:5:0.7:5:5:0,setsar=1,format=yuv420p"
    Q.append(subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", S, "-vf", f, "-an", "-frames:v", str(n), "-c:v", "libx264", "-crf", "14", f"build/d{i}.mp4"]))
assert not any([q.wait() for q in Q]); open("build/d.txt", "w").write("".join(f"file d{i}.mp4\n" for i in range(len(P))))
o = pcm(S, "highpass=f=70"); N = int(T * SR); am = np.concatenate([o[int(.12 * SR):int(1.6 * SR)], o[int(5.05 * SR):int(6.0 * SR)], o[int(7.05 * SR):int(7.95 * SR)]]); m = np.zeros(N + SR * 3); c = int(.18 * SR); L_ = [(.12, 1.6), (4.95, 6.0), (7.0, 7.98)]; i = -c; j = 0
while i < N:
    p = o[int(L_[j % 3][0] * SR):int(L_[j % 3][1] * SR)].copy(); p[:c] *= np.sin(np.linspace(0, np.pi / 2, c)); p[-c:] *= np.cos(np.linspace(0, np.pi / 2, c)); a = max(0, i); m[a:i + len(p)] += p[a - i:]; i += len(p) - c; j += 1
m = m[:N]; a, b = int(bas[3] * SR), int(bas[4] * SR); q = int(.06 * SR); g = np.ones(N); g[a:b] = 0; g[a - q:a] = np.linspace(1, 0, q); g[b:b + q] = np.linspace(0, 1, q); m *= g; s = o[int(2.5 * SR):int(2.5 * SR) + b - a + q].copy(); s[-q:] *= np.linspace(1, 0, q); s[:300] *= np.linspace(0, 1, 300); m[a:a + len(s)] += s
async def al(ad, y, r, p): await edge_tts.Communicate(y, "tr-TR-AhmetNeural", rate=r, pitch=p).save(f"build/{ad}.mp3")
async def h(): await asyncio.gather(al("abi", "Abi...", "-22%", "+4Hz"), al("terk", "Beni terk etti.", "-20%", "-4Hz"))
asyncio.run(h()); ref = np.sqrt(np.mean(o[int(4.5 * SR):int(4.75 * SR)] ** 2))
for ad, t in (("abi", .35), ("terk", bas[1] + .12)):
    x = pcm(f"build/{ad}.mp3", "highpass=f=130,lowpass=f=6500,equalizer=f=350:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3"); l = np.where(np.abs(x) > .012)[0]; x = x[max(0, l[0] - 400):l[-1] + 2000]; x *= ref * .8 / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); i = int(t * SR); m[i:i + len(x)] += x; print(ad, round(t, 2), round(t + len(x) / SR, 2))
m.astype(np.float32).tofile("build/d.f32"); sh("-f", "concat", "-i", "build/d.txt", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "build/d.f32", "-af", "afftdn=nr=8:nf=-38,loudnorm=I=-15:TP=-1.5:LRA=14,aresample=48000,pan=stereo|c0=c0|c1=c0", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", "marti-sami-dert.mp4"); print("bitti", T)
