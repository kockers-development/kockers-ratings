# Kockers Ratings — Руководство для агентов

`ru-text: ты`

Платформа оценки объектов (7 критериев, 6 рангов `dirt` → `diamond`, коллекции, сезоны, Wrapped, модерация, OG-карточки `1200×630`). Продакшн: `https://kockers-ratings.vercel.app`.

## Архитектура и стек

| Слой | Путь | Ключевые технологии |
| --- | --- | --- |
| Backend | `backend/app/` | Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT + bcrypt, Pillow, httpx; роутеры на `/api/v1/*` и `/up` |
| Frontend | `frontend/src/` | Vue 3.5, Vue Router 4.5, Tailwind CSS v4 (`@layer components`), Vite 7, Axios (`/api/v1`), OGL + Three.js, i18n (`ru` / `en`) |
| БД и медиа | `backend/app/database.py`, `backend/app/services/media.py` | PostgreSQL (`psycopg[binary]`, `NullPool` на Vercel) в проде, SQLite (`backend/kockers.db`) локально; медиа в Vercel Blob (прокси `/media/*`) или `backend/storage/` |
| Хостинг | `vercel.json` | Vercel Services: `frontend` (Vite SPA) + `backend` (FastAPI `app.main:app`, `/api/*`, `/up`, бот-rewrites для OG) |

## Команды запуска и проверки

```powershell
# Backend (из backend/)
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
.\.venv\Scripts\python.exe -m pytest -v

# Frontend (из frontend/)
npm run dev
npm run build

# Проверка стиля UI (из корня)
craft check frontend/src
```

- **Перед сдачей изменений:**
  - Правки бэкенда → целевые `pytest`; правки БД, auth или `main.py` → полный `pytest -v`.
  - Правки фронтенда → `npm run build` и `craft check frontend/src` (до 0 ошибок).
  - В отчёте указывать только свежие результаты прогона.

## Ключевые переменные среды (`backend/app/config.py`)

| Переменная | Назначение |
| --- | --- |
| `APP_ENV`, `SECRET_KEY` | `production` / `development` / `test`; в проде `SECRET_KEY` обязателен (≥ 32 байт) |
| `DATABASE_URL` | PostgreSQL (`postgres://` / `postgresql://` приводятся к `postgresql+psycopg://`) или локальный SQLite |
| `RUN_SCHEMA_SYNC_ON_START` | Синхронизация схемы на старте (`lifespan`); при `false` подстраховывает `SchemaRecoveryMiddleware` |
| `BLOB_READ_WRITE_TOKEN` | Токен Vercel Blob для медиа; без него файлы пишутся в локальный `STORAGE_DIR` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Идемпотентный bootstrap первого администратора в `seeder.py` |
| `PUBLIC_BASE_URL`, `REDIS_URL` | Канонический origin (OG, CORS, TrustedHost) и опциональный Redis для rate-limit |
| `RESEND_API_KEY`, `SMTP_*` | Транспорт почты (приоритет Resend API → SMTP) |
| `ERROR_ALERTS_*` | Алерты админам в `production` (`ERROR_ALERTS_ENABLED`, `ERROR_ALERT_EMAILS`, `ERROR_ALERT_DEDUP_SECONDS`, `ERROR_ALERT_TIMEOUT_SECONDS`) |

## База данных и миграции

Проект работает без Alembic: инкрементальные миграции живут в `ensure_schema_upgrades()` (`backend/app/database.py`), а на случай `RUN_SCHEMA_SYNC_ON_START=false` или холодного старта на Vercel срабатывает `SchemaRecoveryMiddleware` (`backend/app/main.py`).

При добавлении колонки или изменении типа в ORM-моделях (`backend/app/models/*.py`) **обязательно**:
1. Добавить DDL в `table_migrations` внутри `backend/app/database.py` (совместимо с SQLite и PostgreSQL `ADD COLUMN IF NOT EXISTS`).
2. Добавить или обновить регрессионный тест миграции на устаревшей схеме таблицы.
3. Необязательные индексы (`CREATE UNIQUE INDEX`) выполнять в savepoint (`conn.begin_nested()`), чтобы сбой индекса не откатывал `ALTER TABLE`.
4. Конкурентный DDL в PostgreSQL сериализуется через `pg_advisory_xact_lock` — не убирать блокировку.

## Дизайн-система (`kockers-premium-street`)

Источник правды: профиль `kockers-ratings` / стиль `kockers-premium-street` в `kockers-craft` и `frontend/src/style.css`. Файл `DESIGN.md` в корне содержит устаревшие заметки по `ZineFoil` — на него не ориентироваться.

- **Обязательно:** 2px обводка `--kr-outline`, жёсткие офсетные тени `--kr-shadow` без размытия, полная поддержка 7 адаптивных тем рангов (`--tier-*`: `unrated`, `dirt`, `bronze`, `silver`, `gold`, `platinum`, `diamond`) в светлом и тёмном режимах.
- **Радиусы:** мелкие контролы, кнопки, поля, бейджи и опции — строго пилюли или круги (`9999px`); крупные карточки, блоки и `textarea` — `20–28px`.
- **Запрещено:**
  - односторонние цветные `border-left` / `border-right` на скруглённых карточках;
  - прямоугольные и мелкоскруглённые формы (`rounded-sm..xl`);
  - нативные `<select>` (использовать `StreetSelect`) и системные скроллбары;
  - бегущие строки/тикеры (`StreetTicker`), градиентный прогресс-бар в шапке, лишние декоративные пилюли в Hero, `preserve-3d` на `TiltHoloCard`.

## Язык, тексты и ошибки

- **Двуязычность:** любые новые UI-строки добавлять одновременно в `frontend/src/i18n/messages/ru.js` и `frontend/src/i18n/messages/en.js`.
- **Обращение (RU):** строго на **«ты»** во всём интерфейсе — формы, валидация, тосты, пустые состояния, ошибки и письма.
- **Сообщения об ошибках:**
  - Никогда не показывать пользователю сырые HTTP-коды (`Request failed with status code 500`), английские тексты Axios/FastAPI, SQL-ошибки или стектрейсы.
  - Валидационные и бизнес-ошибки (4xx) — коротко объяснять, что исправить, без вины пользователя.
  - Неожиданные сбои (5xx и крэши UI) обрабатываются единообразно: `backend/app/services/error_handling.py` (500 JSON + `X-Incident-Id`), `backend/app/services/error_alerts.py` + `backend/app/routers/client_errors.py` (дедупликация 15 мин и письма админам в `production`), `frontend/src/api/client.js` (`normalizeApiError`/`extractApiError`), `frontend/src/store/crashStore.js` и `frontend/src/components/CrashFallbackScreen.vue`.

## Почта, CI/CD и гигиена git

- **Почта:** `backend/app/services/mailer.py` — приоритет `RESEND_API_KEY` → `SMTP_*`, единый HTML-шаблон `_render_email_html` в палитре проекта. Сам `send_email` не фильтрует `APP_ENV`, поэтому в `development` не задавать продовые ключи, а в тестах всегда мокать транспорт.
- **CI/CD (`.github/workflows/ci.yml`):** на push в `main`, PR и `workflow_dispatch` параллельно запускаются `Backend Tests` (Python 3.12, `pytest -v`) и `Frontend Build` (Node 22, `npm run build`); после успеха обоих на `main` (push / `workflow_dispatch`) выполняется `vercel deploy --prod --yes`.
- **Важно:** правки только `**.md` (включая `AGENTS.md`) пропускают CI/CD по `paths-ignore: ["**.md"]`.
- **Git:** не коммитить секреты (`.env`, `kockers.db`, `storage/`), а также упоминания ассистентов/нейросетей и трейлеры соавторства в коммитах, PR и артефактах.
