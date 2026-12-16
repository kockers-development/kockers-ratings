from datetime import datetime, timezone
import re
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.catalog import Category, Item, Subcategory
from app.models.moderation import RatingHistory
from app.models.progression import (
    KxpLedger,
    SeasonTrophy,
    UserAchievement,
    UserSeasonStats,
)
from app.models.rating import Favorite, Rating
from app.models.social import Collection, Follow, RatingComment, RatingReaction
from app.models.user import User
from app.services.ranking import get_rank_icon

_MARKDOWN_RE = re.compile(r"(^|\n)\s{0,3}(#{1,6}\s|>\s|[-*+]\s)|(\*\*|__|`|~~|\[.+?\]\(.+?\))")


def _ach(
    *,
    key: str,
    category: str,
    title_ru: str,
    title_en: str,
    description_ru: str,
    description_en: str,
    icon: str,
    rarity: str,
    target: int,
    reward_kxp: int,
    reward_type: str,
    reward_id: str,
    reward_name_ru: str,
    reward_name_en: str,
    reward_preview: dict[str, Any],
) -> dict[str, Any]:
    return {
        "key": key,
        "category": category,
        "title_ru": title_ru,
        "title_en": title_en,
        "description_ru": description_ru,
        "description_en": description_en,
        "icon": icon,
        "rarity": rarity,
        "target": target,
        "reward_kxp": reward_kxp,
        "reward_type": reward_type,
        "reward_id": reward_id,
        "reward_name_ru": reward_name_ru,
        "reward_name_en": reward_name_en,
        "reward_preview": reward_preview,
    }


ACHIEVEMENTS_CATALOG: tuple[dict[str, Any], ...] = (
    # ------------------------------------------------------------------
    # 1. ratings (8)
    # ------------------------------------------------------------------
    _ach(
        key="first_rating",
        category="ratings",
        title_ru="Первый голос",
        title_en="First Verdict",
        description_ru="Поставь первую оценку объекту в каталоге",
        description_en="Submit your very first rating in the catalog",
        icon="star",
        rarity="common",
        target=1,
        reward_kxp=25,
        reward_type="title",
        reward_id="title_first_voice",
        reward_name_ru="Первый голос",
        reward_name_en="First Voice",
        reward_preview={"color": "#0B1536", "bg": "#32E05B", "style": "diecut"},
    ),
    _ach(
        key="ratings_5",
        category="ratings",
        title_ru="Пять заходов",
        title_en="Warm-Up Critic",
        description_ru="Оцени 5 объектов из любых категорий",
        description_en="Rate 5 items across any categories",
        icon="sparkles",
        rarity="common",
        target=5,
        reward_kxp=35,
        reward_type="badge_sticker",
        reward_id="badge_five_deep",
        reward_name_ru="Пять заходов",
        reward_name_en="Five Deep",
        reward_preview={"color": "#32E05B", "bg": "#0B1536", "glyph": "zap", "shape": "diecut"},
    ),
    _ach(
        key="ratings_10",
        category="ratings",
        title_ru="Десятка на счету",
        title_en="Ten on the Board",
        description_ru="Собери 10 оценённых объектов в профиле",
        description_en="Reach 10 rated items on your profile",
        icon="layers",
        rarity="common",
        target=10,
        reward_kxp=50,
        reward_type="avatar_frame",
        reward_id="frame_street_ink",
        reward_name_ru="Чернильный контур",
        reward_name_en="Street Ink",
        reward_preview={"color": "#0B1536", "secondary": "#32E05B", "style": "double_ink"},
    ),
    _ach(
        key="veteran",
        category="ratings",
        title_ru="Ветеран оценок",
        title_en="Rating Veteran",
        description_ru="Оцени 25 объектов на площадке",
        description_en="Rate 25 items on the platform",
        icon="award",
        rarity="rare",
        target=25,
        reward_kxp=80,
        reward_type="banner_theme",
        reward_id="banner_zine_grid",
        reward_name_ru="Зин-сетка",
        reward_name_en="Zine Grid",
        reward_preview={"bg": "#0B1536", "accent": "#32E05B", "pattern": "grid"},
    ),
    _ach(
        key="ratings_50",
        category="ratings",
        title_ru="Полсотни вердиктов",
        title_en="Fifty Verdicts",
        description_ru="Выставь 50 оценок в каталоге",
        description_en="Submit 50 ratings across the catalog",
        icon="flame",
        rarity="rare",
        target=50,
        reward_kxp=120,
        reward_type="title",
        reward_id="title_verdict_machine",
        reward_name_ru="Машина вердиктов",
        reward_name_en="Verdict Machine",
        reward_preview={"color": "#FFFFFF", "bg": "#1646CE", "style": "pill"},
    ),
    _ach(
        key="ratings_100",
        category="ratings",
        title_ru="Центурион каталога",
        title_en="Catalog Centurion",
        description_ru="Оцени 100 объектов без единого пропуска",
        description_en="Rate 100 items across the catalog",
        icon="shield",
        rarity="epic",
        target=100,
        reward_kxp=180,
        reward_type="avatar_frame",
        reward_id="frame_cobalt_spark",
        reward_name_ru="Кобальтовый импульс",
        reward_name_en="Cobalt Spark",
        reward_preview={"color": "#1646CE", "secondary": "#38BDF8", "style": "electric_ring"},
    ),
    _ach(
        key="ratings_250",
        category="ratings",
        title_ru="Архивариус вкуса",
        title_en="Archivist of Taste",
        description_ru="Достигни отметки в 250 оценок",
        description_en="Reach the milestone of 250 ratings",
        icon="crown",
        rarity="legendary",
        target=250,
        reward_kxp=250,
        reward_type="banner_theme",
        reward_id="banner_obsidian_vault",
        reward_name_ru="Обсидиановый архив",
        reward_name_en="Obsidian Vault",
        reward_preview={"bg": "#070B19", "accent": "#38BDF8", "pattern": "vault"},
    ),
    _ach(
        key="edited_verdict",
        category="ratings",
        title_ru="Пересмотр дела",
        title_en="Second Thought",
        description_ru="Отредактируй любую свою оценку",
        description_en="Edit any of your existing ratings",
        icon="edit",
        rarity="common",
        target=1,
        reward_kxp=20,
        reward_type="badge_sticker",
        reward_id="badge_redraft",
        reward_name_ru="Правка по делу",
        reward_name_en="Re-Draft",
        reward_preview={"color": "#FACC15", "bg": "#0B1536", "glyph": "pen", "shape": "diecut"},
    ),
    # ------------------------------------------------------------------
    # 2. reviews (7)
    # ------------------------------------------------------------------
    _ach(
        key="first_review",
        category="reviews",
        title_ru="Проба пера",
        title_en="First Ink",
        description_ru="Напиши первый развёрнутый отзыв длиной от 40 символов",
        description_en="Write your first detailed review of at least 40 characters",
        icon="feather",
        rarity="common",
        target=1,
        reward_kxp=25,
        reward_type="badge_sticker",
        reward_id="badge_sharpie",
        reward_name_ru="Острый маркер",
        reward_name_en="Sharpie Tag",
        reward_preview={"color": "#32E05B", "bg": "#0B1536", "glyph": "feather", "shape": "pill"},
    ),
    _ach(
        key="reviews_5",
        category="reviews",
        title_ru="Набрал ход",
        title_en="Finding the Voice",
        description_ru="Оставь 5 содержательных отзывов от 40 символов",
        description_en="Write 5 thoughtful reviews of at least 40 characters",
        icon="book-open",
        rarity="common",
        target=5,
        reward_kxp=40,
        reward_type="title",
        reward_id="title_chronicler",
        reward_name_ru="Хроникёр",
        reward_name_en="Chronicler",
        reward_preview={"color": "#0B1536", "bg": "#E6EEFF", "style": "zine"},
    ),
    _ach(
        key="ten_reviews",
        category="reviews",
        title_ru="Автор 10 отзывов",
        title_en="Ten Full Reviews",
        description_ru="Напиши 10 развёрнутых текстовых отзывов",
        description_en="Write 10 detailed written reviews",
        icon="file-text",
        rarity="rare",
        target=10,
        reward_kxp=70,
        reward_type="avatar_frame",
        reward_id="frame_zine_cut",
        reward_name_ru="Вырезка из зина",
        reward_name_en="Zine Cutout",
        reward_preview={"color": "#FACC15", "secondary": "#0B1536", "style": "dashed_cut"},
    ),
    _ach(
        key="reviews_25",
        category="reviews",
        title_ru="Штатный колумнист",
        title_en="Resident Columnist",
        description_ru="Опубликуй 25 подробных рецензий",
        description_en="Publish 25 full-length reviews",
        icon="newspaper",
        rarity="rare",
        target=25,
        reward_kxp=110,
        reward_type="banner_theme",
        reward_id="banner_editorial_press",
        reward_name_ru="Редакционный пресс",
        reward_name_en="Editorial Press",
        reward_preview={"bg": "#111D45", "accent": "#FACC15", "pattern": "halftone"},
    ),
    _ach(
        key="reviews_50",
        category="reviews",
        title_ru="Главный рецензент",
        title_en="Chief Reviewer",
        description_ru="Дойди до 50 развёрнутых отзывов",
        description_en="Reach 50 detailed written reviews",
        icon="mic",
        rarity="epic",
        target=50,
        reward_kxp=170,
        reward_type="title",
        reward_id="title_chief_critic",
        reward_name_ru="Главред вкуса",
        reward_name_en="Chief Editor",
        reward_preview={"color": "#0B1536", "bg": "#FACC15", "style": "foil"},
    ),
    _ach(
        key="longform_essay",
        category="reviews",
        title_ru="Лонгрид-разбор",
        title_en="Longform Breakdown",
        description_ru="Напиши отзыв длиной не меньше 500 символов",
        description_en="Write a single review of at least 500 characters",
        icon="scroll",
        rarity="rare",
        target=500,
        reward_kxp=60,
        reward_type="badge_sticker",
        reward_id="badge_essay_wall",
        reward_name_ru="Стена текста",
        reward_name_en="Essay Wall",
        reward_preview={"color": "#FFFFFF", "bg": "#1646CE", "glyph": "align-left", "shape": "diecut"},
    ),
    _ach(
        key="markdown_stylist",
        category="reviews",
        title_ru="Мастер вёрстки",
        title_en="Markdown Stylist",
        description_ru="Оформи 3 отзыва с разметкой Markdown",
        description_en="Format 3 reviews using Markdown syntax",
        icon="code",
        rarity="common",
        target=3,
        reward_kxp=35,
        reward_type="banner_theme",
        reward_id="banner_mono_type",
        reward_name_ru="Моноширинный лист",
        reward_name_en="Monospace Sheet",
        reward_preview={"bg": "#162040", "accent": "#32E05B", "pattern": "typewriter"},
    ),
    # ------------------------------------------------------------------
    # 3. catalog (7)
    # ------------------------------------------------------------------
    _ach(
        key="first_item",
        category="catalog",
        title_ru="Первый экспонат",
        title_en="First Drop",
        description_ru="Добавь свой первый объект в каталог",
        description_en="Submit your first item to the catalog",
        icon="plus-circle",
        rarity="common",
        target=1,
        reward_kxp=30,
        reward_type="badge_sticker",
        reward_id="badge_first_drop",
        reward_name_ru="Первый релиз",
        reward_name_en="First Drop",
        reward_preview={"color": "#0B1536", "bg": "#32E05B", "glyph": "package", "shape": "diecut"},
    ),
    _ach(
        key="curator",
        category="catalog",
        title_ru="Куратор",
        title_en="Curator",
        description_ru="Добавь 3 объекта или собери публичную подборку",
        description_en="Add 3 items or create a public collection",
        icon="folder",
        rarity="rare",
        target=3,
        reward_kxp=65,
        reward_type="avatar_frame",
        reward_id="frame_gallery_tape",
        reward_name_ru="Малярный скотч",
        reward_name_en="Masking Tape",
        reward_preview={"color": "#F6EECE", "secondary": "#0B1536", "style": "tape"},
    ),
    _ach(
        key="catalog_10",
        category="catalog",
        title_ru="Поставщик сцены",
        title_en="Scene Supplier",
        description_ru="Загрузи 10 объектов в общую базу",
        description_en="Contribute 10 items to the catalog",
        icon="upload",
        rarity="rare",
        target=10,
        reward_kxp=100,
        reward_type="title",
        reward_id="title_supplier",
        reward_name_ru="Поставщик сцены",
        reward_name_en="Scene Supplier",
        reward_preview={"color": "#0B1536", "bg": "#38BDF8", "style": "sticker"},
    ),
    _ach(
        key="pioneer_3",
        category="catalog",
        title_ru="Первооткрыватель",
        title_en="Trailblazer",
        description_ru="Добавь и первым оцени 3 новых объекта",
        description_en="Create and be the first to rate 3 items",
        icon="compass",
        rarity="rare",
        target=3,
        reward_kxp=85,
        reward_type="badge_sticker",
        reward_id="badge_compass",
        reward_name_ru="Первопроходец",
        reward_name_en="Trailblazer",
        reward_preview={"color": "#38BDF8", "bg": "#0B1536", "glyph": "compass", "shape": "circle"},
    ),
    _ach(
        key="all_categories",
        category="catalog",
        title_ru="Всеядный критик",
        title_en="Omnivore Critic",
        description_ru="Оцени объекты во всех одобренных категориях",
        description_en="Rate items across every approved category",
        icon="globe",
        rarity="epic",
        target=4,
        reward_kxp=120,
        reward_type="banner_theme",
        reward_id="banner_spectrum_split",
        reward_name_ru="Спектр сцен",
        reward_name_en="Scene Spectrum",
        reward_preview={"bg": "#0B1536", "accent": "#38BDF8", "pattern": "split_prism"},
    ),
    _ach(
        key="genre_explorer",
        category="catalog",
        title_ru="Исследователь жанров",
        title_en="Subcategory Diver",
        description_ru="Поставь оценки в 10 разных подкатегориях",
        description_en="Rate items across 10 distinct subcategories",
        icon="map",
        rarity="rare",
        target=10,
        reward_kxp=75,
        reward_type="avatar_frame",
        reward_id="frame_radar_mesh",
        reward_name_ru="Сетка радара",
        reward_name_en="Radar Mesh",
        reward_preview={"color": "#32E05B", "secondary": "#1646CE", "style": "radar"},
    ),
    _ach(
        key="category_architect",
        category="catalog",
        title_ru="Архитектор полок",
        title_en="Shelf Architect",
        description_ru="Создай свою категорию или 2 подкатегории",
        description_en="Create a new category or 2 subcategories",
        icon="grid",
        rarity="epic",
        target=1,
        reward_kxp=110,
        reward_type="title",
        reward_id="title_architect",
        reward_name_ru="Архитектор полок",
        reward_name_en="Shelf Architect",
        reward_preview={"color": "#FFFFFF", "bg": "#0B1536", "style": "blueprint"},
    ),
    # ------------------------------------------------------------------
    # 4. ranks (7)
    # ------------------------------------------------------------------
    _ach(
        key="diamond_hunter",
        category="ranks",
        title_ru="Охотник за бриллиантами",
        title_en="Diamond Hunter",
        description_ru="Выдай хотя бы одну оценку ранга Diamond (23.00+)",
        description_en="Award at least one Diamond-tier rating (23.00+)",
        icon="gem",
        rarity="rare",
        target=1,
        reward_kxp=60,
        reward_type="badge_sticker",
        reward_id="badge_diamond_cut",
        reward_name_ru="Грань Diamond",
        reward_name_en="Diamond Cut",
        reward_preview={"color": "#38BDF8", "bg": "#E0F2FE", "glyph": "gem", "shape": "diamond"},
    ),
    _ach(
        key="diamond_5",
        category="ranks",
        title_ru="Бриллиантовая полка",
        title_en="Diamond Shelf",
        description_ru="Собери 5 объектов с твоей оценкой Diamond",
        description_en="Give 5 items a Diamond-tier rating",
        icon="diamond",
        rarity="epic",
        target=5,
        reward_kxp=130,
        reward_type="avatar_frame",
        reward_id="frame_prism_holo",
        reward_name_ru="Призма Holo",
        reward_name_en="Prism Holo",
        reward_preview={"color": "#38BDF8", "secondary": "#D6EFEF", "style": "holo_prism"},
    ),
    _ach(
        key="perfect_25",
        category="ranks",
        title_ru="Абсолют 25.00",
        title_en="Absolute 25.00",
        description_ru="Поставь максимальный балл 25.00 по всем критериям",
        description_en="Award a perfect 25.00 score across every criterion",
        icon="sun",
        rarity="epic",
        target=1,
        reward_kxp=140,
        reward_type="banner_theme",
        reward_id="banner_chrome_mirror",
        reward_name_ru="Жидкий хром",
        reward_name_en="Liquid Chrome",
        reward_preview={"bg": "#1E293B", "accent": "#CBD5E1", "pattern": "chrome"},
    ),
    _ach(
        key="platinum_club",
        category="ranks",
        title_ru="Платиновый стандарт",
        title_en="Platinum Standard",
        description_ru="Поставь 5 оценок уровня Platinum и выше (19.50+)",
        description_en="Give 5 ratings of Platinum tier or higher (19.50+)",
        icon="award",
        rarity="rare",
        target=5,
        reward_kxp=75,
        reward_type="title",
        reward_id="title_platinum_eye",
        reward_name_ru="Платиновый взгляд",
        reward_name_en="Platinum Eye",
        reward_preview={"color": "#E6F1FF", "bg": "#3D5675", "style": "chrome"},
    ),
    _ach(
        key="dirt_executioner",
        category="ranks",
        title_ru="Без пощады",
        title_en="No Mercy",
        description_ru="Отправь 3 объекта в ранг Dirt (ниже 6.00)",
        description_en="Send 3 items to the Dirt tier (below 6.00)",
        icon="skull",
        rarity="rare",
        target=3,
        reward_kxp=70,
        reward_type="badge_sticker",
        reward_id="badge_hazard_dirt",
        reward_name_ru="Штамп Dirt",
        reward_name_en="Dirt Stamp",
        reward_preview={"color": "#F2D8BE", "bg": "#36281B", "glyph": "alert", "shape": "diecut"},
    ),
    _ach(
        key="harsh_critic",
        category="ranks",
        title_ru="Строгий критик",
        title_en="Harsh Critic",
        description_ru="Держи средний балл не выше 12.00 минимум на 5 оценках",
        description_en="Maintain an average score at or below 12.00 across 5+ ratings",
        icon="gavel",
        rarity="epic",
        target=5,
        reward_kxp=115,
        reward_type="title",
        reward_id="title_harsh_judge",
        reward_name_ru="Суровый судья",
        reward_name_en="Harsh Judge",
        reward_preview={"color": "#FFFFFF", "bg": "#8D5E38", "style": "heavy"},
    ),
    _ach(
        key="full_tier_rainbow",
        category="ranks",
        title_ru="Вся палитра",
        title_en="Full Tier Palette",
        description_ru="Поставь хотя бы по одной оценке в каждом из 6 рангов",
        description_en="Award at least one rating in each of the 6 rank tiers",
        icon="palette",
        rarity="epic",
        target=6,
        reward_kxp=150,
        reward_type="banner_theme",
        reward_id="banner_six_tiers",
        reward_name_ru="Шесть рангов",
        reward_name_en="Six Tiers",
        reward_preview={"bg": "#0B1536", "accent": "#E6D370", "pattern": "tier_stripes"},
    ),
    # ------------------------------------------------------------------
    # 5. streaks (6)
    # ------------------------------------------------------------------
    _ach(
        key="streak_3",
        category="streaks",
        title_ru="Три дня подряд",
        title_en="Three-Day Roll",
        description_ru="Ставь оценки 3 дня подряд без перерыва",
        description_en="Submit ratings for 3 consecutive days",
        icon="zap",
        rarity="common",
        target=3,
        reward_kxp=30,
        reward_type="badge_sticker",
        reward_id="badge_spark_3",
        reward_name_ru="Искра 3x",
        reward_name_en="3x Spark",
        reward_preview={"color": "#32E05B", "bg": "#0B1536", "glyph": "zap", "shape": "pill"},
    ),
    _ach(
        key="streak_7",
        category="streaks",
        title_ru="Недельный ритм",
        title_en="Weekly Rhythm",
        description_ru="Держи серию оценок 7 дней подряд",
        description_en="Maintain a 7-day rating streak",
        icon="flame",
        rarity="rare",
        target=7,
        reward_kxp=75,
        reward_type="avatar_frame",
        reward_id="frame_flame_lime",
        reward_name_ru="Неоновый огонь",
        reward_name_en="Neon Flame",
        reward_preview={"color": "#32E05B", "secondary": "#FACC15", "style": "flame_ring"},
    ),
    _ach(
        key="streak_14",
        category="streaks",
        title_ru="Двухнедельный драйв",
        title_en="Two-Week Drive",
        description_ru="Продержи серию активности 14 дней подряд",
        description_en="Maintain a 14-day rating streak",
        icon="activity",
        rarity="epic",
        target=14,
        reward_kxp=130,
        reward_type="banner_theme",
        reward_id="banner_pulse_wave",
        reward_name_ru="Волна ритма",
        reward_name_en="Pulse Wave",
        reward_preview={"bg": "#0F34A3", "accent": "#32E05B", "pattern": "wave"},
    ),
    _ach(
        key="streak_30",
        category="streaks",
        title_ru="Железный месяц",
        title_en="Iron Month",
        description_ru="Не пропускай ни дня 30 дней подряд",
        description_en="Maintain a 30-day rating streak",
        icon="shield-check",
        rarity="legendary",
        target=30,
        reward_kxp=220,
        reward_type="title",
        reward_id="title_iron_critic",
        reward_name_ru="Железный марафонец",
        reward_name_en="Iron Marathoner",
        reward_preview={"color": "#0B1536", "bg": "#32E05B", "style": "streak"},
    ),
    _ach(
        key="season_regular",
        category="streaks",
        title_ru="Участник сезона",
        title_en="Season Regular",
        description_ru="Оставь 10 оценок в рамках одного сезона",
        description_en="Submit 10 ratings within a single season",
        icon="calendar",
        rarity="common",
        target=10,
        reward_kxp=50,
        reward_type="badge_sticker",
        reward_id="badge_season_pass",
        reward_name_ru="Сезонный пропуск",
        reward_name_en="Season Pass",
        reward_preview={"color": "#FACC15", "bg": "#0B1536", "glyph": "ticket", "shape": "diecut"},
    ),
    _ach(
        key="multi_season",
        category="streaks",
        title_ru="Сквозь сезоны",
        title_en="Across Seasons",
        description_ru="Отметься оценками минимум в 3 разных сезонах",
        description_en="Stay active across at least 3 different seasons",
        icon="clock",
        rarity="epic",
        target=3,
        reward_kxp=160,
        reward_type="avatar_frame",
        reward_id="frame_chrono_ring",
        reward_name_ru="Хроно-кольцо",
        reward_name_en="Chrono Ring",
        reward_preview={"color": "#C084FC", "secondary": "#38BDF8", "style": "chrono"},
    ),
    # ------------------------------------------------------------------
    # 6. social (6)
    # ------------------------------------------------------------------
    _ach(
        key="social_spark",
        category="social",
        title_ru="Голос комьюнити",
        title_en="Community Spark",
        description_ru="Собери 5 лайков на отзывы или 3 подписчиков",
        description_en="Receive 5 likes on your reviews or gain 3 followers",
        icon="heart",
        rarity="common",
        target=5,
        reward_kxp=45,
        reward_type="badge_sticker",
        reward_id="badge_megaphone",
        reward_name_ru="Мегафон",
        reward_name_en="Megaphone",
        reward_preview={"color": "#FB7185", "bg": "#0B1536", "glyph": "heart", "shape": "diecut"},
    ),
    _ach(
        key="liked_50",
        category="social",
        title_ru="Любимец публики",
        title_en="Crowd Favorite",
        description_ru="Получи 50 отметок «полезно» под своими отзывами",
        description_en="Receive 50 likes across your reviews",
        icon="thumbs-up",
        rarity="epic",
        target=50,
        reward_kxp=150,
        reward_type="avatar_frame",
        reward_id="frame_gold_foil",
        reward_name_ru="24K Фольга",
        reward_name_en="24K Foil",
        reward_preview={"color": "#E6D370", "secondary": "#0B1536", "style": "foil_gold"},
    ),
    _ach(
        key="follower_10",
        category="social",
        title_ru="Лидер мнений",
        title_en="Tastemaker Crew",
        description_ru="Собери 10 подписчиков на свой профиль",
        description_en="Reach 10 followers on your profile",
        icon="users",
        rarity="rare",
        target=10,
        reward_kxp=110,
        reward_type="title",
        reward_id="title_scene_voice",
        reward_name_ru="Голос сцены",
        reward_name_en="Scene Voice",
        reward_preview={"color": "#FFFFFF", "bg": "#1646CE", "style": "bold"},
    ),
    _ach(
        key="following_5",
        category="social",
        title_ru="В теме",
        title_en="Plugged In",
        description_ru="Подпишись на 5 авторов, чей вкус тебе интересен",
        description_en="Follow 5 critics whose taste you track",
        icon="user-plus",
        rarity="common",
        target=5,
        reward_kxp=25,
        reward_type="badge_sticker",
        reward_id="badge_radar_eye",
        reward_name_ru="На радаре",
        reward_name_en="On Radar",
        reward_preview={"color": "#38BDF8", "bg": "#0B1536", "glyph": "eye", "shape": "circle"},
    ),
    _ach(
        key="discussion_starter",
        category="social",
        title_ru="Участник дискуссий",
        title_en="Thread Regular",
        description_ru="Напиши 10 комментариев под чужими или своими отзывами",
        description_en="Post 10 comments in review discussions",
        icon="message-circle",
        rarity="common",
        target=10,
        reward_kxp=40,
        reward_type="banner_theme",
        reward_id="banner_chat_sticker",
        reward_name_ru="Стикер-чат",
        reward_name_en="Sticker Thread",
        reward_preview={"bg": "#1646CE", "accent": "#E6EEFF", "pattern": "bubbles"},
    ),
    _ach(
        key="tierlist_maker",
        category="social",
        title_ru="Мастер подборок",
        title_en="Tierlist Crafter",
        description_ru="Создай 3 подборки или тир-листа",
        description_en="Create 3 collections or tier lists",
        icon="list",
        rarity="rare",
        target=3,
        reward_kxp=70,
        reward_type="avatar_frame",
        reward_id="frame_tier_stack",
        reward_name_ru="Стек тиров",
        reward_name_en="Tier Stack",
        reward_preview={"color": "#FB923C", "secondary": "#0B1536", "style": "stacked"},
    ),
    # ------------------------------------------------------------------
    # 7. progression (6)
    # ------------------------------------------------------------------
    _ach(
        key="rank_scout",
        category="progression",
        title_ru="Ранг: Скаут",
        title_en="Rank: Scout",
        description_ru="Набери 250 KXP и перейди на уровень Скаут",
        description_en="Earn 250 KXP to reach Scout rank",
        icon="trending-up",
        rarity="common",
        target=250,
        reward_kxp=25,
        reward_type="badge_sticker",
        reward_id="badge_scout_pin",
        reward_name_ru="Значок скаута",
        reward_name_en="Scout Pin",
        reward_preview={"color": "#32E05B", "bg": "#0B1536", "glyph": "chevron-up", "shape": "diecut"},
    ),
    _ach(
        key="rank_digger",
        category="progression",
        title_ru="Ранг: Диггер",
        title_en="Rank: Digger",
        description_ru="Накопи 1 000 KXP и доберись до ранга Диггер",
        description_en="Earn 1,000 KXP to reach Digger rank",
        icon="disc",
        rarity="rare",
        target=1000,
        reward_kxp=60,
        reward_type="banner_theme",
        reward_id="banner_underground",
        reward_name_ru="Андеграунд",
        reward_name_en="Underground",
        reward_preview={"bg": "#18181B", "accent": "#32E05B", "pattern": "vinyl"},
    ),
    _ach(
        key="rank_critic",
        category="progression",
        title_ru="Ранг: Критик",
        title_en="Rank: Critic",
        description_ru="Набери 3 000 KXP и открой уровень Критик",
        description_en="Earn 3,000 KXP to reach Critic rank",
        icon="badge",
        rarity="rare",
        target=3000,
        reward_kxp=100,
        reward_type="avatar_frame",
        reward_id="frame_critic_seal",
        reward_name_ru="Печать критика",
        reward_name_en="Critic Seal",
        reward_preview={"color": "#38BDF8", "secondary": "#0B1536", "style": "wax_seal"},
    ),
    _ach(
        key="rank_tastemaker",
        category="progression",
        title_ru="Ранг: Тейстмейкер",
        title_en="Rank: Tastemaker",
        description_ru="Достигни отметки 8 000 KXP",
        description_en="Earn 8,000 KXP to reach Tastemaker rank",
        icon="star",
        rarity="epic",
        target=8000,
        reward_kxp=160,
        reward_type="title",
        reward_id="title_tastemaker_pro",
        reward_name_ru="Тейстмейкер",
        reward_name_en="Tastemaker",
        reward_preview={"color": "#0B1536", "bg": "#38BDF8", "style": "neon_tag"},
    ),
    _ach(
        key="rank_legend",
        category="progression",
        title_ru="Легенда Kockers",
        title_en="Kocker Legend",
        description_ru="Собери 20 000 KXP и впиши имя в легенды",
        description_en="Earn 20,000 KXP to become a Kocker Legend",
        icon="crown",
        rarity="legendary",
        target=20000,
        reward_kxp=250,
        reward_type="avatar_frame",
        reward_id="frame_kocker_crown",
        reward_name_ru="Корона легенды",
        reward_name_en="Legend Crown",
        reward_preview={"color": "#FACC15", "secondary": "#38BDF8", "style": "legend_crown"},
    ),
    _ach(
        key="trophy_collector",
        category="progression",
        title_ru="Охотник за трофеями",
        title_en="Trophy Collector",
        description_ru="Заработай первый сезонный трофей",
        description_en="Earn your first seasonal trophy",
        icon="trophy",
        rarity="epic",
        target=1,
        reward_kxp=140,
        reward_type="banner_theme",
        reward_id="banner_trophy_hall",
        reward_name_ru="Зал трофеев",
        reward_name_en="Trophy Hall",
        reward_preview={"bg": "#2B1E08", "accent": "#FACC15", "pattern": "trophy"},
    ),
    # ------------------------------------------------------------------
    # 8. secret (5)
    # ------------------------------------------------------------------
    _ach(
        key="year_wrapped_viewer",
        category="secret",
        title_ru="Итоги года",
        title_en="Wrapped Explorer",
        description_ru="Открой свой выпуск Kockers Yearly Wrapped",
        description_en="Open your Kockers Yearly Wrapped recap",
        icon="sparkles",
        rarity="rare",
        target=1,
        reward_kxp=50,
        reward_type="banner_theme",
        reward_id="banner_wrapped_foil",
        reward_name_ru="Годовой выпуск",
        reward_name_en="Yearly Foil",
        reward_preview={"bg": "#0B1536", "accent": "#32E05B", "pattern": "wrapped_holo"},
    ),
    _ach(
        key="night_owl",
        category="secret",
        title_ru="Ночной дозор",
        title_en="Night Owl",
        description_ru="Выставь 3 оценки глубокой ночью (00:00–04:59 UTC)",
        description_en="Submit 3 ratings late at night (00:00–04:59 UTC)",
        icon="moon",
        rarity="rare",
        target=3,
        reward_kxp=60,
        reward_type="avatar_frame",
        reward_id="frame_midnight_neon",
        reward_name_ru="Полуночный неон",
        reward_name_en="Midnight Neon",
        reward_preview={"color": "#818CF8", "secondary": "#0B1536", "style": "midnight"},
    ),
    _ach(
        key="penalty_hammer",
        category="secret",
        title_ru="Штрафной молот",
        title_en="Penalty Hammer",
        description_ru="Выпиши штраф по системе v2.3 минимум в 3 оценках",
        description_en="Trigger the v2.3 penalty rule in at least 3 ratings",
        icon="hammer",
        rarity="rare",
        target=3,
        reward_kxp=65,
        reward_type="title",
        reward_id="title_executioner",
        reward_name_ru="Палач хайпа",
        reward_name_en="Hype Executioner",
        reward_preview={"color": "#FFFFFF", "bg": "#B91C1C", "style": "hazard"},
    ),
    _ach(
        key="favorites_hoarder",
        category="secret",
        title_ru="Коллекционер закладок",
        title_en="Bookmark Hoarder",
        description_ru="Добавь в избранное 15 разных объектов",
        description_en="Save 15 different items to your favorites",
        icon="bookmark",
        rarity="common",
        target=15,
        reward_kxp=40,
        reward_type="badge_sticker",
        reward_id="badge_vault_star",
        reward_name_ru="Звезда в закладках",
        reward_name_en="Starred Vault",
        reward_preview={"color": "#FACC15", "bg": "#0B1536", "glyph": "bookmark", "shape": "diecut"},
    ),
    _ach(
        key="taste_contrast",
        category="secret",
        title_ru="Между небом и землёй",
        title_en="Heaven and Dirt",
        description_ru="Поставь в каталоге хотя бы один Diamond (23.00+) и один Dirt (<6.00)",
        description_en="Award both a Diamond (23.00+) and a Dirt (<6.00) rating",
        icon="contrast",
        rarity="epic",
        target=2,
        reward_kxp=90,
        reward_type="title",
        reward_id="title_polar_judge",
        reward_name_ru="Полярный судья",
        reward_name_en="Polar Judge",
        reward_preview={"color": "#0B1536", "bg": "#D6EFEF", "style": "split"},
    ),
)

ACHIEVEMENTS_BY_KEY: dict[str, dict[str, Any]] = {
    a["key"]: a for a in ACHIEVEMENTS_CATALOG
}

assert len(ACHIEVEMENTS_CATALOG) == 52, "Achievements catalog must contain exactly 52 items"
assert len(ACHIEVEMENTS_BY_KEY) == 52, "Duplicate achievement keys detected"
assert len({a["reward_id"] for a in ACHIEVEMENTS_CATALOG}) == 52, "Duplicate reward_ids detected"


def _reward_payload(ach: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": ach["reward_type"],
        "id": ach["reward_id"],
        "name_ru": ach["reward_name_ru"],
        "name_en": ach["reward_name_en"],
        "preview": ach["reward_preview"],
    }


def _collect_metrics(db: Session, user: User) -> dict[str, Any]:
    ratings = db.scalars(
        select(Rating)
        .where(Rating.user_id == user.id, Rating.is_hidden.is_(False))
        .options(
            joinedload(Rating.item)
            .joinedload(Item.subcategory)
            .joinedload(Subcategory.category)
        )
    ).unique().all()

    ratings_count = len(ratings)
    quality_reviews_count = 0
    max_review_len = 0
    markdown_reviews_count = 0
    diamond_count = 0
    platinum_plus_count = 0
    perfect_25_count = 0
    dirt_count = 0
    night_owl_count = 0
    penalty_count = 0
    seen_tiers: set[str] = set()
    rated_cat_ids: set[str] = set()
    rated_subcat_ids: set[str] = set()

    total_score = 0.0
    for r in ratings:
        score = float(r.result)
        total_score += score
        tier = get_rank_icon(score)
        seen_tiers.add(tier)
        if score >= 23.0:
            diamond_count += 1
        if score >= 19.5:
            platinum_plus_count += 1
        if score >= 25.0:
            perfect_25_count += 1
        if score < 6.0:
            dirt_count += 1
        if float(getattr(r, "penalty", 0.0) or 0.0) > 0.0:
            penalty_count += 1

        text = (r.description or "").strip()
        text_len = len(text)
        if text_len > max_review_len:
            max_review_len = text_len
        if text_len >= 40:
            quality_reviews_count += 1
        if text and _MARKDOWN_RE.search(text):
            markdown_reviews_count += 1

        if r.created_at is not None:
            dt_utc = (
                r.created_at.replace(tzinfo=timezone.utc)
                if r.created_at.tzinfo is None
                else r.created_at.astimezone(timezone.utc)
            )
            if dt_utc.hour < 5:
                night_owl_count += 1

        if r.item is not None:
            rated_subcat_ids.add(r.item.subcategory_id)
            if r.item.subcategory is not None:
                rated_cat_ids.add(r.item.subcategory.category_id)

    avg_score = (total_score / ratings_count) if ratings_count else 0.0

    total_approved_cats = (
        db.scalar(
            select(func.count(Category.id)).where(
                Category.status == "approved", Category.is_hidden.is_(False)
            )
        )
        or 0
    )
    created_items_count = (
        db.scalar(
            select(func.count(Item.id)).where(
                Item.created_by == user.id, Item.is_hidden.is_(False)
            )
        )
        or 0
    )
    created_cats_count = (
        db.scalar(
            select(func.count(Category.id)).where(
                Category.created_by == user.id, Category.is_hidden.is_(False)
            )
        )
        or 0
    )
    created_subcats_count = (
        db.scalar(
            select(func.count(Subcategory.id)).where(
                Subcategory.created_by == user.id, Subcategory.is_hidden.is_(False)
            )
        )
        or 0
    )
    collections_count = (
        db.scalar(select(func.count(Collection.id)).where(Collection.user_id == user.id))
        or 0
    )
    public_collections_count = (
        db.scalar(
            select(func.count(Collection.id)).where(
                Collection.user_id == user.id, Collection.is_public.is_(True)
            )
        )
        or 0
    )
    favorites_count = (
        db.scalar(select(func.count(Favorite.id)).where(Favorite.user_id == user.id))
        or 0
    )
    comments_count = (
        db.scalar(
            select(func.count(RatingComment.id)).where(
                RatingComment.user_id == user.id, RatingComment.is_hidden.is_(False)
            )
        )
        or 0
    )
    likes_received = (
        db.scalar(
            select(func.count(RatingReaction.id))
            .join(Rating, RatingReaction.rating_id == Rating.id)
            .where(
                Rating.user_id == user.id,
                RatingReaction.user_id != user.id,
                RatingReaction.value == 1,
            )
        )
        or 0
    )
    followers_count = (
        db.scalar(select(func.count(Follow.id)).where(Follow.following_id == user.id))
        or 0
    )
    following_count = (
        db.scalar(select(func.count(Follow.id)).where(Follow.follower_id == user.id))
        or 0
    )
    edits_count = (
        db.scalar(
            select(func.count(RatingHistory.id)).where(RatingHistory.user_id == user.id)
        )
        or 0
    )
    pioneer_count = (
        db.scalar(
            select(func.count(KxpLedger.id)).where(
                KxpLedger.user_id == user.id, KxpLedger.action == "pioneer"
            )
        )
        or 0
    )
    trophies_count = (
        db.scalar(
            select(func.count(SeasonTrophy.id)).where(SeasonTrophy.user_id == user.id)
        )
        or 0
    )
    season_rows = db.scalars(
        select(UserSeasonStats).where(UserSeasonStats.user_id == user.id)
    ).all()
    max_season_ratings = max((int(s.ratings_count or 0) for s in season_rows), default=0)
    active_seasons_count = sum(1 for s in season_rows if int(s.ratings_count or 0) > 0)

    return {
        "ratings_count": ratings_count,
        "quality_reviews_count": quality_reviews_count,
        "max_review_len": max_review_len,
        "markdown_reviews_count": markdown_reviews_count,
        "diamond_count": diamond_count,
        "platinum_plus_count": platinum_plus_count,
        "perfect_25_count": perfect_25_count,
        "dirt_count": dirt_count,
        "night_owl_count": night_owl_count,
        "penalty_count": penalty_count,
        "seen_tiers": seen_tiers,
        "rated_cat_ids": rated_cat_ids,
        "rated_subcat_ids": rated_subcat_ids,
        "avg_score": avg_score,
        "total_approved_cats": int(total_approved_cats),
        "created_items_count": int(created_items_count),
        "created_cats_count": int(created_cats_count),
        "created_subcats_count": int(created_subcats_count),
        "collections_count": int(collections_count),
        "public_collections_count": int(public_collections_count),
        "favorites_count": int(favorites_count),
        "comments_count": int(comments_count),
        "likes_received": int(likes_received),
        "followers_count": int(followers_count),
        "following_count": int(following_count),
        "edits_count": int(edits_count),
        "pioneer_count": int(pioneer_count),
        "trophies_count": int(trophies_count),
        "max_season_ratings": max_season_ratings,
        "active_seasons_count": active_seasons_count,
        "longest_streak": int(user.longest_streak or 0),
    }


def _evaluate_achievement(
    ach: dict[str, Any], metrics: dict[str, Any], total_kxp: int, already_unlocked: bool
) -> tuple[bool, int, int]:
    """Return `(unlocked, progress, target)` for a single achievement."""
    key = ach["key"]
    target = int(ach["target"])

    if key == "first_rating":
        prog = min(metrics["ratings_count"], 1)
        return metrics["ratings_count"] >= 1, prog, 1
    if key == "ratings_5":
        prog = min(metrics["ratings_count"], 5)
        return metrics["ratings_count"] >= 5, prog, 5
    if key == "ratings_10":
        prog = min(metrics["ratings_count"], 10)
        return metrics["ratings_count"] >= 10, prog, 10
    if key == "veteran":
        prog = min(metrics["ratings_count"], 25)
        return metrics["ratings_count"] >= 25, prog, 25
    if key == "ratings_50":
        prog = min(metrics["ratings_count"], 50)
        return metrics["ratings_count"] >= 50, prog, 50
    if key == "ratings_100":
        prog = min(metrics["ratings_count"], 100)
        return metrics["ratings_count"] >= 100, prog, 100
    if key == "ratings_250":
        prog = min(metrics["ratings_count"], 250)
        return metrics["ratings_count"] >= 250, prog, 250
    if key == "edited_verdict":
        prog = min(metrics["edits_count"], 1)
        return metrics["edits_count"] >= 1, prog, 1

    if key == "first_review":
        prog = min(metrics["quality_reviews_count"], 1)
        return metrics["quality_reviews_count"] >= 1, prog, 1
    if key == "reviews_5":
        prog = min(metrics["quality_reviews_count"], 5)
        return metrics["quality_reviews_count"] >= 5, prog, 5
    if key == "ten_reviews":
        prog = min(metrics["quality_reviews_count"], 10)
        return metrics["quality_reviews_count"] >= 10, prog, 10
    if key == "reviews_25":
        prog = min(metrics["quality_reviews_count"], 25)
        return metrics["quality_reviews_count"] >= 25, prog, 25
    if key == "reviews_50":
        prog = min(metrics["quality_reviews_count"], 50)
        return metrics["quality_reviews_count"] >= 50, prog, 50
    if key == "longform_essay":
        prog = min(metrics["max_review_len"], 500)
        return metrics["max_review_len"] >= 500, prog, 500
    if key == "markdown_stylist":
        prog = min(metrics["markdown_reviews_count"], 3)
        return metrics["markdown_reviews_count"] >= 3, prog, 3

    if key == "first_item":
        prog = min(metrics["created_items_count"], 1)
        return metrics["created_items_count"] >= 1, prog, 1
    if key == "curator":
        ok = metrics["created_items_count"] >= 3 or metrics["public_collections_count"] >= 1
        prog = 3 if metrics["public_collections_count"] >= 1 else min(metrics["created_items_count"], 3)
        return ok, prog, 3
    if key == "catalog_10":
        prog = min(metrics["created_items_count"], 10)
        return metrics["created_items_count"] >= 10, prog, 10
    if key == "pioneer_3":
        prog = min(metrics["pioneer_count"], 3)
        return metrics["pioneer_count"] >= 3, prog, 3
    if key == "all_categories":
        dyn_target = max(metrics["total_approved_cats"], 1)
        ok = metrics["total_approved_cats"] > 0 and len(metrics["rated_cat_ids"]) >= metrics["total_approved_cats"]
        return ok, min(len(metrics["rated_cat_ids"]), dyn_target), dyn_target
    if key == "genre_explorer":
        prog = min(len(metrics["rated_subcat_ids"]), 10)
        return len(metrics["rated_subcat_ids"]) >= 10, prog, 10
    if key == "category_architect":
        ok = metrics["created_cats_count"] >= 1 or metrics["created_subcats_count"] >= 2
        prog = 1 if ok else 0
        return ok, prog, 1

    if key == "diamond_hunter":
        prog = min(metrics["diamond_count"], 1)
        return metrics["diamond_count"] >= 1, prog, 1
    if key == "diamond_5":
        prog = min(metrics["diamond_count"], 5)
        return metrics["diamond_count"] >= 5, prog, 5
    if key == "perfect_25":
        prog = min(metrics["perfect_25_count"], 1)
        return metrics["perfect_25_count"] >= 1, prog, 1
    if key == "platinum_club":
        prog = min(metrics["platinum_plus_count"], 5)
        return metrics["platinum_plus_count"] >= 5, prog, 5
    if key == "dirt_executioner":
        prog = min(metrics["dirt_count"], 3)
        return metrics["dirt_count"] >= 3, prog, 3
    if key == "harsh_critic":
        ok = metrics["ratings_count"] >= 5 and metrics["avg_score"] <= 12.0
        prog = min(metrics["ratings_count"], 5) if (metrics["ratings_count"] > 0 and metrics["avg_score"] <= 12.0) else 0
        return ok, prog, 5
    if key == "full_tier_rainbow":
        prog = len(metrics["seen_tiers"])
        return prog >= 6, min(prog, 6), 6

    if key == "streak_3":
        prog = min(metrics["longest_streak"], 3)
        return metrics["longest_streak"] >= 3, prog, 3
    if key == "streak_7":
        prog = min(metrics["longest_streak"], 7)
        return metrics["longest_streak"] >= 7, prog, 7
    if key == "streak_14":
        prog = min(metrics["longest_streak"], 14)
        return metrics["longest_streak"] >= 14, prog, 14
    if key == "streak_30":
        prog = min(metrics["longest_streak"], 30)
        return metrics["longest_streak"] >= 30, prog, 30
    if key == "season_regular":
        prog = min(metrics["max_season_ratings"], 10)
        return metrics["max_season_ratings"] >= 10, prog, 10
    if key == "multi_season":
        prog = min(metrics["active_seasons_count"], 3)
        return metrics["active_seasons_count"] >= 3, prog, 3

    if key == "social_spark":
        ok = metrics["likes_received"] >= 5 or metrics["followers_count"] >= 3
        prog = 5 if ok else max(min(metrics["likes_received"], 5), min(metrics["followers_count"], 3))
        return ok, prog, 5
    if key == "liked_50":
        prog = min(metrics["likes_received"], 50)
        return metrics["likes_received"] >= 50, prog, 50
    if key == "follower_10":
        prog = min(metrics["followers_count"], 10)
        return metrics["followers_count"] >= 10, prog, 10
    if key == "following_5":
        prog = min(metrics["following_count"], 5)
        return metrics["following_count"] >= 5, prog, 5
    if key == "discussion_starter":
        prog = min(metrics["comments_count"], 10)
        return metrics["comments_count"] >= 10, prog, 10
    if key == "tierlist_maker":
        prog = min(metrics["collections_count"], 3)
        return metrics["collections_count"] >= 3, prog, 3

    if key == "rank_scout":
        return total_kxp >= 250, min(total_kxp, 250), 250
    if key == "rank_digger":
        return total_kxp >= 1000, min(total_kxp, 1000), 1000
    if key == "rank_critic":
        return total_kxp >= 3000, min(total_kxp, 3000), 3000
    if key == "rank_tastemaker":
        return total_kxp >= 8000, min(total_kxp, 8000), 8000
    if key == "rank_legend":
        return total_kxp >= 20000, min(total_kxp, 20000), 20000
    if key == "trophy_collector":
        prog = min(metrics["trophies_count"], 1)
        return metrics["trophies_count"] >= 1, prog, 1

    if key == "year_wrapped_viewer":
        return already_unlocked, (1 if already_unlocked else 0), 1
    if key == "night_owl":
        prog = min(metrics["night_owl_count"], 3)
        return metrics["night_owl_count"] >= 3, prog, 3
    if key == "penalty_hammer":
        prog = min(metrics["penalty_count"], 3)
        return metrics["penalty_count"] >= 3, prog, 3
    if key == "favorites_hoarder":
        prog = min(metrics["favorites_count"], 15)
        return metrics["favorites_count"] >= 15, prog, 15
    if key == "taste_contrast":
        parts = (1 if metrics["diamond_count"] >= 1 else 0) + (1 if metrics["dirt_count"] >= 1 else 0)
        return parts >= 2, parts, 2

    return False, 0, target


def sync_user_achievements(db: Session, user: User) -> list[dict[str, Any]]:
    """Evaluate all 52 achievements, persist newly unlocked rows, grant KXP, and return full list."""
    from app.services.progression import award_kxp

    existing_rows = db.scalars(
        select(UserAchievement).where(UserAchievement.user_id == user.id)
    ).all()
    unlocked_map: dict[str, UserAchievement] = {
        row.achievement_key: row for row in existing_rows
    }

    metrics = _collect_metrics(db, user)

    # Evaluate non-progression achievements first so earned reward KXP counts toward rank milestones
    ordered_catalog = sorted(
        ACHIEVEMENTS_CATALOG,
        key=lambda a: (1 if a["category"] == "progression" else 0),
    )

    evaluated: dict[str, dict[str, Any]] = {}
    for ach in ordered_catalog:
        key = ach["key"]
        existing_row = unlocked_map.get(key)
        already = existing_row is not None
        is_unlocked, progress, target = _evaluate_achievement(
            ach, metrics, int(user.total_kxp or 0), already
        )
        if already:
            is_unlocked = True
            progress = target

        if is_unlocked and existing_row is None:
            new_row = UserAchievement(
                user_id=user.id,
                achievement_key=key,
                unlocked_at=datetime.now(timezone.utc),
                reward_claimed=True,
            )
            db.add(new_row)
            db.flush()
            unlocked_map[key] = new_row
            existing_row = new_row
            award_kxp(
                db,
                user,
                action="achievement",
                base_amount=int(ach["reward_kxp"]),
                ref_type="achievement",
                ref_id=key,
                multiplier=1.0,
                unique_ref=True,
            )

        evaluated[key] = {
            "key": key,
            "category": ach["category"],
            "title": ach["title_ru"],
            "title_ru": ach["title_ru"],
            "title_en": ach["title_en"],
            "description": ach["description_ru"],
            "description_ru": ach["description_ru"],
            "description_en": ach["description_en"],
            "icon": ach["icon"],
            "rarity": ach["rarity"],
            "is_secret": ach["category"] == "secret",
            "unlocked": is_unlocked,
            "unlocked_at": existing_row.unlocked_at if existing_row else None,
            "progress": progress,
            "target": target,
            "reward_kxp": ach["reward_kxp"],
            "reward": _reward_payload(ach),
        }

    return [evaluated[ach["key"]] for ach in ACHIEVEMENTS_CATALOG]


def unlock_special_achievement(
    db: Session, user: User, achievement_key: str
) -> bool:
    """Unlock an event-based achievement (e.g., `year_wrapped_viewer`) if not yet unlocked."""
    ach = ACHIEVEMENTS_BY_KEY.get(achievement_key)
    if ach is None:
        return False
    existing = db.scalar(
        select(UserAchievement).where(
            UserAchievement.user_id == user.id,
            UserAchievement.achievement_key == achievement_key,
        )
    )
    if existing is not None:
        return False

    from app.services.progression import award_kxp

    db.add(
        UserAchievement(
            user_id=user.id,
            achievement_key=achievement_key,
            unlocked_at=datetime.now(timezone.utc),
            reward_claimed=True,
        )
    )
    db.flush()
    award_kxp(
        db,
        user,
        action="achievement",
        base_amount=int(ach["reward_kxp"]),
        ref_type="achievement",
        ref_id=achievement_key,
        multiplier=1.0,
        unique_ref=True,
    )
    return True


def get_user_unlocked_rewards(db: Session, user: User) -> dict[str, list[dict[str, Any]]]:
    """Return grouped inventory of unlocked customization rewards plus default options."""
    unlocked_keys = set(
        db.scalars(
            select(UserAchievement.achievement_key).where(
                UserAchievement.user_id == user.id
            )
        ).all()
    )

    avatar_frames: list[dict[str, Any]] = [
        {
            "id": "none",
            "name_ru": "Без рамки",
            "name_en": "No Frame",
            "is_default": True,
            "achievement_key": None,
            "preview": {"color": "transparent", "secondary": "transparent", "style": "none"},
        }
    ]
    titles: list[dict[str, Any]] = [
        {
            "id": None,
            "name_ru": "Без титула",
            "name_en": "No Title",
            "is_default": True,
            "achievement_key": None,
            "preview": {"color": "inherit", "bg": "transparent", "style": "none"},
        }
    ]
    banner_themes: list[dict[str, Any]] = [
        {
            "id": "default",
            "name_ru": "Базовая тема",
            "name_en": "Default Theme",
            "is_default": True,
            "achievement_key": None,
            "preview": {"bg": "#0B1536", "accent": "#32E05B", "pattern": "default"},
        }
    ]
    badge_stickers: list[dict[str, Any]] = []

    for ach in ACHIEVEMENTS_CATALOG:
        if ach["key"] not in unlocked_keys:
            continue
        item = {
            "id": ach["reward_id"],
            "name_ru": ach["reward_name_ru"],
            "name_en": ach["reward_name_en"],
            "is_default": False,
            "achievement_key": ach["key"],
            "rarity": ach["rarity"],
            "preview": ach["reward_preview"],
        }
        rtype = ach["reward_type"]
        if rtype == "avatar_frame":
            avatar_frames.append(item)
        elif rtype == "title":
            titles.append(item)
        elif rtype == "banner_theme":
            banner_themes.append(item)
        elif rtype == "badge_sticker":
            badge_stickers.append(item)

    return {
        "avatar_frames": avatar_frames,
        "titles": titles,
        "banner_themes": banner_themes,
        "badge_stickers": badge_stickers,
    }
