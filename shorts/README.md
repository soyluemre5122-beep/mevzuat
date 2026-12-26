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
