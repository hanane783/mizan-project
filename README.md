<div align="center">

# ⚖️ Mizan — Backend API

![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![CI](https://github.com/hanane783/mizan-project/actions/workflows/ci.yml/badge.svg?branch=dev)

</div>

---

## 🇬🇧 English

Personal finance & budgeting API (Arabic / French app, default currency DZD).

### 🚀 Quick start

1. Create a .env file at the project root:
```env
SECRET_KEY=change-me
DEBUG=True
POSTGRES_DB=mizan
POSTGRES_USER=mizan
POSTGRES_PASSWORD=mizan1234
DATABASE_URL=postgres://mizan:mizan1234@db:5432/mizan
CELERY_BROKER_URL=redis://redis:6379/0
```
2. Run:
```bash
docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
```
3. Swagger docs: http://localhost:8000/api/docs/

### ✅ Tests
```bash
docker compose run --rm web python manage.py test
```
### 🔌 Main endpoints

| Resource | Path |
|---|---|
| 🔐 Auth | /api/auth/ |
| 👛 Wallets | /api/wallets/ |
| 🏷️ Categories | /api/categories/ |
| 💸 Transactions | /api/transactions/ |
| 🎯 Budgets | /api/budgets/ |
| 🔁 Recurring | /api/recurring/ |
| 📊 Reports | /api/reports/ |
| 🔔 Notifications | /api/notifications/ |
| 🐷 Savings goals | /api/goals/ |

### 🏭 Production
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

> ⚠️ Set DEBUG=False, a strong SECRET_KEY, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS. Never commit .env.

---

## 🇩🇿 العربية

واجهة برمجية لإدارة الميزانية والمالية الشخصية (تطبيق بالعربية والفرنسية، العملة الافتراضية DZD).

### 🚀 التشغيل السريع

1. أنشئي ملف .env في جذر المشروع (نفس محتوى القسم الإنجليزي أعلاه).

2. شغّلي الأوامر:

```bash

docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
```
3. توثيق Swagger: http://localhost:8000/api/docs/

### ✅ الاختبارات
```bash
docker compose run --rm web python manage.py test
```
### 🔌 أهم الـEndpoints

| المورد | المسار |
|---|---|
| 🔐 المصادقة | /api/auth/ |
| 👛 المحافظ | /api/wallets/ |
| 🏷️ الفئات | /api/categories/ |
| 💸 المعاملات | /api/transactions/ |
| 🎯 الميزانيات | /api/budgets/ |
| 🔁 الدفعات المتكررة | /api/recurring/ |
| 📊 التقارير | /api/reports/ |
| 🔔 الإشعارات | /api/notifications/ |
| 🐷 أهداف الادخار | /api/goals/ |

### 🏭 الإنتاج
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```
> ⚠️ لازم `DEBUG=False` `SECRET_KEY` قوي `ALLOWED_HOSTS``وCSRF_TRUSTED_ORIGINS`. لا ترفعي .env أبداً.  