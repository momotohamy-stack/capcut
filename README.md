# capcut

مونتاج ريل معرض **TREASURES – a gift of art** (Odyssey Art Gallery).

## الفيديوهات الجاهزة
- `output/treasures_reel.mp4`: بالموسيقى (1080×1920، حوالي 48 ثانية)
- `output/treasures_reel_no_music.mp4`: من غير صوت

## الملفات
- `gfx.py`: العنوان والكارت الختامي
- `music.py`: موسيقى البيانو
- `build.py`: ترتيب اللقطات والتثبيت والألوان والتجميع

## إعادة المونتاج
محتاج ffmpeg (مع vidstab) و Python مع numpy و Pillow.
حط الفيديوهات الأصلية في `clips/` (أسماؤها بتنتهي بـ `6141.mp4` لحد `6149.mp4`؛ مش محفوظة في الريبو)، وبعدين:

```sh
sh get_fonts.sh
python3 gfx.py
python3 music.py
python3 build.py
ffmpeg -y -i output/treasures_reel.mp4 -c:v copy -an -movflags +faststart output/treasures_reel_no_music.mp4
```
