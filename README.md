<div align="center">
  <img src="frontend/public/favicon.svg" width="84" height="84" alt="Kockers Ratings" />
  <h1>Kockers Ratings</h1>
  <p>Открытая веб-площадка организации <strong>Kockers Development</strong> для пользовательской оценки любых объектов: от фильмов, музыки и аниме до собственных категорий — по шкале из 7 критериев, с 6 рангами, коллекциями, сезонами и отзывами.</p>

  <p>
    <a href="https://kockers-ratings.vercel.app"><img src="https://img.shields.io/badge/site-kockers--ratings.vercel.app-32E05B?style=flat-square&labelColor=0B1536" alt="Live Site" /></a>
    <a href="https://github.com/kockers-development/kockers-ratings/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/kockers-development/kockers-ratings/ci.yml?branch=main&style=flat-square&label=CI%2FCD" alt="CI/CD" /></a>
    <img src="https://img.shields.io/badge/Python-3.12%2B-3d8bff?style=flat-square" alt="Python 3.12+" />
    <img src="https://img.shields.io/badge/Vue-3.5-5fc98a?style=flat-square" alt="Vue 3.5" />
    <img src="https://img.shields.io/badge/style-Kockers%20Premium%20Street-FF4D8D?style=flat-square" alt="Kockers Premium Street" />
  </p>
</div>

---

Интерфейс построен в стиле **Kockers Premium Street** (`kockers-premium-street` в [kockers-craft](https://github.com/kockers-development/kockers-craft)): 2px тушевая обводка, жёсткие офсетные тени, пилюльные контролы, виниловые стикеры и 7 адаптивных тем рангов (`unrated`, `dirt`, `bronze`, `silver`, `gold`, `platinum`, `diamond`) в светлом и тёмном режимах.

## Что умеет

- **Иерархия каталога** — категории, подкатегории и объекты с обложками, поиском и защитой от дубликатов (`SmartUniqueTitle`).
- **Взвешенная система оценок** — 7 критериев с серверным расчётом итога от `1.00` до `25.00`, штрафами за минимальные значения и 6 рангами от `dirt` до `diamond`.
- **Избранное, коллекции и отзывы** — личные подборки, комментарии, уведомления и профиль с историей оценок.
- **Сезоны, достижения и Wrapped** — годовые итоги, сезонные рейтинги и система достижений.
- **Модерация и заявки** — жалобы, очередь одобрения регистраций и правки карточек объектов.
- **OG-карточки для соцсетей** — автоматическая генерация превью `1200×630` для ссылок на объекты, профили и сайт.

## Стек и архитектура

| Слой | Технологии |
| --- | --- |
| **Backend (`backend/`)** | Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Uvicorn, PyJWT + bcrypt (отзыв токенов `RevokedToken` и `token_valid_after`), Pillow (`400×700` превью, `320×320` аватары, `1200×630` OG), гибридный rate-limit (Redis или in-memory) |
| **Frontend (`frontend/`)** | Vue 3.5, Vue Router 4.5, Tailwind CSS v4, Vite 7, Axios, OGL + Three.js (`ShaderStreetCanvas`, `ShaderTierBackdrop`, `ChromeStage3D` через `usePerformanceTier`), `lucide-vue-next`, self-hosted шрифты Syne / Unbounded / Space Grotesk / Space Mono |
| **БД и медиа** | PostgreSQL (`psycopg[binary]`, `NullPool` на Vercel Serverless) в проде, SQLite (`backend/kockers.db`) локально; медиафайлы в Vercel Blob с same-origin проксированием `/media/*` или локально в `backend/storage/` |
| **Дизайн-система** | Стиль `kockers-premium-street` и профиль проекта `kockers-ratings` в [`kockers-craft`](https://github.com/kockers-development/kockers-craft) |

REST API смонтирован на `/api/v1` (`auth`, `categories`, `subcategories`, `items`, `ratings`, `favorites`, `collections`, `users`, `notifications`, `reports`, `moderation`, `metadata`, `og`, `seasons`, `wrapped`, `health`) и `/up`.

## Требования

- **Python 3.12+**
- **Node.js 22+**

## Локальный запуск

### 1. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

- Скопируй `backend/.env.example` в `backend/.env` и задай `APP_ENV=development` (для прода нужен `SECRET_KEY` от 32 байт) и `DATABASE_URL` (по умолчанию используется локальный `sqlite:///./kockers.db`).
- Проверка состояния: `http://127.0.0.1:8000/api/v1/health` и `/up`.
- Swagger UI (при `APP_ENV=development` или `DISABLE_DOCS=false`): `http://127.0.0.1:8000/docs`.
- При `SEED_CATALOG_ON_START=true` сидер создаёт 4 базовые категории и 31 подкатегорию.
- Первый администратор создаётся на старте по переменным `ADMIN_EMAIL`, `ADMIN_PASSWORD` и `ADMIN_USERNAME` (демо-аккаунты и тестовые объекты не создаются).

### 2. Frontend (Vue 3 + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Dev-сервер открывается на `http://localhost:5173` и проксирует `/api` и `/storage` на `http://127.0.0.1:8000`.

Сборка бандла (`frontend/dist/`, который FastAPI также умеет раздавать напрямую):

```powershell
cd frontend
npm run build
```

## Продакшн и CI/CD

Репозиторий настроен для **Vercel Services** через [vercel.json](./vercel.json):

- `frontend` — Vite SPA в `frontend/` с fallback-маршрутизацией на `/index.html`.
- `backend` — FastAPI ASGI в `backend/` (`app.main:app`), обрабатывает `/api/(.*)`, `/up` и запросы ботов для OpenGraph.
- `/media/*` — edge-проксирование публичного хранилища Vercel Blob с долгим кешированием.

### Переменные среды продакшна

| Переменная | Назначение |
| --- | --- |
| `APP_ENV` | `production` |
| `SECRET_KEY` | Случайный секрет длиной от 32 байт |
| `DATABASE_URL` | Строка подключения PostgreSQL (`postgres://` и `postgresql://` приводятся к `postgresql+psycopg://`) |
| `BLOB_READ_WRITE_TOKEN` | Токен Vercel Blob для хранения обложек, превью и аватаров |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_USERNAME` | Данные для идемпотентного создания первого администратора |
| `PUBLIC_BASE_URL` | *(Опционально)* Канонический домен для OG-ссылок, CORS и `TrustedHostMiddleware` |
| `TRUST_PROXY_HEADERS` | `true` (включается автоматически при `VERCEL=1`) |
| `REDIS_URL` | *(Опционально)* URL Redis / Upstash для распределённого rate-limit |

### GitHub Actions (`.github/workflows/ci.yml`)

При пуше в `main`, открытии PR или ручном запуске `workflow_dispatch` выполняются:

1. `backend` — Python 3.12, установка `backend/requirements.txt`, `pytest -v`.
2. `frontend` — Node.js 22, `npm ci`, `npm run build`.
3. `deploy` — после прохождения `backend` и `frontend` выкатывает прод на Vercel командой `vercel deploy --prod --yes` (используются секреты `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`).

## Тесты и проверка

```powershell
# Автотесты бэкенда на изолированной временной БД
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Сборка фронтенда
cd frontend
npm run build
```

Перед правками UI проверяй изменения стилей и текстов через [`kockers-craft`](https://github.com/kockers-development/kockers-craft):

```sh
craft check frontend/src --style kockers-premium-street
```
