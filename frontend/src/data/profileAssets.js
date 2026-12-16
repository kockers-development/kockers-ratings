import {
  Award,
  Bookmark,
  CalendarCheck,
  Compass,
  Crown,
  Flame,
  Gem,
  Heart,
  Layers,
  MessageSquare,
  Moon,
  Palette,
  PenTool,
  Scale,
  Shield,
  Sparkles,
  Star,
  Swords,
  Target,
  Trophy,
  Zap,
} from 'lucide-vue-next';

export const USER_RANKS = [
  { key: 'ROOKIE', minKxp: 0, labelRu: 'Новичок', labelEn: 'Rookie', color: '#8FA2C7', text: '#0B1536' },
  { key: 'SCOUT', minKxp: 250, labelRu: 'Скаут', labelEn: 'Scout', color: '#32E05B', text: '#0B1536' },
  { key: 'DIGGER', minKxp: 1000, labelRu: 'Диггер', labelEn: 'Digger', color: '#4EA8FF', text: '#0B1536' },
  { key: 'CRITIC', minKxp: 3000, labelRu: 'Критик', labelEn: 'Critic', color: '#A370FF', text: '#FFFFFF' },
  { key: 'TASTEMAKER', minKxp: 8000, labelRu: 'Тейстмейкер', labelEn: 'Tastemaker', color: '#FF4D8D', text: '#FFFFFF' },
  { key: 'KOCKER LEGEND', minKxp: 20000, labelRu: 'Легенда Kockers', labelEn: 'Kocker Legend', color: '#72F2EB', text: '#0B1536' },
];

export function getUserRankInfo(totalKxp = 0, serverRank = null) {
  const kxp = Math.max(0, Number(serverRank?.kxp ?? totalKxp) || 0);
  const rankKey = typeof serverRank === 'string' ? serverRank : serverRank?.key;

  let idx = 0;
  for (let i = 0; i < USER_RANKS.length; i += 1) {
    if (kxp >= USER_RANKS[i].minKxp) idx = i;
  }
  if (rankKey) {
    const foundIdx = USER_RANKS.findIndex(
      (r) => r.key.toLowerCase() === String(rankKey).toLowerCase()
    );
    if (foundIdx >= 0) idx = foundIdx;
  }

  const current = USER_RANKS[idx];
  const next = USER_RANKS[idx + 1] || null;
  const serverNextKxp = serverRank && typeof serverRank === 'object' ? serverRank.next_rank_kxp : undefined;
  const nextThreshold = serverNextKxp !== undefined ? serverNextKxp : (next ? next.minKxp : null);

  let percent = 100;
  let needed = 0;
  if (nextThreshold !== null && nextThreshold !== undefined) {
    const span = Math.max(1, nextThreshold - current.minKxp);
    const gained = Math.max(0, kxp - current.minKxp);
    percent = serverRank?.progress_pct !== undefined
      ? Math.min(100, Math.max(4, Math.round(Number(serverRank.progress_pct))))
      : Math.min(100, Math.max(4, Math.round((gained / span) * 100)));
    needed = Math.max(0, nextThreshold - kxp);
  }

  return { current, next, kxp, percent, needed };
}

/* ============================================================
   PROFILE BANNER THEMES (default + all 12 backend unlockables)
   ============================================================ */
export const PROFILE_BANNER_THEMES = [
  {
    id: 'default',
    nameRu: 'Зин-классика',
    nameEn: 'Zine Classic',
    descRu: 'Меняется вместе со скином карточки',
    descEn: 'Follows your active card foil skin',
    isFree: true,
    isDark: null,
    style: null,
    previewBg: 'linear-gradient(135deg, #D6EFEF 0%, #32E05B 100%)',
  },
  {
    id: 'banner_zine_grid',
    nameRu: 'Зин-сетка',
    nameEn: 'Zine Grid',
    descRu: 'Чертёжная сетка с лаймовым акцентом',
    descEn: 'Blueprint halftone grid with acid lime glow',
    isFree: false,
    requiredAchievement: 'veteran',
    isDark: true,
    style: {
      backgroundImage:
        'linear-gradient(rgba(50,224,91,0.14) 1px, transparent 1px), linear-gradient(90deg, rgba(50,224,91,0.14) 1px, transparent 1px), linear-gradient(135deg, #0B1536 0%, #162E6E 100%)',
      backgroundSize: '22px 22px, 22px 22px, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #0B1536 0%, #32E05B 100%)',
  },
  {
    id: 'banner_obsidian_vault',
    nameRu: 'Обсидиановый архив',
    nameEn: 'Obsidian Vault',
    descRu: 'Матовый уголь и золотые частицы',
    descEn: 'Matte obsidian vault with 24K dust',
    isFree: false,
    requiredAchievement: 'ratings_250',
    isDark: true,
    style: {
      backgroundImage:
        'radial-gradient(rgba(244,211,94,0.35) 1.2px, transparent 1.2px), linear-gradient(145deg, #0C0E14 0%, #1F1B12 58%, #36290C 100%)',
      backgroundSize: '20px 20px, 100% 100%',
    },
    previewBg: 'linear-gradient(145deg, #0C0E14 0%, #D4A72C 100%)',
  },
  {
    id: 'banner_editorial_press',
    nameRu: 'Редакционный пресс',
    nameEn: 'Editorial Press',
    descRu: 'Карминово-кобальтовый печатный тираж',
    descEn: 'Crimson-cobalt editorial print edition',
    isFree: false,
    requiredAchievement: 'reviews_25',
    isDark: true,
    style: {
      backgroundImage:
        'radial-gradient(rgba(255,255,255,0.16) 1.2px, transparent 1.2px), linear-gradient(135deg, #4B0F2B 0%, #B81D58 50%, #1646CE 100%)',
      backgroundSize: '14px 14px, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #B81D58 0%, #1646CE 100%)',
  },
  {
    id: 'banner_mono_type',
    nameRu: 'Моноширинный лист',
    nameEn: 'Mono Sheet',
    descRu: 'Архивный растр с контрастными линиями',
    descEn: 'Archival mono paper with crisp register marks',
    isFree: false,
    requiredAchievement: 'markdown_stylist',
    isDark: false,
    style: {
      backgroundImage:
        'repeating-linear-gradient(0deg, rgba(11,21,54,0.06) 0 1px, transparent 1px 20px), linear-gradient(135deg, #F3F6FF 0%, #DBE4F3 100%)',
      backgroundSize: 'auto, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #F3F6FF 0%, #94A3B8 100%)',
  },
  {
    id: 'banner_spectrum_split',
    nameRu: 'Спектр сцен',
    nameEn: 'Spectrum Split',
    descRu: 'Хвойно-бирюзовый градиент всех тем',
    descEn: 'Emerald-cyan spectrum across all categories',
    isFree: false,
    requiredAchievement: 'all_categories',
    isDark: true,
    style: {
      backgroundImage:
        'radial-gradient(rgba(50,224,91,0.28) 1.3px, transparent 1.3px), linear-gradient(135deg, #062118 0%, #0E4D45 50%, #1646CE 100%)',
      backgroundSize: '14px 14px, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #0E4D45 0%, #1646CE 100%)',
  },
  {
    id: 'banner_chrome_mirror',
    nameRu: 'Жидкий хром',
    nameEn: 'Liquid Chrome',
    descRu: 'Призматический перелив высшей пробы',
    descEn: 'Prismatic chrome sheen for top scores',
    isFree: false,
    requiredAchievement: 'perfect_25',
    isDark: false,
    style: {
      backgroundImage:
        'radial-gradient(rgba(255,255,255,0.75) 1px, transparent 1.2px), linear-gradient(135deg, #BDFBF7 0%, #B9CEFF 50%, #EAC8FF 100%)',
      backgroundSize: '24px 24px, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #BDFBF7 0%, #EAC8FF 100%)',
  },
  {
    id: 'banner_six_tiers',
    nameRu: 'Шесть рангов',
    nameEn: 'Six Tiers',
    descRu: 'Спектр от Грязи до Алмаза в одном фоне',
    descEn: 'Full six-tier palette gradient',
    isFree: false,
    requiredAchievement: 'full_tier_rainbow',
    isDark: true,
    style: {
      backgroundImage:
        'linear-gradient(125deg, #36281B 0%, #8D5E38 22%, #3D5675 50%, #1646CE 75%, #241C47 100%)',
    },
    previewBg: 'linear-gradient(125deg, #8D5E38 0%, #E6D370 50%, #72F2EB 100%)',
  },
  {
    id: 'banner_pulse_wave',
    nameRu: 'Волна ритма',
    nameEn: 'Pulse Wave',
    descRu: 'Диагональные полосы закатного микстейпа',
    descEn: 'Sunset diagonal cassette stripes',
    isFree: false,
    requiredAchievement: 'streak_14',
    isDark: true,
    style: {
      backgroundImage:
        'repeating-linear-gradient(-25deg, rgba(255,255,255,0.06) 0 8px, transparent 8px 18px), linear-gradient(135deg, #321325 0%, #8A2342 46%, #E86A33 100%)',
    },
    previewBg: 'linear-gradient(135deg, #8A2342 0%, #E86A33 100%)',
  },
  {
    id: 'banner_chat_sticker',
    nameRu: 'Стикер-чат',
    nameEn: 'Sticker Chat',
    descRu: 'Кобальтовый постер с неоновыми искрами',
    descEn: 'Cobalt poster with neon discussion sparks',
    isFree: false,
    requiredAchievement: 'discussion_starter',
    isDark: true,
    style: {
      backgroundImage:
        'radial-gradient(rgba(255,77,141,0.28) 1.5px, transparent 1.5px), linear-gradient(135deg, #1646CE 0%, #09133B 100%)',
      backgroundSize: '16px 16px, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #1646CE 0%, #FF4D8D 100%)',
  },
  {
    id: 'banner_underground',
    nameRu: 'Андеграунд',
    nameEn: 'Underground',
    descRu: 'Тёмный бетон и уличный неон',
    descEn: 'Concrete midnight with neon accent dots',
    isFree: false,
    requiredAchievement: 'rank_digger',
    isDark: true,
    style: {
      backgroundImage:
        'linear-gradient(rgba(56,242,255,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(255,77,141,0.14) 1px, transparent 1px), linear-gradient(140deg, #090D24 0%, #191347 52%, #0E2B3E 100%)',
      backgroundSize: '26px 26px, 26px 26px, 100% 100%',
    },
    previewBg: 'linear-gradient(140deg, #090D24 0%, #FF4D8D 60%, #38F2FF 100%)',
  },
  {
    id: 'banner_trophy_hall',
    nameRu: 'Зал трофеев',
    nameEn: 'Trophy Hall',
    descRu: 'Тёплое золото подиума и софиты',
    descEn: 'Champion gold hall backdrop',
    isFree: false,
    requiredAchievement: 'trophy_collector',
    isDark: true,
    style: {
      backgroundImage:
        'radial-gradient(rgba(255,228,122,0.34) 1.3px, transparent 1.3px), linear-gradient(135deg, #1E1608 0%, #4A340B 55%, #78530E 100%)',
      backgroundSize: '18px 18px, 100% 100%',
    },
    previewBg: 'linear-gradient(135deg, #1E1608 0%, #F4D35E 100%)',
  },
  {
    id: 'banner_wrapped_foil',
    nameRu: 'Годовой выпуск',
    nameEn: 'Wrapped Foil',
    descRu: 'Праздничный голографический фольгированный лист',
    descEn: 'Annual holographic Wrapped foil',
    isFree: false,
    requiredAchievement: 'year_wrapped_viewer',
    isDark: true,
    style: {
      backgroundImage:
        'radial-gradient(rgba(255,255,255,0.45) 1px, transparent 1.2px), radial-gradient(rgba(164,251,244,0.35) 1.2px, transparent 1.4px), linear-gradient(140deg, #070B1E 0%, #241954 52%, #0E3B4C 100%)',
      backgroundSize: '30px 30px, 42px 42px, 100% 100%',
    },
    previewBg: 'linear-gradient(140deg, #241954 0%, #32E05B 100%)',
  },
];

export function getBannerThemeMeta(id) {
  const clean = String(id || 'default');
  if (clean === 'default_zine' || clean === 'default') return PROFILE_BANNER_THEMES[0];
  return (
    PROFILE_BANNER_THEMES.find((b) => b.id === clean) || PROFILE_BANNER_THEMES[0]
  );
}

/* ============================================================
   CIRCULAR AVATAR FRAMES (none + all 12 backend frames)
   ============================================================ */
export const AVATAR_FRAMES = [
  {
    id: 'none',
    nameRu: 'Чёрный контур',
    nameEn: 'Ink Outline',
    isFree: true,
    ringStyle: 'background: var(--kr-outline);',
    glowShadow: '0 0 0 0 transparent',
  },
  {
    id: 'frame_street_ink',
    nameRu: 'Чернильный контур',
    nameEn: 'Street Ink',
    isFree: false,
    requiredAchievement: 'ratings_10',
    ringStyle: 'background: linear-gradient(135deg, #86F7A2, #32E05B, #0B1536);',
    glowShadow: '0 0 14px rgba(50, 224, 91, 0.4)',
  },
  {
    id: 'frame_cobalt_spark',
    nameRu: 'Кобальтовый импульс',
    nameEn: 'Cobalt Spark',
    isFree: false,
    requiredAchievement: 'ratings_100',
    ringStyle: 'background: linear-gradient(135deg, #6EA8FF, #1646CE, #38F2FF);',
    glowShadow: '0 0 14px rgba(22, 70, 206, 0.45)',
  },
  {
    id: 'frame_zine_cut',
    nameRu: 'Вырезка из зина',
    nameEn: 'Zine Cut',
    isFree: false,
    requiredAchievement: 'ten_reviews',
    ringStyle: 'background: linear-gradient(135deg, #FF99C2, #FF4D8D, #B81D58);',
    glowShadow: '0 0 14px rgba(255, 77, 141, 0.45)',
  },
  {
    id: 'frame_gallery_tape',
    nameRu: 'Малярный скотч',
    nameEn: 'Gallery Tape',
    isFree: false,
    requiredAchievement: 'curator',
    ringStyle: 'background: linear-gradient(135deg, #F6EECE, #D9C482, #9C7A3C);',
    glowShadow: '0 0 12px rgba(217, 196, 130, 0.45)',
  },
  {
    id: 'frame_radar_mesh',
    nameRu: 'Сетка радара',
    nameEn: 'Radar Mesh',
    isFree: false,
    requiredAchievement: 'genre_explorer',
    ringStyle: 'background: conic-gradient(from 0deg, #32E05B, #1646CE, #32E05B);',
    glowShadow: '0 0 14px rgba(50, 224, 91, 0.4)',
  },
  {
    id: 'frame_prism_holo',
    nameRu: 'Призма Holo',
    nameEn: 'Prism Holo',
    isFree: false,
    requiredAchievement: 'diamond_5',
    ringStyle: 'background: conic-gradient(from 0deg, #A4FBF4, #8FA7FF, #E8B6FF, #B5F279, #A4FBF4);',
    glowShadow: '0 0 20px rgba(164, 251, 244, 0.65)',
  },
  {
    id: 'frame_flame_lime',
    nameRu: 'Неоновый огонь',
    nameEn: 'Neon Flame',
    isFree: false,
    requiredAchievement: 'streak_7',
    ringStyle: 'background: linear-gradient(135deg, #FFE047, #32E05B, #FF5A36);',
    glowShadow: '0 0 16px rgba(50, 224, 91, 0.5)',
  },
  {
    id: 'frame_chrono_ring',
    nameRu: 'Хроно-кольцо',
    nameEn: 'Chrono Ring',
    isFree: false,
    requiredAchievement: 'multi_season',
    ringStyle: 'background: conic-gradient(from 45deg, #38F2FF, #9D8BFF, #FF4D8D, #38F2FF);',
    glowShadow: '0 0 18px rgba(56, 242, 255, 0.5)',
  },
  {
    id: 'frame_gold_foil',
    nameRu: '24K Фольга',
    nameEn: '24K Foil',
    isFree: false,
    requiredAchievement: 'liked_50',
    ringStyle: 'background: linear-gradient(135deg, #FFF6BF, #F4D35E, #C89220, #FFE885);',
    glowShadow: '0 0 18px rgba(244, 211, 94, 0.55)',
  },
  {
    id: 'frame_tier_stack',
    nameRu: 'Стек тиров',
    nameEn: 'Tier Stack',
    isFree: false,
    requiredAchievement: 'tierlist_maker',
    ringStyle: 'background: conic-gradient(from 0deg, #D6EFEF, #E6D370, #DBE4F3, #8D5E38, #D6EFEF);',
    glowShadow: '0 0 16px rgba(230, 211, 112, 0.45)',
  },
  {
    id: 'frame_critic_seal',
    nameRu: 'Печать критика',
    nameEn: 'Critic Seal',
    isFree: false,
    requiredAchievement: 'rank_critic',
    ringStyle: 'background: linear-gradient(135deg, #FFFFFF, #94A3B8, #E2E8F0, #475569);',
    glowShadow: '0 0 16px rgba(148, 163, 184, 0.55)',
  },
  {
    id: 'frame_midnight_neon',
    nameRu: 'Полуночный неон',
    nameEn: 'Midnight Neon',
    isFree: false,
    requiredAchievement: 'night_owl',
    ringStyle: 'background: conic-gradient(from 90deg, #9D8BFF, #38F2FF, #0B1536, #9D8BFF);',
    glowShadow: '0 0 18px rgba(157, 139, 255, 0.55)',
  },
  {
    id: 'frame_kocker_crown',
    nameRu: 'Корона легенды',
    nameEn: 'Kocker Crown',
    isFree: false,
    requiredAchievement: 'rank_legend',
    ringStyle: 'background: conic-gradient(from 90deg, #72F2EB, #FF4D8D, #F4D35E, #32E05B, #72F2EB);',
    glowShadow: '0 0 24px rgba(255, 77, 141, 0.65)',
  },
];

export function getAvatarFrameMeta(id) {
  const clean = String(id || 'none');
  if (clean === 'classic_ink' || clean === 'none') return AVATAR_FRAMES[0];
  return AVATAR_FRAMES.find((f) => f.id === clean) || AVATAR_FRAMES[0];
}

/* ============================================================
   TITLES
   ============================================================ */
export const EQUIPPED_TITLES = [
  { id: 'title_first_voice', altId: 'Первый голос', labelRu: 'Первый голос', labelEn: 'First Voice', requiredAchievement: 'first_rating' },
  { id: 'title_verdict_machine', altId: 'Машина вердиктов', labelRu: 'Машина вердиктов', labelEn: 'Verdict Machine', requiredAchievement: 'ratings_50' },
  { id: 'title_chronicler', altId: 'Хроникёр', labelRu: 'Хроникёр', labelEn: 'Chronicler', requiredAchievement: 'reviews_5' },
  { id: 'title_chief_critic', altId: 'Главред вкуса', labelRu: 'Главред вкуса', labelEn: 'Chief Critic', requiredAchievement: 'reviews_50' },
  { id: 'title_supplier', altId: 'Поставщик сцены', labelRu: 'Поставщик сцены', labelEn: 'Scene Supplier', requiredAchievement: 'catalog_10' },
  { id: 'title_architect', altId: 'Архитектор полок', labelRu: 'Архитектор полок', labelEn: 'Catalog Architect', requiredAchievement: 'category_architect' },
  { id: 'title_platinum_eye', altId: 'Платиновый взгляд', labelRu: 'Платиновый взгляд', labelEn: 'Platinum Eye', requiredAchievement: 'platinum_club' },
  { id: 'title_harsh_judge', altId: 'Суровый судья', labelRu: 'Суровый судья', labelEn: 'Harsh Judge', requiredAchievement: 'harsh_critic' },
  { id: 'title_iron_critic', altId: 'Железный марафонец', labelRu: 'Железный марафонец', labelEn: 'Iron Critic', requiredAchievement: 'streak_30' },
  { id: 'title_scene_voice', altId: 'Голос сцены', labelRu: 'Голос сцены', labelEn: 'Voice of the Scene', requiredAchievement: 'follower_10' },
  { id: 'title_tastemaker_pro', altId: 'Тейстмейкер', labelRu: 'Тейстмейкер', labelEn: 'Tastemaker', requiredAchievement: 'rank_tastemaker' },
  { id: 'title_executioner', altId: 'Палач хайпа', labelRu: 'Палач хайпа', labelEn: 'Hype Executioner', requiredAchievement: 'penalty_hammer' },
  { id: 'title_polar_judge', altId: 'Полярный судья', labelRu: 'Полярный судья', labelEn: 'Polar Judge', requiredAchievement: 'taste_contrast' },
];

export function resolveEquippedTitle(raw, achievements = [], isRu = true) {
  if (!raw) return '';
  const str = String(raw).trim();
  const fromCatalog = EQUIPPED_TITLES.find(
    (t) => t.id === str || t.altId === str || t.labelEn === str
  );
  if (fromCatalog) return isRu ? fromCatalog.labelRu : fromCatalog.labelEn;

  const fromAch = (achievements || []).find(
    (a) => a?.reward?.id === str || a?.reward?.labelRu === str
  );
  if (fromAch) return isRu ? fromAch.reward.labelRu : fromAch.reward.labelEn;
  return str;
}

/* ============================================================
   8 ACHIEVEMENT CATEGORIES (Aligned 100% with Backend)
   ============================================================ */
export const ACHIEVEMENT_CATEGORIES = [
  { key: 'all', labelRu: 'Все (52)', labelEn: 'All (52)' },
  { key: 'ratings', labelRu: 'Оценки', labelEn: 'Ratings' },
  { key: 'reviews', labelRu: 'Отзывы', labelEn: 'Reviews' },
  { key: 'catalog', labelRu: 'Каталог', labelEn: 'Catalog' },
  { key: 'ranks', labelRu: 'Ранги', labelEn: 'Ranks' },
  { key: 'streaks', labelRu: 'Стрики', labelEn: 'Streaks' },
  { key: 'social', labelRu: 'Сообщество', labelEn: 'Social' },
  { key: 'progression', labelRu: 'Прогресс', labelEn: 'Progression' },
  { key: 'secret', labelRu: 'Секретные', labelEn: 'Secret' },
];

export const RARITY_META = {
  common: { labelRu: 'Обычное', labelEn: 'Common', bg: '#E6EEFF', text: '#0B1536' },
  rare: { labelRu: 'Редкое', labelEn: 'Rare', bg: '#32E05B', text: '#0B1536' },
  epic: { labelRu: 'Эпическое', labelEn: 'Epic', bg: '#9D8BFF', text: '#FFFFFF' },
  legendary: { labelRu: 'Легендарное', labelEn: 'Legendary', bg: '#F4D35E', text: '#0B1536' },
};

export const ACHIEVEMENT_ICON_MAP = {
  award: Award,
  bookmark: Bookmark,
  calendar: CalendarCheck,
  compass: Compass,
  crown: Crown,
  flame: Flame,
  gem: Gem,
  heart: Heart,
  layers: Layers,
  message: MessageSquare,
  moon: Moon,
  palette: Palette,
  pen: PenTool,
  scale: Scale,
  shield: Shield,
  sparkles: Sparkles,
  star: Star,
  swords: Swords,
  target: Target,
  trophy: Trophy,
  zap: Zap,
};

export function getAchievementIcon(name) {
  return ACHIEVEMENT_ICON_MAP[name] || Award;
}

function normalizeRewardType(rawType) {
  if (rawType === 'banner_theme' || rawType === 'banner') return 'banner';
  if (rawType === 'avatar_frame' || rawType === 'frame') return 'frame';
  if (rawType === 'badge_sticker' || rawType === 'sticker') return 'sticker';
  if (rawType === 'title') return 'title';
  return rawType || 'sticker';
}

/* Fallback 52 skeleton (used only when API hasn't returned achievements yet) */
export const ACHIEVEMENTS_CATALOG = [
  { key: 'first_rating', category: 'ratings', rarity: 'common', icon: 'star', target: 1, kxpReward: 25, titleRu: 'Первый голос', titleEn: 'First Verdict', descRu: 'Поставь первую оценку объекту в каталоге', descEn: 'Submit your very first rating in the catalog', reward: { type: 'title', id: 'title_first_voice', labelRu: 'Первый голос', labelEn: 'First Voice' } },
  { key: 'ratings_5', category: 'ratings', rarity: 'common', icon: 'sparkles', target: 5, kxpReward: 35, titleRu: 'Пять заходов', titleEn: 'Warm-Up Critic', descRu: 'Оцени 5 объектов из любых категорий', descEn: 'Rate 5 items across any categories', reward: { type: 'sticker', id: 'badge_five_deep', labelRu: 'Пять заходов', labelEn: 'Five Deep' } },
  { key: 'ratings_10', category: 'ratings', rarity: 'common', icon: 'layers', target: 10, kxpReward: 50, titleRu: 'Десятка на счету', titleEn: 'Ten on the Board', descRu: 'Собери 10 оценённых объектов в профиле', descEn: 'Reach 10 rated items on your profile', reward: { type: 'frame', id: 'frame_street_ink', labelRu: 'Чернильный контур', labelEn: 'Street Ink' } },
  { key: 'veteran', category: 'ratings', rarity: 'rare', icon: 'award', target: 25, kxpReward: 80, titleRu: 'Ветеран оценок', titleEn: 'Rating Veteran', descRu: 'Оцени 25 объектов на площадке', descEn: 'Rate 25 items on the platform', reward: { type: 'banner', id: 'banner_zine_grid', labelRu: 'Зин-сетка', labelEn: 'Zine Grid' } },
  { key: 'ratings_50', category: 'ratings', rarity: 'rare', icon: 'flame', target: 50, kxpReward: 120, titleRu: 'Полсотни вердиктов', titleEn: 'Fifty Verdicts', descRu: 'Выставь 50 оценок в каталоге', descEn: 'Submit 50 ratings across the catalog', reward: { type: 'title', id: 'title_verdict_machine', labelRu: 'Машина вердиктов', labelEn: 'Verdict Machine' } },
  { key: 'ratings_100', category: 'ratings', rarity: 'epic', icon: 'shield', target: 100, kxpReward: 180, titleRu: 'Центурион каталога', titleEn: 'Catalog Centurion', descRu: 'Оцени 100 объектов без единого пропуска', descEn: 'Rate 100 items across the catalog', reward: { type: 'frame', id: 'frame_cobalt_spark', labelRu: 'Кобальтовый импульс', labelEn: 'Cobalt Spark' } },
  { key: 'ratings_250', category: 'ratings', rarity: 'legendary', icon: 'crown', target: 250, kxpReward: 320, titleRu: 'Архивариус сцены', titleEn: 'Scene Archivist', descRu: 'Оцени 250 объектов в архиве', descEn: 'Rate 250 items in the archive', reward: { type: 'banner', id: 'banner_obsidian_vault', labelRu: 'Обсидиановый архив', labelEn: 'Obsidian Vault' } },
  { key: 'edited_verdict', category: 'ratings', rarity: 'common', icon: 'pen', target: 1, kxpReward: 20, titleRu: 'Пересмотр дела', titleEn: 'Second Thought', descRu: 'Обнови ранее поставленную оценку', descEn: 'Edit a previously submitted rating', reward: { type: 'sticker', id: 'badge_redraft', labelRu: 'Правка по делу', labelEn: 'Sharp Redraft' } },

  { key: 'first_review', category: 'reviews', rarity: 'common', icon: 'pen', target: 1, kxpReward: 30, titleRu: 'Острое слово', titleEn: 'First Critique', descRu: 'Напиши первый развёрнутый отзыв (40+ символов)', descEn: 'Write your first detailed review (40+ chars)', reward: { type: 'sticker', id: 'badge_sharpie', labelRu: 'Острый маркер', labelEn: 'Sharpie Tag' } },
  { key: 'reviews_5', category: 'reviews', rarity: 'common', icon: 'message', target: 5, kxpReward: 50, titleRu: 'Хроникёр', titleEn: 'Chronicler', descRu: 'Опубликуй 5 текстовых отзывов', descEn: 'Publish 5 written reviews', reward: { type: 'title', id: 'title_chronicler', labelRu: 'Хроникёр', labelEn: 'Chronicler' } },
  { key: 'ten_reviews', category: 'reviews', rarity: 'rare', icon: 'message', target: 10, kxpReward: 85, titleRu: 'Автор 10 отзывов', titleEn: 'Ten Reviews', descRu: 'Напиши 10 развёрнутых отзывов', descEn: 'Write 10 detailed reviews', reward: { type: 'frame', id: 'frame_zine_cut', labelRu: 'Вырезка из зина', labelEn: 'Zine Cut' } },
  { key: 'reviews_25', category: 'reviews', rarity: 'epic', icon: 'pen', target: 25, kxpReward: 150, titleRu: 'Редакция зина', titleEn: 'Editorial Column', descRu: 'Собери 25 развёрнутых рецензий', descEn: 'Write 25 detailed reviews', reward: { type: 'banner', id: 'banner_editorial_press', labelRu: 'Редакционный пресс', labelEn: 'Editorial Press' } },
  { key: 'reviews_50', category: 'reviews', rarity: 'legendary', icon: 'award', target: 50, kxpReward: 250, titleRu: 'Главред вкуса', titleEn: 'Chief Critic', descRu: 'Напиши 50 отзывов в каталоге', descEn: 'Author 50 catalog reviews', reward: { type: 'title', id: 'title_chief_critic', labelRu: 'Главред вкуса', labelEn: 'Chief Critic' } },
  { key: 'longform_essay', category: 'reviews', rarity: 'rare', icon: 'sparkles', target: 1, kxpReward: 70, titleRu: 'Стена текста', titleEn: 'Longform Essay', descRu: 'Опубликуй эссе от 500 символов', descEn: 'Publish a 500+ character review', reward: { type: 'sticker', id: 'badge_essay_wall', labelRu: 'Стена текста', labelEn: 'Essay Wall' } },
  { key: 'markdown_stylist', category: 'reviews', rarity: 'common', icon: 'pen', target: 1, kxpReward: 40, titleRu: 'Верстальщик', titleEn: 'Markdown Stylist', descRu: 'Оформи отзыв с помощью Markdown', descEn: 'Format a review using Markdown', reward: { type: 'banner', id: 'banner_mono_type', labelRu: 'Моноширинный лист', labelEn: 'Mono Sheet' } },

  { key: 'first_item', category: 'catalog', rarity: 'common', icon: 'layers', target: 1, kxpReward: 35, titleRu: 'Первый релиз', titleEn: 'First Drop', descRu: 'Добавь свой первый объект в каталог', descEn: 'Publish your first catalog item', reward: { type: 'sticker', id: 'badge_first_drop', labelRu: 'Первый релиз', labelEn: 'First Drop' } },
  { key: 'curator', category: 'catalog', rarity: 'rare', icon: 'compass', target: 3, kxpReward: 80, titleRu: 'Куратор', titleEn: 'Curator', descRu: 'Добавь 3 объекта или собери публичную подборку', descEn: 'Add 3 objects or publish a collection', reward: { type: 'frame', id: 'frame_gallery_tape', labelRu: 'Малярный скотч', labelEn: 'Gallery Tape' } },
  { key: 'catalog_10', category: 'catalog', rarity: 'epic', icon: 'layers', target: 10, kxpReward: 160, titleRu: 'Поставщик сцены', titleEn: 'Scene Supplier', descRu: 'Загрузи 10 объектов с обложками', descEn: 'Upload 10 items with covers', reward: { type: 'title', id: 'title_supplier', labelRu: 'Поставщик сцены', labelEn: 'Scene Supplier' } },
  { key: 'pioneer_3', category: 'catalog', rarity: 'rare', icon: 'compass', target: 3, kxpReward: 95, titleRu: 'Первопроходец', titleEn: 'Pioneer x3', descRu: 'Поставь первую оценку 3 новым объектам', descEn: 'Be the first to rate 3 items', reward: { type: 'sticker', id: 'badge_compass', labelRu: 'Первопроходец', labelEn: 'Pioneer' } },
  { key: 'all_categories', category: 'catalog', rarity: 'epic', icon: 'sparkles', target: 4, kxpReward: 140, titleRu: 'Всеядный критик', titleEn: 'Omnivore Critic', descRu: 'Оцени объекты во всех основных категориях', descEn: 'Rate items across all core categories', reward: { type: 'banner', id: 'banner_spectrum_split', labelRu: 'Спектр сцен', labelEn: 'Spectrum Split' } },
  { key: 'genre_explorer', category: 'catalog', rarity: 'rare', icon: 'compass', target: 10, kxpReward: 110, titleRu: 'Исследователь жанров', titleEn: 'Genre Explorer', descRu: 'Оцени объекты в 10 подкатегориях', descEn: 'Rate items across 10 subcategories', reward: { type: 'frame', id: 'frame_radar_mesh', labelRu: 'Сетка радара', labelEn: 'Radar Mesh' } },
  { key: 'category_architect', category: 'catalog', rarity: 'rare', icon: 'layers', target: 1, kxpReward: 90, titleRu: 'Архитектор полок', titleEn: 'Category Architect', descRu: 'Создай новую категорию или подкатегорию', descEn: 'Create a new category or subcategory', reward: { type: 'title', id: 'title_architect', labelRu: 'Архитектор полок', labelEn: 'Catalog Architect' } },

  { key: 'diamond_hunter', category: 'ranks', rarity: 'rare', icon: 'gem', target: 1, kxpReward: 75, titleRu: 'Охотник за призмой', titleEn: 'Prism Seeker', descRu: 'Выдай хотя бы один Алмазный ранг (23.00+)', descEn: 'Award at least one Diamond rank (23.00+)', reward: { type: 'sticker', id: 'badge_diamond_cut', labelRu: 'Грань Diamond', labelEn: 'Diamond Cut' } },
  { key: 'diamond_5', category: 'ranks', rarity: 'epic', icon: 'gem', target: 5, kxpReward: 145, titleRu: 'Коллекционер призм', titleEn: 'Prism Collector', descRu: 'Выдай 5 оценок ранга Алмаз', descEn: 'Award 5 Diamond verdicts', reward: { type: 'frame', id: 'frame_prism_holo', labelRu: 'Призма Holo', labelEn: 'Prism Holo' } },
  { key: 'perfect_25', category: 'ranks', rarity: 'legendary', icon: 'crown', target: 1, kxpReward: 200, titleRu: 'Абсолютный максимум', titleEn: 'Perfect 25.00', descRu: 'Выставь безупречную оценку 25.00', descEn: 'Award a flawless 25.00 score', reward: { type: 'banner', id: 'banner_chrome_mirror', labelRu: 'Жидкий хром', labelEn: 'Liquid Chrome' } },
  { key: 'platinum_club', category: 'ranks', rarity: 'rare', icon: 'award', target: 5, kxpReward: 115, titleRu: 'Платиновый клуб', titleEn: 'Platinum Eye', descRu: 'Выдай 5 оценок Платинового ранга', descEn: 'Award 5 Platinum verdicts', reward: { type: 'title', id: 'title_platinum_eye', labelRu: 'Платиновый взгляд', labelEn: 'Platinum Eye' } },
  { key: 'dirt_executioner', category: 'ranks', rarity: 'common', icon: 'shield', target: 1, kxpReward: 40, titleRu: 'Штамп Dirt', titleEn: 'Dirt Stamp', descRu: 'Поставь оценку ранга Грязь (< 6.00)', descEn: 'Issue a Dirt tier verdict (< 6.00)', reward: { type: 'sticker', id: 'badge_hazard_dirt', labelRu: 'Штамп Dirt', labelEn: 'Dirt Hazard' } },
  { key: 'harsh_critic', category: 'ranks', rarity: 'rare', icon: 'scale', target: 5, kxpReward: 120, titleRu: 'Суровый судья', titleEn: 'Harsh Judge', descRu: 'Минимум 5 оценок со средним баллом до 12.0', descEn: '5+ ratings with average at or below 12.0', reward: { type: 'title', id: 'title_harsh_judge', labelRu: 'Суровый судья', labelEn: 'Harsh Judge' } },
  { key: 'full_tier_rainbow', category: 'ranks', rarity: 'epic', icon: 'layers', target: 6, kxpReward: 175, titleRu: 'Шесть рангов', titleEn: 'Full Tier Rainbow', descRu: 'Отметься во всех 6 рангах от Dirt до Diamond', descEn: 'Score across all 6 tiers from Dirt to Diamond', reward: { type: 'banner', id: 'banner_six_tiers', labelRu: 'Шесть рангов', labelEn: 'Six Tiers' } },

  { key: 'streak_3', category: 'streaks', rarity: 'common', icon: 'flame', target: 3, kxpReward: 40, titleRu: 'Искра ритма', titleEn: '3-Day Streak', descRu: 'Оценивай 3 дня подряд', descEn: 'Rate items 3 days in a row', reward: { type: 'sticker', id: 'badge_spark_3', labelRu: 'Искра 3x', labelEn: '3x Spark' } },
  { key: 'streak_7', category: 'streaks', rarity: 'rare', icon: 'flame', target: 7, kxpReward: 95, titleRu: 'Неделя в огне', titleEn: '7-Day Streak', descRu: 'Держи стрик 7 дней подряд', descEn: 'Maintain a 7-day streak', reward: { type: 'frame', id: 'frame_flame_lime', labelRu: 'Неоновый огонь', labelEn: 'Neon Flame' } },
  { key: 'streak_14', category: 'streaks', rarity: 'epic', icon: 'zap', target: 14, kxpReward: 175, titleRu: 'Волна ритма', titleEn: '14-Day Wave', descRu: 'Держи стрик 14 дней подряд', descEn: 'Maintain a 14-day streak', reward: { type: 'banner', id: 'banner_pulse_wave', labelRu: 'Волна ритма', labelEn: 'Pulse Wave' } },
  { key: 'streak_30', category: 'streaks', rarity: 'legendary', icon: 'calendar', target: 30, kxpReward: 320, titleRu: 'Железный марафонец', titleEn: 'Iron Critic', descRu: 'Удерживай стрик 30 дней подряд', descEn: 'Keep a 30-day rating streak', reward: { type: 'title', id: 'title_iron_critic', labelRu: 'Железный марафонец', labelEn: 'Iron Critic' } },
  { key: 'season_regular', category: 'streaks', rarity: 'rare', icon: 'trophy', target: 10, kxpReward: 100, titleRu: 'Сезонный игрок', titleEn: 'Season Regular', descRu: 'Сделай 10 оценок за один сезон', descEn: 'Log 10 verdicts in a season', reward: { type: 'sticker', id: 'badge_season_pass', labelRu: 'Сезонный пропуск', labelEn: 'Season Pass' } },
  { key: 'multi_season', category: 'streaks', rarity: 'epic', icon: 'trophy', target: 2, kxpReward: 180, titleRu: 'Сквозь сезоны', titleEn: 'Multi-Season', descRu: 'Отметься активностью в 2 разных сезонах', descEn: 'Stay active across 2 distinct seasons', reward: { type: 'frame', id: 'frame_chrono_ring', labelRu: 'Хроно-кольцо', labelEn: 'Chrono Ring' } },

  { key: 'social_spark', category: 'social', rarity: 'common', icon: 'heart', target: 5, kxpReward: 55, titleRu: 'Голос комьюнити', titleEn: 'Social Spark', descRu: 'Собери 5 лайков или 3 подписчиков', descEn: 'Earn 5 likes or 3 followers', reward: { type: 'sticker', id: 'badge_megaphone', labelRu: 'Мегафон', labelEn: 'Megaphone' } },
  { key: 'liked_50', category: 'social', rarity: 'epic', icon: 'sparkles', target: 50, kxpReward: 200, titleRu: 'Народный любимец', titleEn: '50 Likes Club', descRu: 'Получи 50 лайков на свои отзывы', descEn: 'Collect 50 likes on your reviews', reward: { type: 'frame', id: 'frame_gold_foil', labelRu: '24K Фольга', labelEn: '24K Foil' } },
  { key: 'follower_10', category: 'social', rarity: 'epic', icon: 'crown', target: 10, kxpReward: 170, titleRu: 'Голос сцены', titleEn: 'Voice of Scene', descRu: 'Собери 10 подписчиков на профиль', descEn: 'Reach 10 followers', reward: { type: 'title', id: 'title_scene_voice', labelRu: 'Голос сцены', labelEn: 'Voice of the Scene' } },
  { key: 'following_5', category: 'social', rarity: 'common', icon: 'compass', target: 5, kxpReward: 40, titleRu: 'На радаре', titleEn: 'Feed Builder', descRu: 'Подпишись на 5 авторов в каталоге', descEn: 'Follow 5 critics', reward: { type: 'sticker', id: 'badge_radar_eye', labelRu: 'На радаре', labelEn: 'Radar Eye' } },
  { key: 'discussion_starter', category: 'social', rarity: 'rare', icon: 'message', target: 5, kxpReward: 85, titleRu: 'Заводила дискуссий', titleEn: 'Thread Starter', descRu: 'Оставь 5 комментариев к отзывам', descEn: 'Post 5 comments on reviews', reward: { type: 'banner', id: 'banner_chat_sticker', labelRu: 'Стикер-чат', labelEn: 'Sticker Chat' } },
  { key: 'tierlist_maker', category: 'social', rarity: 'rare', icon: 'layers', target: 1, kxpReward: 95, titleRu: 'Мастер тиров', titleEn: 'Tierlist Maker', descRu: 'Собери публичный тир-лист S–D', descEn: 'Publish an S–D tier list collection', reward: { type: 'frame', id: 'frame_tier_stack', labelRu: 'Стек тиров', labelEn: 'Tier Stack' } },

  { key: 'rank_scout', category: 'progression', rarity: 'common', icon: 'zap', target: 250, kxpReward: 50, titleRu: 'Ранг: Скаут', titleEn: 'Rank: Scout', descRu: 'Набери 250 KXP и стань Скаутом', descEn: 'Reach 250 KXP for Scout rank', reward: { type: 'sticker', id: 'badge_scout_pin', labelRu: 'Значок скаута', labelEn: 'Scout Pin' } },
  { key: 'rank_digger', category: 'progression', rarity: 'rare', icon: 'zap', target: 1000, kxpReward: 100, titleRu: 'Ранг: Диггер', titleEn: 'Rank: Digger', descRu: 'Набери 1 000 KXP', descEn: 'Reach 1,000 KXP', reward: { type: 'banner', id: 'banner_underground', labelRu: 'Андеграунд', labelEn: 'Underground' } },
  { key: 'rank_critic', category: 'progression', rarity: 'rare', icon: 'award', target: 3000, kxpReward: 160, titleRu: 'Ранг: Критик', titleEn: 'Rank: Critic', descRu: 'Набери 3 000 KXP', descEn: 'Reach 3,000 KXP', reward: { type: 'frame', id: 'frame_critic_seal', labelRu: 'Печать критика', labelEn: 'Critic Seal' } },
  { key: 'rank_tastemaker', category: 'progression', rarity: 'epic', icon: 'crown', target: 8000, kxpReward: 260, titleRu: 'Ранг: Тейстмейкер', titleEn: 'Rank: Tastemaker', descRu: 'Набери 8 000 KXP', descEn: 'Reach 8,000 KXP', reward: { type: 'title', id: 'title_tastemaker_pro', labelRu: 'Тейстмейкер', labelEn: 'Tastemaker' } },
  { key: 'rank_legend', category: 'progression', rarity: 'legendary', icon: 'crown', target: 20000, kxpReward: 500, titleRu: 'Легенда Kockers', titleEn: 'Kocker Legend', descRu: 'Достигни вершины в 20 000 KXP', descEn: 'Reach 20,000 KXP', reward: { type: 'frame', id: 'frame_kocker_crown', labelRu: 'Корона легенды', labelEn: 'Kocker Crown' } },
  { key: 'trophy_collector', category: 'progression', rarity: 'epic', icon: 'trophy', target: 1, kxpReward: 150, titleRu: 'Зал трофеев', titleEn: 'Trophy Hall', descRu: 'Получи свой первый сезонный 3D-кубок', descEn: 'Earn your first seasonal 3D trophy', reward: { type: 'banner', id: 'banner_trophy_hall', labelRu: 'Зал трофеев', labelEn: 'Trophy Hall' } },
  { key: 'year_wrapped_viewer', category: 'progression', rarity: 'rare', icon: 'sparkles', target: 1, kxpReward: 75, titleRu: 'Читатель итогов', titleEn: 'Wrapped Reader', descRu: 'Открой свой интерактивный отчёт Wrapped', descEn: 'Open your interactive Wrapped report', reward: { type: 'banner', id: 'banner_wrapped_foil', labelRu: 'Годовой выпуск', labelEn: 'Wrapped Foil' } },

  { key: 'night_owl', category: 'secret', rarity: 'rare', icon: 'moon', target: 1, kxpReward: 90, titleRu: 'Ночной дозор', titleEn: 'Night Owl', descRu: 'Поставь оценку между 00:00 и 05:00', descEn: 'Rate an item between 00:00 and 05:00', reward: { type: 'frame', id: 'frame_midnight_neon', labelRu: 'Полуночный неон', labelEn: 'Midnight Neon' } },
  { key: 'penalty_hammer', category: 'secret', rarity: 'rare', icon: 'swords', target: 1, kxpReward: 85, titleRu: 'Палач хайпа', titleEn: 'Hype Executioner', descRu: 'Активируй штраф за единицу на оценке', descEn: 'Trigger a low-score penalty on a verdict', reward: { type: 'title', id: 'title_executioner', labelRu: 'Палач хайпа', labelEn: 'Hype Executioner' } },
  { key: 'favorites_hoarder', category: 'secret', rarity: 'common', icon: 'bookmark', target: 15, kxpReward: 75, titleRu: 'Хранилище закладок', titleEn: 'Vault Hoarder', descRu: 'Сохрани 15 объектов в избранное', descEn: 'Save 15 items in favorites', reward: { type: 'sticker', id: 'badge_vault_star', labelRu: 'Звезда в закладках', labelEn: 'Vault Star' } },
  { key: 'taste_contrast', category: 'secret', rarity: 'rare', icon: 'target', target: 1, kxpReward: 100, titleRu: 'Полярный судья', titleEn: 'Polar Judge', descRu: 'Поставь и 25.00, и оценку ниже 5.00', descEn: 'Award both a 25.00 and a sub-5.00 verdict', reward: { type: 'title', id: 'title_polar_judge', labelRu: 'Полярный судья', labelEn: 'Polar Judge' } },
];

/**
 * Normalizes server achievements (52 items from v2.3 API) or merges fallback catalog.
 */
export function mergeAchievements(serverList = [], _profile = null) {
  const serverByKey = new Map();
  if (Array.isArray(serverList)) {
    for (const row of serverList) {
      if (row?.key) serverByKey.set(String(row.key), row);
    }
  }

  // If server returns the full 52 achievements catalog, preserve exact server order & payloads!
  if (Array.isArray(serverList) && serverList.length >= 20) {
    return serverList.map((srv) => {
      const rObj = srv.reward || {};
      const rType = normalizeRewardType(rObj.type || srv.reward_type);
      const rId = rObj.id || srv.reward_id || srv.key;
      return {
        key: srv.key,
        category: srv.category || 'ratings',
        rarity: srv.rarity || 'common',
        icon: srv.icon || 'award',
        target: Number(srv.target ?? 1),
        progress: Number(srv.progress ?? 0),
        unlocked: Boolean(srv.unlocked),
        unlocked_at: srv.unlocked_at || null,
        kxpReward: Number(srv.reward_kxp ?? rObj.kxp ?? 50),
        titleRu: srv.title_ru || srv.title || srv.key,
        titleEn: srv.title_en || srv.title || srv.key,
        descRu: srv.description_ru || srv.description || '',
        descEn: srv.description_en || srv.description || '',
        reward: {
          type: rType,
          id: rId,
          labelRu: rObj.name_ru || srv.reward_name_ru || rId,
          labelEn: rObj.name_en || srv.reward_name_en || rId,
        },
      };
    });
  }

  return ACHIEVEMENTS_CATALOG.map((item) => {
    const srv = serverByKey.get(item.key);
    return {
      ...item,
      progress: srv ? Number(srv.progress ?? 0) : 0,
      target: Number(srv?.target ?? item.target ?? 1),
      unlocked: srv ? Boolean(srv.unlocked) : false,
      unlocked_at: srv?.unlocked_at || null,
    };
  });
}

/* ============================================================
   PROFILE LAYOUT DEFAULTS & LOCAL PREFS MERGE
   ============================================================ */
export const DEFAULT_PROFILE_LAYOUT = {
  order: ['radar', 'tiers', 'season', 'recap', 'recent_verdicts'],
  show_radar: true,
  show_tiers: true,
  show_season: true,
  show_recap: true,
  show_recent_verdicts: true,
};

export function normalizeProfileLayout(raw) {
  const validIds = ['radar', 'tiers', 'season', 'recap', 'recent_verdicts'];
  const incoming = raw && typeof raw === 'object' ? raw : {};
  const order = Array.isArray(incoming.order)
    ? [
        ...incoming.order.filter((id) => validIds.includes(id)),
        ...validIds.filter((id) => !incoming.order.includes(id)),
      ]
    : [...DEFAULT_PROFILE_LAYOUT.order];

  return {
    order,
    show_radar: incoming.show_radar !== false,
    show_tiers: incoming.show_tiers !== false,
    show_season: incoming.show_season !== false,
    show_recap: incoming.show_recap !== false,
    show_recent_verdicts: incoming.show_recent_verdicts !== false,
  };
}

const PREFS_STORAGE_PREFIX = 'kockers_profile_custom_';

export function loadLocalProfilePrefs(userId) {
  if (typeof window === 'undefined' || !userId) return {};
  try {
    const raw = localStorage.getItem(`${PREFS_STORAGE_PREFIX}${userId}`);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function saveLocalProfilePrefs(userId, prefs) {
  if (typeof window === 'undefined' || !userId || !prefs) return;
  try {
    const existing = loadLocalProfilePrefs(userId);
    localStorage.setItem(
      `${PREFS_STORAGE_PREFIX}${userId}`,
      JSON.stringify({ ...existing, ...prefs })
    );
  } catch {
    // Ignore storage quota errors
  }
}

export function mergeUserCustomization(user) {
  if (!user) return null;
  const local = loadLocalProfilePrefs(user.id);
  const rawBanner = user.profile_banner_theme || local.profile_banner_theme || 'default';
  const rawFrame = user.avatar_frame || local.avatar_frame || 'none';
  return {
    ...user,
    profile_banner_theme: rawBanner === 'default_zine' ? 'default' : rawBanner,
    avatar_frame: rawFrame === 'classic_ink' ? 'none' : rawFrame,
    equipped_title: user.equipped_title !== undefined ? user.equipped_title : (local.equipped_title || null),
    pinned_trophies: Array.isArray(user.pinned_trophies)
      ? user.pinned_trophies
      : Array.isArray(local.pinned_trophies)
        ? local.pinned_trophies
        : [],
    pinned_badges: Array.isArray(user.pinned_badges)
      ? user.pinned_badges
      : Array.isArray(local.pinned_badges)
        ? local.pinned_badges
        : [],
    profile_layout: normalizeProfileLayout(user.profile_layout || local.profile_layout),
    total_kxp: Number(user.total_kxp ?? 0),
    current_streak: Number(user.current_streak ?? user.streak_days ?? 0),
    user_rank: user.user_rank && Object.keys(user.user_rank).length > 0
      ? user.user_rank
      : getUserRankInfo(user.total_kxp ?? 0),
  };
}
