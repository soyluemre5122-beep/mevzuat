# Nasıl Yapılır Nasıl Çalışır — Shorts üretimi

Her bölüm bir klasör: `senaryo.json` (metin, ses) + `sahne.js` (three.js animasyonu).

```bash
npm install && pip install edge-tts numpy          # ayrıca ffmpeg ve Playwright/Chromium gerekir
python3 seslendir.py 01-icten-yanmali-motor        # Türkçe seslendirme + kelime zamanları
node ciz.cjs 01-icten-yanmali-motor kare 0,5 /tmp  # deneme kareleri
node ciz.cjs 01-icten-yanmali-motor video 30 4     # 1080x1920 görüntü
python3 sesmix.py 01-icten-yanmali-motor cikti.mp4 # müzik + efekt + birleştirme
```

Sahne, altyazı ve efekt zamanları seslendirmeden otomatik türetilir; metin değişince üç adımı yeniden çalıştırın.
Özel CA kullanan bir proxy arkasında `SSL_CERT_FILE` değişkenini tanımlayın.

## Sinematik bölümler (18'den itibaren)

`sinema.js`: gerçek anatomi modeli, alan ışığı, alan derinliği ve film son işlemi. `insan.js`: giyinik, kolları pozlanabilen figür.

- `model/insan.glb`: open-anatomy-3d (npm), CC BY 4.0. Video açıklamasına kaynak yazılmalı (`model/ATTRIBUTION.md`).
- `model/araba.glb` (depoda yok, 12 MB): Khronos glTF-Sample-Assets `CarConcept`, CC BY 4.0.
- Karınca, fil, uçak: `python3 19-karinca/heykel.py karinca fil ucak` (numpy, scipy, scikit-image, fast-simplification).

## 20: 100 goril ve 5000 kedi (simülasyon)

- `sim.js`: her hayvanın ayrı hareket ettiği simülasyon. `node 20-goril-kedi/dene.mjs 0 100` 100 denemeyi çalıştırır; sonuçlar `denemeler.jsonl` (100/100 kedi). Dayanıklılık, darbe gücü, pes etme, tırmanma ve yük değerleri ölçüm değil, `ARALIK` içindeki varsayımlardır; aralıklar değişirse sonuç da değişebilir.
- `hayvan.py`: kedi ve goril modelleri ile pozları -> `model/{kedi,goril}{0,1,2}.bin` (depoda yok, çizimden önce çalıştırın).
- `surum.js`: poz dokusuyla tek çizimde binlerce hayvan. Videoda 10. deneme oynar.
