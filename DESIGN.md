---
version: "1.0"
name: ZineFoil
description: "Tactile Street-Zine meets Collectible Holo-Foil UI — airy editorial layouts, warm paper surfaces, espresso-ink outlines, lush 24px curves, vertical metallic foil spines, and layered trading-card depth."
colors:
  paper: "#FFFBFB"
  paper-warm: "#FAF3EE"
  ink: "#240A07"
  ink-muted: "#4E140E"
  accent-lime: "#A3D842"
  accent-lime-hover: "#8FC837"
  accent-crimson: "#A8362C"
  error-surface: "#FBE2DF"
  cosmic-navy: "#13182A"
  cosmic-violet: "#241C47"
  cosmic-teal: "#13313A"
  holo-cyan: "#A4FBF4"
  holo-lilac: "#E8B6FF"
  holo-indigo: "#8FA7FF"
  platinum-steel: "#1A2639"
  platinum-ice: "#90B8E8"
  gold-paper: "#FFFBE0"
  gold-foil: "#E5C13A"
  silver-paper: "#F8FAFE"
  silver-chrome: "#C2D2E8"
  bronze-paper: "#FCF2E8"
  bronze-copper: "#BA7E4F"
  dirt-kraft: "#EFE5DC"
  dirt-espresso: "#36281B"
typography:
  display-hero:
    fontFamily: Syne
    fontSize: 72px
    fontWeight: 800
    lineHeight: 1.02
    letterSpacing: -0.03em
  headline-lg:
    fontFamily: Syne
    fontSize: 44px
    fontWeight: 800
    lineHeight: 1.08
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Syne
    fontSize: 28px
    fontWeight: 800
    lineHeight: 1.18
    letterSpacing: -0.015em
  headline-sm:
    fontFamily: Syne
    fontSize: 20px
    fontWeight: 800
    lineHeight: 1.25
  body-lg:
    fontFamily: Space Grotesk
    fontSize: 18px
    fontWeight: 500
    lineHeight: 1.65
  body-md:
    fontFamily: Space Grotesk
    fontSize: 15px
    fontWeight: 500
    lineHeight: 1.6
  body-sm:
    fontFamily: Space Grotesk
    fontSize: 13px
    fontWeight: 500
    lineHeight: 1.5
  label-lg:
    fontFamily: Space Mono
    fontSize: 13px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: 0.08em
  label-md:
    fontFamily: Space Mono
    fontSize: 11px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: 0.14em
  label-sm:
    fontFamily: Space Mono
    fontSize: 10px
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: 0.18em
rounded:
  xs: 8px
  sm: 12px
  md: 16px
  lg: 20px
  xl: 24px
  full: 9999px
spacing:
  xs: 8px
  sm: 12px
  md: 20px
  lg: 32px
  xl: 48px
  2xl: 64px
  3xl: 96px
components:
  button-primary:
    backgroundColor: "{colors.accent-lime}"
    textColor: "{colors.ink}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.full}"
    padding: 14px
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.full}"
    padding: 12px
  input-field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: 14px
  card-collectible:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.xl}"
    padding: 20px
  pill-stamp:
    backgroundColor: "{colors.paper-warm}"
    textColor: "{colors.ink}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.full}"
    padding: 6px
---

# ZineFoil Design System

> **ZineFoil** — авторская гибридная дизайн-система на стыке **уличного принт-зина (Street-Zine)** и **коллекционных фольгированных карточек (Holo Foil / Wrapped)**. Создана для продуктов с характером: рейтинговых площадок, музыкальных и медиа-каталогов, креативных комьюнити, игровых хабов и портфолио.

---

## Overview

**Суть стиля:** тёплая журнальная бумага и жирная эспрессо-тушь дают ощущение ручной печати и «воздуха», а мягкие скругления `24px`, вертикальные металлизированные корешки, многослойные тени-стопки и хром-звёзды превращают карточки, баннеры и пассы в **коллекционные артефакты**, которые хочется разглядывать и собирать.

**Пять опорных принципов ZineFoil:**
1. **Воздух прежде плотности:** щедрые внешние отступы секций (`48px–96px`), широкие сетки (`gap: 28px–32px`) и просторный внутренний padding (`24px–36px`) не дают жирным обводкам и декоративным деталям перегрузить взгляд.
2. **Мягкая геометрия + жёсткая тушь:** вместо острых квадратов используются плавные скругления (`24px` у карточек, `16px` у полей, `9999px` у кнопок и бейджей), всегда обрамлённые чёткой полной рамкой `2px solid #240A07`.
3. **Вертикальный фольгированный корешок (Foil Spine):** фирменный элемент навигации и коллекционности — узкая внутренняя правая полоса (`32px–40px`) с вертикальной типографикой `writing-mode: vertical-rl`, металлическим градиентом и диагональным бликом при наведении.
4. **Многослойная тень-стопка (Stacked Deck Shadow):** вместо размытых CSS-теней используются твёрдые оффсетные слои — один слой туши для обычных блоков и трёхслойная «колода» с цветным фольгированным сдвигом для ключевых и высокоуровневых карточек.
5. **Тактильная интерактивность:** нажатие кнопок физически «вдавливает» тень в ноль, 3D-трофеи и звёзды оживают при ховере, а быстрые 1-клик панели и живые превью дают мгновенный отклик.

---

## Colors

### Базовая палитра (Print & Ink)
| Токен | HEX | Назначение |
| :--- | :--- | :--- |
| `paper` | `#FFFBFB` | Основной фон страницы и светлых карточек (тёплая бумага, не стерильный `#FFFFFF`) |
| `paper-warm` | `#FAF3EE` | Вторичные поверхности, плашки телеметрии, подложки фильтров и футер |
| `ink` | `#240A07` | Основная тушь: заголовки, границы `2px`, жёсткие тени, контрастный текст |
| `ink-muted` | `#4E140E` | Вторичный текст, описания, подписи метаданных |
| `accent-lime` | `#A3D842` | Главный интерактивный акцент (Primary CTA, активные фильтры, выделенные оценки, бегущая строка) |
| `accent-lime-hover` | `#8FC837` | Hover-состояние основного акцента |
| `accent-crimson` | `#A8362C` | Логотип, вторичный акцент, ссылки на hover, предупреждения/удаление |
| `error-surface` | `#FBE2DF` | Тональная подложка ошибок и деструктивных действий |

### Металлические и голографические акценты (Foil & Tier Surfaces)
- **Prism Holo (высший тир / VIP-пассы):** космический градиент `#13182A → #241C47 → #13313A`, свечение `#A4FBF4`, сирень `#E8B6FF`, индиго `#8FA7FF`.
- **Liquid Chrome (высокий тир):** стальной градиент `#1A2639 → #2D4360`, ледяной акцент `#90B8E8`.
- **24K Gold Foil:** шампанское золото `#FFFBE0 → #F7E58E`, акцент `#E5C13A`.
- **Chrome Silver:** матовое серебро `#F8FAFE → #DFE8F5`, акцент `#C2D2E8`.
- **Copper Bronze:** тёплая медь `#FCF2E8 → #E8C7AB`, акцент `#BA7E4F`.
- **Underground Dirt:** крафт `#EFE5DC → #DFCFC0` + растровый полутон + тушь `#36281B`.

> **Контрастность (WCAG AA):** на тёмных космических и стальных карточках основной текст всегда `#FFFBFB`, вспомогательные теги — `#A4FBF4` / `rgba(255,255,255,0.75)`. На светлых и золотых/серебряных карточках — строго `#240A07` и `#4E140E`.

---

## Typography

Триада шрифтов с чётким разделением ролей (рекомендуется self-hosted через `@fontsource`):

| Шрифт | Роль | Начертания | Где использовать |
| :--- | :--- | :--- | :--- |
| **Syne** | `font-display` | `700`, `800` | Крупные заголовки `H1–H3`, бренд, названия объектов и карточек |
| **Space Grotesk** | `font-sans` | `400`, `500`, `700` | Основной текст, описания, навигация, интерфейс |
| **Space Mono** | `font-mono` | `400`, `700` | Цифры, баллы, счётчики, бейджи, вертикальные надписи корешков, телеметрия |

**Правила типографики:**
- Метаданные и штампы (`EDITION`, `SCALE`, `LANE 01`) всегда набираются **Space Mono Bold, UPPERCASE** с увеличенным трекингом `0.12em–0.24em`.
- Числовые оценки и таблицы используют `Space Mono` — цифры не «прыгают» при живом пересчёте.
- Вертикальные надписи в корешках карточек: `writing-mode: vertical-rl`, `10px`, `tracking-[0.2em..0.24em]`.

---

## Layout

- **Максимальная ширина контейнера:** `1280px` (`max-w-7xl`).
- **Горизонтальные поля страницы:** `20px` (mobile) → `32px` (tablet `sm`) → `40px` (desktop `lg`).
- **Вертикальный ритм секций ("воздух"):**
  - Hero-секция: `py-16 sm:py-24` (`64px–96px`).
  - Внутренние страницы: `py-12 sm:py-16` (`48px–64px`).
  - Разрыв между крупными полосами контента: `space-y-16 sm:space-y-20` (`64px–80px`).
  - Сетка коллекционных карточек: `1` колонка (mobile) → `2` (tablet) → `4` (desktop) с увеличенным зазором **`gap-7 sm:gap-8` (`28px–32px`)**, чтобы многослойные тени-стопки и парящие звёзды не соприкасались.
  - Рабочая консоль (например, студия оценки): асимметричная 12-колоночная сетка `7 cols` (интерактивная зона) + `5 cols` (`lg:sticky lg:top-24` живой превью и аналитика).

---

## Elevation & Depth

В ZineFoil **запрещены мягкие размытые drop-shadow на контейнерах** (мягкая тень допускается только для парящих 3D-медалей/стикеров). Глубина строится через **твёрдые оффсеты**:

| Уровень | Класс / Стиль | CSS `box-shadow` | Применение |
| :--- | :--- | :--- | :--- |
| **L1 — Stamp** | Мелкие бейджи, теги, инпуты | `3px 3px 0px #240A07` | Инпуты, плашки баллов, маленькие штампы |
| **L2 — Tactile Control** | `.btn-street` | `4px 4px 0px #240A07` (active: `0px 0px`, `translate(3px, 3px)`) | Кнопки, фильтры, переключатели |
| **L3 — Zine Card** | `.card-poster` | `5px 5px 0px #240A07` (hover: `8px 8px`, `translate(-2px, -2px)`) | Обычные карточки, отзывы, информационные блоки |
| **L4 — Stacked Foil Deck** | `.card-zine-deck`, `.card-tier-*` | `4px 4px 0px #240A07, 8px 8px 0px <tier-accent>, 10px 10px 0px #240A07` | Коллекционные карточки тиров, Hero-баннеры, Search/Auth/Profile пассы |

---

## Shapes

Мягкие, осязаемые скругления без угловатой «квадратности»:

- **Внешние карточки, баннеры, пассы:** `24px` (`rounded-[24px]` / `1.5rem`).
- **Внутренние прилегающие углы** (обложка, футер, корешок внутри `2px` рамки): `22px` (`rounded-tl-[22px]`, `rounded-bl-[22px]`, `rounded-r-[22px]`) — идеально повторяют внешнюю дугу без зазоров!
- **Вложенные панели и обложки внутри с отступом:** `16px–20px` (`rounded-2xl` / `rounded-[20px]`).
- **Поля ввода и селекты (`.input-street`):** `16px` (`1rem`).
- **Кнопки, фильтры, бейджи, навигация:** полная капсула **`9999px` (`rounded-full`)**.
- **Декоративные стикеры и 4-лучевые хром-звёзды (`✦`):** вынесены за край контейнера (`overflow-visible`, `pointer-events-none`) с тонкой тушевой обводкой `stroke="#240A07"`.

---

## Components

### 1. Collectible Card (`.card-tier` + `.foil-spine-*`)
- **Структура:** `flex-row` внутри общей рамки `2px solid #240A07` и `rounded-[24px]`.
- **Левая часть (`flex-1`):** обложка `aspect-square` (компактная пропорция коллекционной карточки, без чрезмерного вытягивания по высоте, с тонким металлическим внутренним кольцом на высоких тирах) + нижний блок метаданных с двухколоночной телеметрией (`EDITION` / `VOTES + CTA`).
- **Правая часть (`w-8`..`w-10`):** внутренний вертикальный корешок с градиентом фольги, отделённый структурной вертикальной линией `border-l-2 border-[#240A07]`.
- **Акценты:** полупрозрачный малярный скотч (`.street-tape`) сверху, 3D-медальон на стыке обложки и футера, мерцающие 4-лучевые звёзды по углам для высших тиров.

### 2. Zine Deck Console / Member Pass (`.card-zine-deck`)
- Используется для ключевых экранов (Поиск, Категории, Авторизация, Профиль), чтобы **весь сайт сохранял единый коллекционный почерк**, а не только сетка карточек.
- Состоит из просторного основного блока (`p-6 sm:p-9`), вертикального лаймового или голографического корешка справа и трёхслойной тени-стопки.

### 3. Tactile Pill Buttons (`.btn-street`)
- Полностью скруглённая капсула (`rounded-full`), `border-2 border-[#240A07]`, `shadow-[4px_4px_0px_#240A07]`.
- При нажатии физически опускается вниз-вправо (`translate(3px, 3px)`), тень схлопывается в `0`.

### 4. One-Tap Rating Studio (Паттерн UX оценки)
- Вместо мелких ползунков `<input type="range">` для дискретных шкал (`1–5`, `1–10`) используются **тактильные кликабельные числовые кнопки** с подсветкой прогрессии до выбранного балла.
- Сверху — строка быстрых пресетов (`DIRT | MID | GOLD | PEAK | MAX`) для старта в 1 клик.
- Справа — липкая (`sticky`) карточка живого превью, которая на лету меняет тир, фольгу, звёзды, 3D-медаль и прогресс-бар до следующего ранга.

### 5. Liquid Glass Pedestal
- Матовый полупрозрачный пьедестал с живым SVG-фильтром `feTurbulence + feDisplacementMap`, обрамлённый стандартной тушевой рамкой `2px solid #240A07` и `rounded-[22px]`. Используется для главного трофея/оценки на странице объекта.

---

## Collectible Tier System

Готовая матрица для рейтингов, уровней подписки, редкости предметов или достижений:

| Тир | Код | Карточка (фон) | Корешок (Foil Spine) | Тень-стопка | Звёзды (`✦`) | Текстура |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **DIAMOND** | `T-01` | Космический индиго-тиловый | Радужный holo-градиент (анимированный) | `#8CF3EC` → `#9D8BFF` | 3 | Звёздная пыль (35%) |
| **PLATINUM** | `T-02` | Полуночная сталь | Жидкий хром-синий (анимированный) | `#90B8E8` → `#B9D6F8` | 2 | Звёздная пыль (35%) |
| **GOLD** | `T-03` | Тёплая 24K фольга | Золотой металлик (анимированный) | `#E5C13A` → `#F3D660` | 1 | Золотой шиммер (65%) |
| **SILVER** | `T-04` | Сатиновое серебро | Матовый хром | `#C2D2E8` | 0 | Чистый сатин |
| **BRONZE** | `T-05` | Обожжённый медный крафт | Терракотовая медь | `#BA7E4F` | 0 | Тёплый градиент |
| **DIRT** | `T-06` | Сырой крафт | Эспрессо-асфальт | `#240A07` | 0 | Растровый полутон |
| **UNRATED** | `NEW` | Бумага `#FFFBFB` | Тёплая бумага `#FAF3EE` | `#240A07` | 0 | Чистая бумага |

---

## Motion & Micro-Interactions

- **Пружинистый отклик карточек и кнопок:** `cubic-bezier(0.34, 1.56, 0.64, 1)` (`160ms–260ms`).
- **Фольгированный блик (`.foil-sheen::after`):** диагональный световой луч пробегает по корешку и обложке при наведении (`650ms`).
- **Перелив голограммы (`holo-spine-flow`):** плавное вертикальное дыхание градиента (`7s–9s ease-in-out infinite`) только на `DIAMOND`, `PLATINUM`, `GOLD`.
- **Мерцание хром-звёзд (`sparkle-twinkle`):** мягкий масштаб `0.92 → 1.14` и поворот `10deg` (`3.4s–4.1s`).
- **3D-медали и звёзды-вспышки:** спокойное вращение подложки (`18s linear infinite`), ускоряющееся при наведении на карточку (`5s`), плюс поп-масштаб медали (`scale(1.36) → scale(1.48)`).
- **Доступность:** блок `@media (prefers-reduced-motion: reduce)` полностью отключает все бесконечные анимации и переходы.

---

## Do's and Don'ts

### Do (Делай так)
- **Всегда** оборачивай переиспользуемые классы компонентов (`.card-poster`, `.card-tier`, `.btn-street`, `.input-street`) в `@layer components { ... }` при использовании Tailwind CSS v4, чтобы утилиты (`pl-11`, `bg-*`, `hidden`) сохраняли приоритет.
- **Всегда** рисуй полную замкнутую рамку `border-2 border-[#240A07]` вокруг скруглённых карточек (`rounded-[24px]`).
- **Всегда** согласуй радиус внутренних прилегающих элементов (`outerRadius - borderWidth`, например `24px - 2px = 22px`).
- **Оставляй воздух:** между секциями `64px–80px`, в сетке карточек `28px–32px`.
- **Используй `overflow-visible`** на карточках со стикерами, звёздами и скотчем, а `overflow-hidden` — только на внутреннем контейнере обложки/фона.

### Don't (Никогда не делай так)
- **Никогда** не добавляй односторонний цветной `border-left` / `border-right` к скруглённой карточке — на дуге это даёт некрасивые изогнутые «скобки». Для цветового акцента используй внутренний flex-корешок (отделённый тушевой линией внутри полной рамки), тональный фон или бейдж.
- **Никогда** не смешивай острые квадратные кнопки (`rounded-sm`) и мягкие капсулы (`rounded-full`) в одном экране.
- **Никогда** не используй стерильно-белый `#FFFFFF` и чистый чёрный `#000000` как основные поверхности — держи тёплую бумагу `#FFFBFB` и глубокую тушь `#240A07`.
- **Никогда** не ставь яркую звёздную пыль (`opacity > 40%`) поверх мелкого текста — снижай прозрачность текстуры до `35%`, чтобы цифры и подписи читались без усилий.

---

## Quick Start for New Projects (Tailwind CSS v4)

Скопируй этот стартовый блок в `src/style.css` нового проекта, подключи шрифты `@fontsource/syne`, `@fontsource/space-grotesk`, `@fontsource/space-mono` — и базовая геометрия **ZineFoil** сразу заработает:

```css
@import "tailwindcss";

@theme {
  --font-display: "Syne", ui-sans-serif, system-ui, sans-serif;
  --font-sans: "Space Grotesk", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "Space Mono", ui-monospace, SFMono-Regular, monospace;

  --color-paper: #FFFBFB;
  --color-paper-warm: #FAF3EE;
  --color-ink: #240A07;
  --color-ink-muted: #4E140E;
  --color-crimson: #A8362C;
  --color-lime-acid: #A3D842;
}

@layer components {
  .card-poster {
    background-color: #FFFBFB;
    border: 2px solid #240A07;
    border-radius: 1.5rem;
    box-shadow: 5px 5px 0px #240A07;
    transition: transform 220ms cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 220ms ease;
  }

  .card-zine-deck {
    background-color: #FFFBFB;
    border: 2px solid #240A07;
    border-radius: 1.5rem;
    box-shadow: 4px 4px 0px #240A07, 8px 8px 0px #A3D842, 10px 10px 0px #240A07;
    transition: transform 240ms cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 240ms ease;
  }

  .btn-street {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    border: 2px solid #240A07;
    border-radius: 9999px;
    box-shadow: 4px 4px 0px #240A07;
    font-weight: 700;
    transition: transform 160ms cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 160ms ease;
  }

  .btn-street:active:not(:disabled) {
    transform: translate(3px, 3px);
    box-shadow: 0 0 0 #240A07;
  }

  .input-street {
    width: 100%;
    background-color: #FFFBFB;
    border: 2px solid #240A07;
    border-radius: 1rem;
    padding: 0.85rem 1.15rem;
    box-shadow: 3px 3px 0px #240A07;
  }

  .writing-vertical {
    writing-mode: vertical-rl;
    text-orientation: mixed;
  }
}
```
