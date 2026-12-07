# TTSKit

[![CI](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml/badge.svg)](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml)

[English](README-en.md) · [مستندات API](docs/api.md) · [معماری](docs/architecture.md)

ابزار پایتونی تبدیل متن به گفتار با پشتیبانی از Edge TTS، gTTS و Piper، رابط خط فرمان، FastAPI و ربات تلگرام. تمرکز پروژه بر پشتیبانی از متن و صداهای فارسی است.

| موتور | نیاز به اینترنت | توضیح |
| --- | --- | --- |
| Edge TTS | دارد | صداهای آنلاین از جمله فارسی |
| gTTS | دارد | زبان‌ها وابسته به سرویس ارائه‌دهنده |
| Piper | پس از نصب مدل ندارد | موتور اختیاری و مدل‌های محلی |

[نمونه صوت فارسی Piper](docs/samples/persian-piper.mp3) · [بنچمارک واقعی](docs/benchmark-persian.md)

## نصب

نام بسته برای انتشار `ttskit-multi-engine` است و نام import و فرمان همچنان `ttskit` باقی می‌ماند. نام `ttskit` در PyPI متعلق به پروژه دیگری است. فعلاً از مخزن GitHub یا [فایل Wheel انتشار رسمی](https://github.com/dibbed/TTSKit-multi-engine-tts/releases/latest) نصب کنید. انتشار در PyPI به تنظیم Trusted Publisher توسط نگه‌دارنده نیاز دارد. برای مهاجرت از Wheel قدیمی از محیط مجازی تازه استفاده کنید.

پایتون ۳.۱۱ یا جدیدتر و FFmpeg برای تبدیل فرمت صدا لازم است.

```sh
git clone https://github.com/dibbed/TTSKit-multi-engine-tts.git
cd TTSKit-multi-engine-tts
python -m venv .venv
# Activate the virtual environment before installing.
python -m pip install -e .
ttskit --help
```

برای حالت آفلاین، با دستور `python -m pip install -e ".[piper]"` موتور Piper را نصب کنید و [راهنمای مدل‌ها](docs/piper_setup.md) را بخوانید. مدل‌های صوتی دیگر داخل مخزن یا بسته پایتون قرار ندارند.

نصب پایه برای SDK و CLI است. برای API از `.[api]`، برای ربات از `.[aiogram]` (یا `.[pyrogram]`، `.[telethon]`، `.[telebot]`)، برای پردازش پیشرفته از `.[audio]` و برای Redis از `.[redis]` استفاده کنید. نصب کامل: `python -m pip install -e ".[all]"`. کاربران نسخه قدیمی برای حفظ همه قابلیت‌ها از نصب کامل استفاده کنند.

## نمونه استفاده

```python
from ttskit import synth

audio = synth("سلام دنیا", lang="fa", engine="edge", output_format="mp3")
audio.save("speech.mp3")
```

```sh
ttskit synth "سلام دنیا" --lang fa --engine edge --out speech.mp3
ttskit engines
ttskit voices --help
```

رابط غیرهمگام با `synth_async` در دسترس است. نمونه‌های بیشتر در پوشه [examples](examples/) قرار دارند.

## API و ربات تلگرام

```sh
ttskit api --host 127.0.0.1 --port 8080
```

مستندات زنده API در http://127.0.0.1:8080/docs در دسترس است. مسیر تبدیل متن به صدا `POST /api/v1/synth` است.

برای ربات تلگرام، از `.env.example` یک فایل `.env` بسازید، مقدار `BOT_TOKEN` را تنظیم کنید و اجرا کنید:

```sh
ttskit start --adapter aiogram
```

آداپترهای aiogram، Pyrogram، Telethon و pyTelegramBotAPI پشتیبانی می‌شوند. بعضی از آن‌ها به مشخصات تکمیلی تلگرام نیاز دارند.

برای اجرای محلی API و Redis با Docker از `docker compose up -d --build` استفاده کنید. آدرس API برابر http://127.0.0.1:8081 است. اجرای ربات اختیاری است: `docker compose --profile bot up -d`.

## تست و محدودیت‌ها

```sh
python -m pip install -e ".[all,dev]"
python -m pytest -o addopts= -q
```

نتایج واقعی CI در [GitHub Actions](https://github.com/dibbed/TTSKit-multi-engine-tts/actions) قابل مشاهده هستند. تست واقعی Piper از گزینه اختیاری اجرای دستی CI در دسترس است. بخش‌هایی از تست‌ها از Mock استفاده می‌کنند و موفقیت آن‌ها به معنی تأیید پایداری سرویس‌های آنلاین یا عملکرد تحت بار واقعی نیست.

موتورهای آنلاین متن را به سرویس خارجی ارسال می‌کنند. برای استفاده خصوصی و آفلاین از Piper همراه با غیرفعال‌کردن fallback آنلاین استفاده کنید. احراز هویت API برای توسعه محلی به‌صورت پیش‌فرض غیرفعال است؛ پیش از انتشار عمومی آن را فعال کنید. مجوز MIT مربوط به کد پروژه است، نه لزوماً مدل‌های صوتی یا سرویس‌های خارجی.

## مستندات

- [راهنمای تکمیلی](docs/usage-reference-fa.md)
- [تنظیمات](.env.example)
- [API](docs/api.md)
- [معماری](docs/architecture.md)
- [بنچمارک و نمونه صوت فارسی](docs/benchmark-persian.md)
- [نصب Piper](docs/piper_setup.md)
- [امکانات پیشرفته](docs/ADVANCED_FEATURES.md)
- [امنیت](docs/SECURITY.md)
- [تست‌ها](tests/README.md)

[مجوز MIT](LICENSE)
