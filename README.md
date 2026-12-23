<div align="center">

# ⚖️ Mizan — Backend API

![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-A30000?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

![CI](https://github.com/hanane783/mizan-project/actions/workflows/ci.yml/badge.svg?branch=dev)
![Tests](https://img.shields.io/badge/tests-56%20passing-brightgreen)
![Languages](https://img.shields.io/badge/lang-EN%20%7C%20AR-blue)

🇬🇧 [English](#-english) · 🇩🇿 [العربية](#-العربية)

</div>

---

# 🇬🇧 English

Personal finance & budgeting API (Arabic / French app, default currency DZD).

## 🚀 Quick start

1. Clone the repo and create a .env file at the root:

SECRET_KEY=change-me
DEBUG=True
POSTGRES_DB=mizan
POSTGRES_USER=mizan
POSTGRES_PASSWORD=mizan1234
DATABASE_URL=postgres://mizan:mizan1234@db:5432/mizan
CELERY_BROKER_URL=redis://redis:6379/0
2. Run:

docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
3. 📖 Swagger docs: http://localhost:8000/api/docs/

## ✅ Tests

docker compose run --rm web python manage.py test
```diff
+ Ran 56 tests ... OK
- FAILED (failures=...)   # if you see this, something broke

## 🔌 Main endpoints

| 🧩 Resource | 🔗 Path |
|---|---|
| 🔐 Auth | `/api/auth/` (register, login, token/refresh, profile, password-reset) |
| 👛 Wallets | `/api/wallets/` |
| 🏷️ Categories | `/api/categories/` |
| 💸 Transactions | `/api/transactions/` (filters, search, pagination) |
| 🎯 Budgets | `/api/budgets/` |
| 🔁 Recurring payments | `/api/recurring/` |
| 📊 Reports | `/api/reports/summary/`, `by-category/`, `evolution/` |
| 🔔 Notifications | `/api/notifications/` |
| 🐷 Savings goals | `/api/goals/` |

## 🧱 Services

| Service | Role |
|---|---|
| 🟢 `web` | Django API |
| 🔵 `db` | PostgreSQL |
| 🔴 `redis` | Message broker |
| 🟣 `worker` / `beat` | Celery (recurring payments, reminders) |

## 🏭 Production

bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

> ⚠️ Set `DEBUG=False`, a strong `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and a strong database password. Never commit `.env`.

---

# 🇩🇿 العربية

<div dir="rtl">

واجهة برمجية (API) لإدارة الميزانية والمالية الشخصية (تطبيق بالعربية والفرنسية، العملة الافتراضية **DZD**).

## 🚀 التشغيل السريع

**1.** انسخ المستودع وأنشئ ملف `.env` في الجذر:

</div>

env
SECRET_KEY=change-me
DEBUG=True
POSTGRES_DB=mizan
POSTGRES_USER=mizan
POSTGRES_PASSWORD=mizan1234
DATABASE_URL=postgres://mizan:mizan1234@db:5432/mizan
CELERY_BROKER_URL=redis://redis:6379/0

<div dir="rtl">

**2.  شغّل:

</div>

bash
docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser

<div dir="rtl">

**3.** 📖 توثيق Swagger: http://localhost:8000/api/docs/

## ✅ الاختبارات

</div>

bash
docker compose run --rm web python manage.py test


diff
+ Ran 56 tests ... OK        # كل شيء سليم
- FAILED (failures=...)      # يعني في شيء انكسر
`

<div dir="rtl">

## 🔌 أهم الـEndpoints

| 🧩 المورد | 🔗 المسار |
|---|---|
| 🔐 المصادقة | `/api/auth/` (تسجيل، دخول، تجديد التوكن، الملف الشخصي، إعادة تعيين كلمة السر) |
| 👛 المحافظ | `/api/wallets/` |
[23/12/2026 9:48 AM] 🎀hanona💗: | 🏷️ الفئات | /api/categories/ |
| 💸 المعاملات | /api/transactions/ (فلترة، بحث، pagination) |
| 🎯 الميزانيات | /api/budgets/ |
| 🔁 الدفعات المتكررة | /api/recurring/ |
| 📊 التقارير | /api/reports/summary/ وby-category/ وevolution/ |
| 🔔 الإشعارات | /api/notifications/ |
| 🐷 أهداف الادخار | /api/goals/ |

## 🧱 الخدمات

| الخدمة | الدور |
|---|---|
| 🟢 web | واجهة Django |
| 🔵 db | قاعدة PostgreSQL |
| 🔴 redis | وسيط الرسائل |
| 🟣 worker / beat | Celery (الدفعات المتكررة والتذكيرات) |

## 🏭 الإنتاج

</div>

docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
<div dir="rtl">

> ⚠️لازم تحدّد DEBUG=False وSECRET_KEY قوي وALLOWED_HOSTS وCSRF_TRUSTED_ORIGINS وكلمة سر قوية للقاعدة. لا ترفع ملف .env أبداً على Git.

</div>