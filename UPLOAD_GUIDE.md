# 📤 راهنمای آپلود G-FILID Pro در گیت‌هاب

این فایل دقیقاً قدم‌به‌قدم به شما می‌گوید چه کار کنید.

---

## ✅ لیست نهایی فایل‌هایی که باید آپلود شوند

این پوشه را آپلود کنید: **`D:\App\G-FILID_BACKUP\g-filid-pro\`**

### ساختار درست:
```
g-filid-pro/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 ✅ آپلود
│   │   ├── config.py               ✅ آپلود
│   │   ├── database.py             ✅ آپلود
│   │   ├── models.py               ✅ آپلود
│   │   ├── schemas.py              ✅ آپلود
│   │   ├── api/
│   │   │   ├── __init__.py         ✅ آپلود
│   │   │   ├── wallets.py          ✅ آپلود
│   │   │   ├── sanctions.py        ✅ آپلود
│   │   │   ├── fiat.py             ✅ آپلود
│   │   │   └── reports.py          ✅ آپلود
│   │   ├── core/
│   │   │   ├── __init__.py         ✅ آپلود
│   │   │   ├── sanctions.py        ✅ آپلود (قلب پروژه)
│   │   │   ├── risk_scoring.py     ✅ آپلود
│   │   │   └── anomaly.py          ✅ آپلود
│   │   ├── blockchain/
│   │   │   ├── __init__.py         ✅ آپلود
│   │   │   ├── base.py             ✅ آپلود
│   │   │   ├── btc.py              ✅ آپلود
│   │   │   ├── evm.py              ✅ آپلود
│   │   │   ├── sol.py              ✅ آپلود
│   │   │   └── tron.py             ✅ آپلود
│   │   ├── services/
│   │   │   ├── __init__.py         ✅ آپلود
│   │   │   └── wallet_scan.py      ✅ آپلود
│   │   └── reports/
│   │       ├── __init__.py         ✅ آپلود
│   │       └── pdf.py              ✅ آپلود
│   ├── tests/
│   │   ├── conftest.py             ✅ آپلود
│   │   ├── test_sanctions.py       ✅ آپلود
│   │   ├── test_risk_scoring.py    ✅ آپلود
│   │   ├── test_wallet_scan.py     ✅ آپلود
│   │   └── test_app.py             ✅ آپلود
│   ├── requirements.txt            ✅ آپلود
│   ├── pytest.ini                  ✅ آپلود
│   ├── Procfile                    ✅ آپلود
│   ├── start.py                    ✅ آپلود
│   └── .env.example                ✅ آپلود (فقط مثال، بدون کلید واقعی)
├── .gitignore                      ✅ آپلود (مهم!)
├── render.yaml                     ✅ آپلود
├── README.md                       ✅ آپلود
└── DEMO_SCRIPT.md                  ✅ آپلود
```

---

## 🚫 هرگز آپلود نکنید (مهم!)

| فایل | چرا |
|------|-----|
| `.env` | حاوی کلید واقعی شماست! در `.gitignore` قرار دارد |
| `data/gfilid.db` | دیتابیس با داده‌ی اسکن‌ها |
| `data/sdn.csv` | فایل کش OFAC (هر بار دانلود می‌شود) |
| `__pycache__/` | فایل‌های موقت پایتون |
| `.pytest_cache/` | کش تست |

---

## 🚀 روش ۱: آپلود با مرورگر (اگر Git نصب نیست)

**ساده‌ترین روش — بدون نیاز به نصب چیزی:**

### قدم ۱: گیت‌هاب را آماده کنید
1. به **github.com** بروید و وارد شوید (اگر حساب ندارید، بسازید)
2. بالا-راست روی **`+`** کلیک کنید → **New repository**
3. تنظیمات:
   - Repository name: `g-filid-pro`
   - Description: `Forensic financial intelligence engine — FastAPI + real OFAC sanctions`
   - انتخاب: **Public** (تا بتوانید به همه نشان دهید)
   - تیک "Add a README" → ❌ نزنید
   - تیک ".gitignore" → ❌ نزنید
   - تیک "license" → ❌ نزنید
4. روی **Create repository** کلیک کنید

### قدم ۲: فایل‌ها را آپلود کنید
1. در صفحه‌ی repo جدید، روی **uploading an existing file** کلیک کنید
2. پوشه‌ی `g-filid-pro` را در کامپیوتر باز کنید
3. **همه‌ی فایل‌ها و پوشه‌ها را drag کنید** (به‌جز آن‌هایی که گفتیم نکنید)
   - ⚠️ مهم: پوشه‌ها را نمی‌توان مستقیم drag کرد. باید این کار را بکنید:
     - پوشه‌ی `backend` را باز کنید
     - داخلش پوشه‌های `app` و `tests` را یکی‌یکی drag کنید
4. پایین صفحه پیام commit بنویسید:
   `G-FILID Pro: FastAPI backend with real OFAC sanctions + risk scoring`
5. روی **Commit changes** کلیک کنید

> 💡 نکته: اگر drag پوشه‌ها سخت است، روش ۲ (git) راحت‌تر است.

---

## 🚀 روش ۲: نصب Git و آپلود از خط فرمان (حرفه‌ای‌تر)

### قدم ۱: Git را نصب کنید
1. به **https://git-scm.com/download/win** بروید
2. نسخه‌ی **64-bit Git for Windows Setup** را دانلود کنید
3. نصب کنید (همه‌ی پیش‌فرض‌ها را همان‌طور بگذارید → Next → Next)
4. **کامپیوتر را ری‌استارت نکنید**، فقط یک Command Prompt **جدید** باز کنید
5. تست کنید: `git --version`
   (باید چیزی مثل `git version 2.44.0` بگوید)

### قدم ۲: در گیت‌هاب repo بسازید
همان قدم ۱ روش ۱ را انجام دهید (نام: `g-filid-pro`، Public)

### قدم ۳: فایل‌ها را push کنید
یک **Command Prompt** باز کنید و دقیقاً این‌ها را پشت سر هم بزنید:

```bash
cd /d D:\App\G-FILID_BACKUP\g-filid-pro

git init
git add .
git status
```

⚠️ **حتماً `git status` را چک کنید!** مطمئن شوید این فایل‌ها **نیستند** در لیست:
- `.env` (نباشد)
- `data/gfilid.db` (نباشد)
- `data/sdn.csv` (نباشد)

اگر بودند، بزنید:
```bash
git rm --cached .env
```

سپس ادامه دهید:
```bash
git commit -m "G-FILID Pro: FastAPI backend with real OFAC sanctions + risk scoring"

git branch -M main

git remote add origin https://github.com/نام‌کاربری-شما/g-filid-pro.git

git push -u origin main
```

> اگر اولین بار است، از شما نام کاربری و رمز گیت‌هاب را می‌خواهد.
> برای رمز، باید **Personal Access Token** بسازید (نه رمز ورود):
> github.com → Settings → Developer settings → Personal access tokens → Generate new token
> تیک `repo` را بزنید → توکن را کپی کنید → به‌جای رمز وارد کنید.

### قدم ۴: تأیید
به صفحه‌ی گیت‌هاب برگردید — فایل‌ها باید آنجا باشند! 🎉

---

## 🌐 بعد از آپلود: deploy آنلاین روی Render (رایگان)

1. به **https://render.com** بروید → Sign up (با گیت‌هاب)
2. **New +** → **Blueprint**
3. repo‌ی `g-filid-pro` را انتخاب کنید
4. Render فایل `render.yaml` را پیدا می‌کند و همه‌چیز را خودکار تنظیم می‌کند
5. در تنظیمات، متغیر `ALCHEMY_KEY` را با کلید واقعی خود پر کنید
6. **Apply** را بزنید
7. ۳-۵ دقیقه صبر کنید
8. یک لینک آنلاین می‌گیرید مثل: `https://g-filid-pro.onrender.com`
9. به `/docs` بروید: `https://g-filid-pro.onrender.com/docs` 🎉

---

## 🎬 بعد از deploy: ویدیوی دمو

فایل `DEMO_SCRIPT.md` را باز کنید — تمام متن فارسی و قدم‌ها آنجاست.

**ابزار ضبط:** OBS Studio (رایگان) یا Win+G در ویندوز ۱۱.

---

## ❓ مشکل دارید؟

خطای رایج و راه‌حل:

| خطا | راه‌حل |
|------|--------|
| `git: command not found` | Git نصب نیست (روش ۲ قدم ۱) یا Command Prompt جدید باز کنید |
| `Permission denied` | کلید SSH/TokEN درست نیست — Personal Access Token بسازید |
| `failed to push some refs` | اول `git pull origin main` بزنید، بعد دوباره push |
| آپلود پوشه نشد | روش مرورگر با پوشه‌ها مشکل دارد — از Git خط فرمان استفاده کنید |

موفق باشید! 🛡️
