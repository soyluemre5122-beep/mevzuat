"""Fon müziği: örneklenmiş piyano + yaylı (MuseScore General, MIT) -> build/muzik.f32 (stereo)"""
import json, random, subprocess, mido, numpy as np
T = json.load(open("build/zaman2.json"))["T"]; R = random.Random(6); BPM = 64 * 30 / T; tk = 480; m = mido.MidiFile(ticks_per_beat=tk); O = []
def nota(ch, n, b, d, v, h=.0): t = b * tk + R.gauss(0, 7) + h * tk; O.append((max(0, int(t)), 1, ch, n, max(1, min(110, int(v + R.gauss(0, 2.5)))))); O.append((max(1, int(t + d * tk)), 0, ch, n, 0))
#        bas  sol el/arpej             yaylı
AK = [(35, [54, 59, 62, 66], [47, 54, 62]), (31, [50, 59, 62, 66], [43, 55, 62]), (30, [50, 57, 62, 66], [45, 54, 62]), (33, [52, 57, 61, 64], [45, 52, 61]), (35, [54, 59, 62, 69], [47, 54, 62]), (31, [55, 59, 62, 67], [43, 55, 59, 66]), (33, [52, 57, 62, 64], [45, 57, 62]), (38, [57, 62, 66, 69], [50, 57, 64, 66])]
EZ = {0: [(2.5, 78, 1.4)], 1: [(0, 74, 1.5), (2, 73, 1), (3, 71, 1)], 2: [(0, 69, 2.6), (3, 71, .9)], 3: [(0, 73, 2), (2.5, 76, 1.4)], 4: [(0, 78, 1.8), (2, 76, .9), (3, 74, .9)], 5: [(0, 74, 1.9), (2, 71, .9), (3, 74, .9)], 6: [(0, 76, 1.8), (2, 74, .9), (3, 73, .9)], 7: [(0, 74, 4), (1, 78, 3), (2, 81, 2.5)]}
GUC = [.72, .76, .84, .9, .92, 1.0, 1.06, .86]
for i, (b, a, y) in enumerate(AK):
    g = GUC[i]; s = i * 4; nota(0, b, s, 3.9, 44 * g); nota(0, b + 12, s + .02, 3.9, 34 * g)
    for k, q in enumerate([0, 1, 2, 3, 2, 1, 2, 1] if i < 7 else [0, 1, 2, 3]): nota(0, a[q], s + k * .5, 1.6 if i < 7 else 4, (37 + (4 if k % 4 == 0 else 0)) * g)
    for t, n, d in EZ[i]: nota(0, n, s + t, d, 56 * g, .015)
    if i >= 2:
        for n in y: nota(1, n, s - .12, 4.25, 40 * g)
    if i >= 4: nota(2, y[0] if i % 2 else y[0] + 12, s, 4.05, 42 * g)
tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
for ch, p, v, pan, rv in ((0, 0, 118, 60, 66), (1, 49, 38, 70, 100), (2, 42, 36, 48, 95)): tr.append(mido.Message("program_change", channel=ch, program=p)); [tr.append(mido.Message("control_change", channel=ch, control=c, value=x)) for c, x in ((7, v), (10, pan), (91, rv))]
for i in range(8): O += [(int(i * 4 * tk + 30), 2, 0, 64, 127), (int((i * 4 + 3.93) * tk), 2, 0, 64, 0 if i < 7 else 127)]
for i in range(8, 128):   # yaylılar usulca büyür
    b = i / 4; k = max(0, min(1, (b - 8) / 12)); O += [(int((b - .15) * tk), 2, ch, 11, int((34 + 74 * k ** .8) * (1 if ch == 1 else .92))) for ch in (1, 2)]
z = 0
for t, k, ch, n, v in sorted(O): tr.append(mido.Message("control_change", channel=ch, control=n, value=v, time=t - z) if k == 2 else mido.Message("note_on" if k else "note_off", channel=ch, note=n, velocity=v, time=t - z)); z = t
m.save("build/m.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".7", "-r", "48000", "-o", "synth.reverb.room-size=0.8", "-o", "synth.reverb.width=0.9", "-o", "synth.reverb.level=0.75", "-F", "build/m.wav", "/usr/share/sounds/sf3/MuseScore_General_Full.sf3", "build/m.mid"], check=True, stdout=subprocess.DEVNULL)
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "build/m.wav", "-af", "highpass=f=35,equalizer=f=2600:t=q:w=1:g=-3,lowpass=f=9500", "-ar", "48000", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); n = int(T * 48000); y = np.zeros((n, 2), np.float32); y[:min(n, len(x))] = x[:n]; t = np.arange(n) / 48000; y *= np.minimum(1, (T - t) / 1.6)[:, None]; y *= .1 / np.sqrt((y ** 2).mean()); y.tofile("build/muzik.f32"); print("müzik", len(x) / 48000, "sn, tepe", np.abs(y).max())

print("4 vuruşluk düzey dB", [round(20 * np.log10(np.sqrt((y[int(i * n / 8):int((i + 1) * n / 8)] ** 2).mean())), 1) for i in range(8)])
