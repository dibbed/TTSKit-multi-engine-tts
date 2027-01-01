# TTSKit

[![CI](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml/badge.svg)](https://github.com/dibbed/TTSKit-multi-engine-tts/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/ttskit-multi-engine)](https://pypi.org/project/ttskit-multi-engine/)

[English](README.md) · [مستندات API](docs/api.md) · [معماری](docs/architecture.md)

ابزار پایتونی تبدیل متن به گفتار با پشتیبانی از Edge TTS، gTTS و Piper، رابط خط فرمان، FastAPI و ربات تلگرام. تمرکز پروژه بر پشتیبانی از متن و صداهای فارسی است.

| موتور | نیاز به اینترنت | توضیح |
| --- | --- | --- |
| Edge TTS | دارد | صداهای آنلاین از جمله فارسی |
| gTTS | دارد | زبان‌ها وابسته به سرویس ارائه‌دهنده |
| Piper | پس از نصب مدل ندارد | موتور اختیاری و مدل‌های محلی |

[نمونه صوت فارسی Piper](docs/samples/persian-piper.mp3) · [بنچمارک واقعی](docs/benchmark-persian.md)

[GitHub Releases](https://github.com/dibbed/TTSKit-multi-engine-tts/releases/latest) · [PyPI](https://pypi.org/project/ttskit-multi-engine/)

## نصب

بسته رسمی از [PyPI](https://pypi.org/project/ttskit-multi-engine/) قابل نصب است. نام import و فرمان همچنان `ttskit` است. نام ساده `ttskit` در PyPI به پروژه دیگری تعلق دارد. برای مهاجرت از Wheel قدیمی از محیط مجازی تازه استفاده کنید.

پایتون ۳.۱۱ یا جدیدتر و FFmpeg برای تبدیل فرمت صدا لازم است.

```sh
python -m pip install ttskit-multi-engine
ttskit --help
```

برای حالت آفلاین، با دستور `python -m pip install "ttskit-multi-engine[piper]"` موتور Piper را نصب کنید و [راهنمای مدل‌ها](docs/piper_setup.md) را بخوانید. مدل‌های صوتی دیگر داخل مخزن یا بسته پایتون قرار ندارند.

نصب پایه برای SDK و CLI است. افزونه‌های `api`، `aiogram`، `pyrogram`، `telethon`، `telebot`، `audio` و `redis` با نام بسته اصلی قابل نصب هستند. نصب کامل: `python -m pip install "ttskit-multi-engine[all]"`.

## تولید صوت آفلاین

```sh
python -m pip install "ttskit-multi-engine[piper]"
python -m ttskit.model_store download fa_IR-amir-medium
python -m ttskit.model_store verify fa_IR-amir-medium
ttskit synth "سلام دنیا" --lang fa --engine piper --out speech.wav
```

دانلود مدل‌ها با نسخه ثابت، اندازه و SHA-256 کنترل می‌شود. در درخواست صریح Piper، SDK در صورت شکست به سرویس آنلاین منتقل نمی‌شود. برای جزئیات [راهنمای Piper](docs/piper_setup.md) را ببینید.

## ویژگی‌های مهندسی

- بسته سبک با افزونه‌های اختیاری و مدل‌های خارج از مخزن.
- احراز هویت API در صورت فعال بودن، کش تفکیک‌شده براساس صدا و فرمت و نوشتن اتمیک فایل‌های کش.
- آزمون CI در Python 3.11 و 3.12، Docker و اعتبارسنجی بسته‌های انتشار.
- [بنچمارک فارسی قابل تکرار](docs/benchmark-persian.md) و [گزارش اعتبارسنجی](docs/verification.md)؛ نتایج وابسته به سخت‌افزار و نسخه‌اند.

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
python -m pip install "ttskit-multi-engine[api]"
ttskit api --host 127.0.0.1 --port 8080
```

مستندات زنده API در http://127.0.0.1:8080/docs در دسترس است. مسیر تبدیل متن به صدا `POST /api/v1/synth` است.

برای ربات تلگرام، از `.env.example` یک فایل `.env` بسازید، مقدار `BOT_TOKEN` را تنظیم کنید و اجرا کنید:

```sh
python -m pip install "ttskit-multi-engine[aiogram]"
ttskit start --adapter aiogram
```

آداپترهای aiogram، Pyrogram، Telethon و pyTelegramBotAPI پشتیبانی می‌شوند. بعضی از آن‌ها به مشخصات تکمیلی تلگرام نیاز دارند.

برای اجرای محلی API و Redis با Docker از `docker compose up -d --build` استفاده کنید. آدرس API برابر http://127.0.0.1:8081 است. اجرای ربات اختیاری است: `docker compose --profile bot up -d`.

## تست و محدودیت‌ها

```sh
git clone https://github.com/dibbed/TTSKit-multi-engine-tts.git
cd TTSKit-multi-engine-tts
python -m pip install -e ".[all,dev]"
python -m pytest -o addopts= -q checks/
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


[Start here: use cases, examples and limitations](docs/START_HERE.md)


[Fresh offline Persian recording / نمونه جدید صدای آفلاین فارسی](docs/media/persian-offline-demo.mp3)


## ارزیابی دوزبانه و دموی محلی

[مقایسه اندازه‌گیری‌شده سه موتور](docs/benchmark-engines.md) · [مجموعه داده و محیط آزمایشی محلی](docs/quality-evaluation.md) · [پروتکل پیشنهادی ارزیابی شنیداری کور](docs/listening-study.md). ۷۰ تولید صوت واقعی ثبت شده است. نسخه آزمایش‌شده gTTS از فارسی پشتیبانی نمی‌کند؛ هیچ امتیاز شنیداری مستقل جمع‌آوری نشده است.

تولید صوت جریانی: [مثال SDK و اندازه‌گیری واقعی](docs/quality-evaluation.md#native-streaming-api-no-cache-or-automatic-fallback) · [حقوق استفاده از مدل‌ها و خروجی صوتی](docs/voice-rights.md).

## نگه‌دارنده پروژه

این پروژه توسط **علی خلیلی (Dibbed / ItsDibbed)** نگه‌داری می‌شود.

- [وب‌سایت رسمی و معرفی](https://dibbed.github.io/about/)
- [پروفایل GitHub](https://github.com/dibbed)
- [LinkedIn](https://www.linkedin.com/in/itsdibbed/)
