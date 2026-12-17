# Tadbirlar va chiptalar

Tadbir e'lon qilish, chipta band qilish va kirishda chiptani tekshirish tizimi.

**Jonli sayt:** https://drf-tadbirlar-chiptalar.onrender.com

| Sahifa | Manzil |
| --- | --- |
| Bosh sahifa (SSR) | https://drf-tadbirlar-chiptalar.onrender.com/ |
| Brauzerda yig'iladigan sahifa (CSR) | https://drf-tadbirlar-chiptalar.onrender.com/csr/ |
| Swagger hujjati | https://drf-tadbirlar-chiptalar.onrender.com/api/docs/ |
| Redoc hujjati | https://drf-tadbirlar-chiptalar.onrender.com/api/redoc/ |
| API | https://drf-tadbirlar-chiptalar.onrender.com/api/ |

> Sayt bepul hostingda turibdi. 15 daqiqa hech kim kirmasa uxlaydi, keyingi birinchi ochilish 1 daqiqagacha cho'ziladi. Uxlab turgach, saytda kiritilgan yangi ma'lumotlar o'chib, namunaviy holat tiklanadi.

## Texnologiyalar

Python 3.13, Django 5.2, Django REST Framework, SimpleJWT, django-filter, drf-spectacular, SQLite (PostgreSQL ham mumkin).

## Kompyuterda ishga tushirish (Windows)

Python 3.12 yoki undan yangisi o'rnatilgan bo'lishi kerak. Loyiha papkasida terminal oching:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

So'ng brauzerda http://127.0.0.1:8000/ manzilini oching.

Testlarni ishga tushirish:

```
python manage.py test
```

## Namunaviy foydalanuvchilar

`seed` buyrug'i quyidagilarni yaratadi. Hammasining paroli: `Demo#2026`

| Foydalanuvchi | Rol |
| --- | --- |
| `tashkilotchi` | Tashkilotchi |
| `mehmon` | Mehmon |

## Ma'lumotlar bazasi

- Category: tadbir turi (name)
- Event: tadbir (organizer, category, title, city, starts_at, seats, price, poster)
- Ticket: chipta (event, user, code, created_at, used_at)

## Loyiha qoidalari

- Bo'sh joy qolmasa, chipta berilmaydi.
- Bir odam bitta tadbirga ko'pi bilan 5 ta chipta oladi.
- O'tib ketgan tadbirga chipta olib bo'lmaydi.
- Har bir chiptaning takrorlanmas kodi (UUID) bor.
- Chipta kirishda faqat bir marta ishlaydi, uni faqat tadbir egasi tekshiradi.
- Joylar sonini sotilgan chiptalardan kam qilib bo'lmaydi.

## API manzillari

| Metod | Manzil | Vazifasi | Kimga ruxsat |
| --- | --- | --- | --- |
| GET | /api/events/ | Tadbirlar ro'yxati (filtr, qidiruv, tartiblash) | Hamma |
| POST | /api/events/ | Tadbir yaratish (afisha bilan) | Tashkilotchi |
| PATCH, DELETE | /api/events/{id}/ | Tadbirni o'zgartirish, o'chirish | Tadbir egasi |
| POST | /api/events/{id}/book/ | Chipta band qilish | Kirgan foydalanuvchi |
| GET | /api/tickets/ | Mening chiptalarim | Kirgan foydalanuvchi |
| GET | /api/tickets/{id}/download/ | Chiptani fayl qilib yuklab olish | Chipta egasi |
| DELETE | /api/tickets/{id}/ | Chiptani qaytarish | Chipta egasi |
| POST | /api/tickets/check/ | Kirishda chipta kodini tekshirish | Tadbir egasi |

Hisob bilan ishlash:

| Metod | Manzil | Vazifasi |
| --- | --- | --- |
| POST | /api/auth/register/ | Ro'yxatdan o'tish |
| POST | /api/auth/login/ | Kirish, JWT olish (access, refresh) |
| POST | /api/auth/refresh/ | Access tokenni yangilash |
| POST | /api/auth/logout/ | Chiqish, refresh tokenni bekor qilish |
| POST | /api/auth/token/ | Oddiy Token olish |
| GET, PATCH | /api/auth/me/ | Mening profilim |
| POST | /api/auth/change-password/ | Parolni almashtirish |

Filtr, qidiruv va tartiblash namunalari: `?category=1, ?city=Toshkent, ?price_max=50000, ?date_from=2027-01-01, ?upcoming=true, ?search=konsert, ?ordering=starts_at`

Sahifalash: `?page=2&page_size=20`

### Swagger'da sinab ko'rish

1. `/api/docs/` sahifasini oching.
2. `POST /api/auth/login/` ga namunaviy foydalanuvchi nomi va parolini yuboring.
3. Javobdagi `access` qiymatidan nusxa oling.
4. Yuqoridagi **Authorize** tugmasini bosib, `jwtAuth` maydoniga qo'ying.
5. Endi himoyalangan manzillarni ham sinash mumkin.

## Qaysi mavzu qayerda ishlatilgan

| Mavzu | Fayl |
| --- | --- |
| SSR va CSR | `config/pages.py`, `templates/ssr.html`, `static/js/csr.js` |
| Ma'lumotlar bazasini loyihalash, sozlamalar | `events/models.py`, `config/settings.py` |
| Model, View, Serializer, Router | `events/models.py`, `views.py`, `serializers.py`, `urls.py` |
| Session, Token, JWT | `users/views.py`, `users/urls.py`, `config/settings.py` |
| Ruxsatlar | `events/permissions.py` |
| Filtrlash, qidiruv, tartiblash | `events/filters.py`, `events/views.py` |
| Pagination va throttling | `config/pagination.py`, `config/settings.py` |
| Statik fayllar, yuklash va yuklab olish | `config/files.py`, `config/storage.py`, `static/` |
| Testlash va hujjatlashtirish | `events/tests.py`, `users/tests.py`, `/api/docs/` |
| API xavfsizligi | `config/settings.py`, `config/validators.py`, `config/storage.py` |
| Deploy | `build.sh`, `render.yaml`, `requirements.txt` |

## GitHub'ga yuklash

GitHub'da bo'sh repozitoriy oching, keyin loyiha papkasida:

```
git init
git add .
git commit -m "Birinchi versiya"
git branch -M main
git remote add origin https://github.com/FOYDALANUVCHI/REPO.git
git push -u origin main
```

`.env` va `db.sqlite3` fayllari yuklanmaydi, ular `.gitignore` ichida yozilgan.

## Loyihani topshirish

O'qituvchiga ikkita havola yuboriladi:

1. GitHub repozitoriyingiz manzili.
2. Jonli sayt manzili: https://drf-tadbirlar-chiptalar.onrender.com

## Mustaqil ish

Loyihani o'zingizniki qilish uchun quyidagilardan kamida bittasini qo'shing:

- Chiptaga QR kod rasmi qo'shish (qrcode kutubxonasi).
- VIP va oddiy chipta turlarini har xil narxda qo'shish.
- Tashkilotchi uchun hisobot: sotilgan chiptalar soni va jami tushum.

> Jonli saytda faqat boshlang'ich versiya turadi. O'zingiz qo'shgan o'zgarishlar u yerda ko'rinmaydi. O'z versiyangizni chiqarish uchun render.com saytida New > Blueprint bo'limidan repozitoriyingizni tanlang, `render.yaml` fayli tayyor.
