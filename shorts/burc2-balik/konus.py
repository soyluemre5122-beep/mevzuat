"""Anadili Türkçe ses; her bölüm, görüntünün mevcut zamanına yerleşir -> build/konus.f32"""
import asyncio, json, os, subprocess
import certifi; certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts, numpy as np
SR = 48000; M = json.load(open("metin.json")); L = [q["s"] for q in M["satir"]]; Z = json.load(open("build/zaman2.json")); T = Z["T"]; V = M["ses"]; af = "highpass=f=75,equalizer=f=210:t=q:w=1:g=2.5,equalizer=f=2900:t=q:w=1.4:g=-1.5,equalizer=f=7200:t=q:w=1.5:g=-2,acompressor=threshold=0.1:ratio=2.2:attack=10:release=160"
async def al(i, r):
    await edge_tts.Communicate(L[i], V, rate=f"{r:+d}%", pitch="-6Hz").save(f"build/k{i}.mp3"); x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"build/k{i}.mp3", "-af", af, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); l = np.where(np.abs(x) > .01)[0]; return x[max(0, l[0] - 500):l[-1] + 2500]
async def main():
    o = np.zeros(int(T * SR))
    async def bir(i):
        a = Z["z"][i][0]; yer = (Z["z"][i + 1][0] - .22 if i + 1 < len(L) else T - 1.2) - a; r = 0; x = await al(i, r)
        while len(x) / SR > yer and r < 24: r += 6; x = await al(i, r)
        print(i, f"hız {r:+d}%", "süre", round(len(x) / SR, 2), "/", round(yer, 2)); return a, x
    for a, x in await asyncio.gather(*[bir(i) for i in range(len(L))]): s = int(a * SR); x = x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * .12; x = x[:len(o) - s]; o[s:s + len(x)] += x
    o.astype(np.float32).tofile("build/konus.f32")
asyncio.run(main())
