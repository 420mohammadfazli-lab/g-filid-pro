# ✅ لیست آپلود — فقط همین‌ها را بفرست

## 📦 کل پوشه‌ی `g-filid-pro` را آپلود کن (با همه‌ی زیرپوشه‌ها)

گیت‌هاب خودش ساختار پوشه‌ها را حفظ می‌کند. مهم نیست چطور — مهم این است که این فایل‌ها باشند.

---

## ✅ آپلود کن (۲۲ فایل):

```
g-filid-pro/
│
├── .gitignore                          ← مهم! اول این را بفرست
├── README.md
├── render.yaml                         ← برای deploy آنلاین
│
└── backend/
    ├── .env.example                    ← مثال کلید (امن، بدون کلید واقعی)
    ├── Procfile                        ← برای deploy
    ├── pytest.ini
    ├── requirements.txt                ← لیست کتابخانه‌ها
    ├── start.py                        ← برای deploy
    │
    ├── app/
    │   ├── __init__.py
    │   ├── config.py
    │   ├── database.py
    │   ├── main.py                     ← فایل اصلی برنامه
    │   ├── models.py
    │   ├── schemas.py
    │   │
    │   ├── api/
    │   │   ├── __init__.py
    │   │   ├── fiat.py
    │   │   ├── reports.py
    │   │   ├── sanctions.py
    │   │   └── wallets.py
    │   │
    │   ├── blockchain/
    │   │   ├── __init__.py
    │   │   ├── base.py
    │   │   ├── btc.py
    │   │   ├── evm.py
    │   │   ├── sol.py
    │   │   └── tron.py
    │   │
    │   ├── core/
    │   │   ├── __init__.py
    │   │   ├── anomaly.py
    │   │   ├── risk_scoring.py
    │   │   └── sanctions.py            ← قلب پروژه (فید OFAC)
    │   │
    │   ├── reports/
    │   │   ├── __init__.py
    │   │   └── pdf.py
    │   │
    │   └── services/
    │       ├── __init__.py
    │       └── wallet_scan.py
    │
    └── tests/
        ├── conftest.py
        ├── test_app.py
        ├── test_risk_scoring.py
        ├── test_sanctions.py
        └── test_wallet_scan.py
```

**جمعاً: ۳۵ فایل**

---

## 🚫 هرگز آپلود نکن:

- ❌ `.env` (اگر ساختی — کلید واقعی توش است)
- ❌ پوشه‌ی `backend/data/` (دیتابیس و کش)
- ❌ پوشه‌ی `backend/__pycache__/`
- ❌ پوشه‌ی `backend/.pytest_cache/`

> 💡 فایل `.gitignore` که برات ساختم، این‌ها را خودکار مخفی می‌کند.
> اگر با Git خط فرمان آپلود کنی، خیالت راحت باشد.

---

## ⚡ سریع‌ترین روش (بدون نصب Git):

1. github.com → **New repository** → نام: `g-filid-pro` → **Public** → Create
2. روی **"uploading an existing file"** کلیک کن
3. پوشه‌ی `g-filid-pro` را باز کن
4. **فایل‌های ریشه** (اولی‌ها) را drag کن: `.gitignore`, `README.md`, `render.yaml`
5. ⚠️ برای پوشه‌ها: گیت‌هاب از مرورگر پوشه قبول نمی‌کند!
   - پس **روش Git** راحت‌تر است (دقیق‌تر و سریع‌تر)

## ⚡ روش Git (پیشنهادی):

نصب کن از: **https://git-scm.com/download/win**

بعد در Command Prompt:
```bash
cd /d D:\App\G-FILID_BACKUP\g-filid-pro
git init
git add .
git status
```

چک کن که `.env` و `data/` در لیست **نباشند** (نباید باشند).
سپس:
```bash
git commit -m "G-FILID Pro backend"
git branch -M main
git remote add origin https://github.com/نام‌شما/g-filid-pro.git
git push -u origin main
```

تمام! 🎉
