# Montaże hero — Łazy, Jastarnia, Dąbki

Trzy osobne pętle po 18 s, 30 fps, bez dźwięku. Źródła: istniejące paczki WeTransfer z 17 listopada. Przejrzano 216 pionowych klipów; wybrano fragmenty pokazujące sporty wodne, zajęcia i atmosferę campów. Dokładne pliki i timecode’y są w `camp-hero-edits.json`.

- Desktop: 1920×1080, trzy pionowe ujęcia obok siebie. Każdy panel ma 640 px szerokości — oryginalne nagrania 1080×1920 są zmniejszane, a nie rozciągane na pełny ekran.
- Telefon: 720×1280, sześć pojedynczych ujęć, osobny montaż.
- Przejścia 0,4 s; końcowe przenikanie wraca do pierwszego ujęcia. HDR HLG i Display P3 przekonwertowano do SDR Rec.709.
- WebM VP9: docelowo 2,8 Mb/s desktop i 1,2 Mb/s mobile. MP4 H.264 jako fallback, faststart. Postery WebP pokazują początek montażu.
- Player pobiera jeden wariant. Przy reduced motion, oszczędzaniu danych lub bez JavaScript pozostaje zdjęcie. Film zatrzymuje się poza ekranem; dostępny przycisk pauzy.

Eksporty: `dist/assets/camp-heroes/`. Integracja: `campHero` w `menu-pages.json`, generator `tools/menu_pages.py`. Nie zmieniano hero strony głównej ani aplikacji.

Odtworzenie (FFmpeg z libvpx-vp9, libx264, libwebp, zscale i tonemap):

```sh
python3 tools/render-camp-heroes.py --ffmpeg /path/to/ffmpeg --work-dir /tmp/longwave-camp-heroes
python3 tools/menu_pages.py
python3 tools/prepare-site.py
```

Oryginalne ZIP-y muszą pozostać lokalnie w `sources/`. Po zmianie montażu użyj nowego katalogu roboczego. Skrypt zapisuje pliki atomowo i nie publikuje surowych nagrań. Opcja `--location lazy|jastarnia|dabki` ogranicza eksport do jednej miejscówki.
