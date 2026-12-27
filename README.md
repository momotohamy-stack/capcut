# capcut

مونتاج ريل معرض **TREASURES – a gift of art** (Odyssey Art Gallery).

## الفيديوهات الجاهزة
- `output/treasures_reel.mp4`: بالموسيقى (1080×1920، حوالي 48 ثانية)
- `output/treasures_reel_no_music.mp4`: من غير صوت
- `output/treasures_reel_no_text.mp4`: من غير كتابة، بتثبيت وألوان أحسن
- `output/treasures_reel_no_text_no_music.mp4`: نفس النسخة من غير صوت

## الملفات
- `gfx.py`: العنوان والكارت الختامي
- `music.py`: موسيقى البيانو
- `stabilize.py`: تثبيت الاهتزاز وتظبيط الألوان لكل لقطة
- `build.py`: ترتيب اللقطات والتجميع

## إعادة المونتاج
محتاج ffmpeg و Python مع numpy و Pillow و opencv-python-headless.
حط الفيديوهات الأصلية في `clips/` (أسماؤها بتنتهي بـ `6141.mp4` لحد `6149.mp4`؛ مش محفوظة في الريبو)، وبعدين:

```sh
sh get_fonts.sh
python3 gfx.py
python3 music.py
python3 build.py            # بالعنوان والكارت الختامي
python3 build.py --no-text  # من غير كتابة
ffmpeg -y -i output/treasures_reel.mp4 -c:v copy -an -movflags +faststart output/treasures_reel_no_music.mp4
```

## ريل ليلة الافتتاح
`music_opening.py` للموسيقى و`build_opening.py` للمونتاج (الفيديوهات الأصلية بتنتهي بـ `6167.mp4` لحد `6213.mp4`). الفيديو الناتج مش محفوظ في الريبو لأن فيه زوار المعرض.

```sh
python3 music_opening.py
python3 build_opening.py
```
