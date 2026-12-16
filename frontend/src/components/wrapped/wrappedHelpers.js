import { resolveMediaUrl } from '@/api/client';
import { translateSeededName } from '@/i18n';
import { getRankFromScore, getRankMeta } from '@/utils/ranking';
import defaultAvatar from '@/assets/default-profile.png';

export const CRITERIA_META = [
  { key: 'idea', label: 'Идея', max: 5, weight: 0.8 },
  { key: 'quality', label: 'Качество', max: 5, weight: 1.0 },
  { key: 'emotion', label: 'Эмоции', max: 5, weight: 0.6 },
  { key: 'structure', label: 'Структура', max: 5, weight: 0.85 },
  { key: 'meaning', label: 'Смысл', max: 5, weight: 0.85 },
  { key: 're_experience', label: 'Повтор', max: 5, weight: 0.5 },
  { key: 'impression', label: 'Впечатление', max: 10, weight: 0.2 },
];

export const SEASON_META = [
  { key: 'winter', label: 'Зима', code: 'WIN', months: 'Дек — Фев', accent: '#60A5FA', bg: '#E0F2FE' },
  { key: 'spring', label: 'Весна', code: 'SPR', months: 'Мар — Май', accent: '#32E05B', bg: '#D9FCE2' },
  { key: 'summer', label: 'Лето', code: 'SUM', months: 'Июн — Авг', accent: '#FF4D8D', bg: '#FFE2EC' },
  { key: 'autumn', label: 'Осень', code: 'AUT', months: 'Сен — Ноя', accent: '#F59E0B', bg: '#FEF3C7' },
];

export const TIER_ORDER = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

export const ARCHETYPE_CATALOG = {
  dirt_butcher: {
    key: 'dirt_butcher',
    title: 'Мясник из лиги Dirt',
    badge: 'Без пощады',
    accent: '#FF4D8D',
    bg: '#36281B',
    text: '#F2D8BE',
    desc: 'Режешь слабые тайтлы без жалости — твой фильтр качества не прощает халтуру.',
  },
  cold_analyst: {
    key: 'cold_analyst',
    title: 'Холодный аналитик',
    badge: 'Точный расчёт',
    accent: '#8CF3EC',
    bg: '#1A2639',
    text: '#EDF3FC',
    desc: 'Взвешиваешь каждый из 7 критериев с хирургической точностью, редко поддаваясь хайпу.',
  },
  gold_hunter: {
    key: 'gold_hunter',
    title: 'Охотник за золотом',
    badge: 'Чутьё на хиты',
    accent: '#FACC15',
    bg: '#44320F',
    text: '#FCF4DC',
    desc: 'Точно выцепляешь крепкие релизы и стабильно собираешь коллекцию из Gold и выше.',
  },
  hype_ambassador: {
    key: 'hype_ambassador',
    title: 'Амбассадор хайпа',
    badge: 'Чистый вайб',
    accent: '#32E05B',
    bg: '#1646CE',
    text: '#FFFFFF',
    desc: 'Щедро заряжаешь высшие баллы и ловишь максимум эмоций от каждого заметного релиза.',
  },
  flaw_executioner: {
    key: 'flaw_executioner',
    title: 'Палач косяков',
    badge: 'Сканер брака',
    accent: '#FF4D8D',
    bg: '#241C47',
    text: '#ECF9FB',
    desc: 'Мгновенно замечаешь просадки исполнения, структуры и сценария — даже у громких новинок.',
  },
  penalty_executioner: {
    key: 'penalty_executioner',
    title: 'Палач косяков',
    badge: 'Сканер брака',
    accent: '#FF4D8D',
    bg: '#241C47',
    text: '#ECF9FB',
    desc: 'Мгновенно замечаешь просадки исполнения, структуры и сценария — даже у громких новинок.',
  },
  pioneer: {
    key: 'pioneer',
    title: 'Первопроходец',
    badge: 'Открытый радар',
    accent: '#32E05B',
    bg: '#13313A',
    text: '#ECF9FB',
    desc: 'Смело исследуешь свежие категории и формируешь собственный вкус за пределами мейнстрима.',
  },
  pioneer_scout: {
    key: 'pioneer_scout',
    title: 'Первопроходец',
    badge: 'Открытый радар',
    accent: '#38BDF8',
    bg: '#13313A',
    text: '#ECF9FB',
    desc: 'Находишь свежие объекты первым и задаёшь тон оценкам.',
  },
};

export const PASSPORT_THEMES = {
  blue_neon: {
    key: 'blue_neon',
    label: 'Синий неон',
    bgTop: '#1646CE',
    bgBottom: '#0A1A57',
    cardBg: '#0F2B8A',
    cardSoft: '#193BB0',
    ink: '#FFFFFF',
    muted: '#BFD2FF',
    accent: '#32E05B',
    accentInk: '#0B1536',
    secondary: '#FF4D8D',
    border: '#08112B',
    shadow: '#060D24',
  },
  acid_lime: {
    key: 'acid_lime',
    label: 'Кислотный лайм',
    bgTop: '#32E05B',
    bgBottom: '#B6F9C6',
    cardBg: '#FFFFFF',
    cardSoft: '#E9FCEB',
    ink: '#0B1536',
    muted: '#233D6E',
    accent: '#1646CE',
    accentInk: '#FFFFFF',
    secondary: '#FF4D8D',
    border: '#0B1536',
    shadow: '#0B1536',
  },
  black_chrome: {
    key: 'black_chrome',
    label: 'Чёрный хром',
    bgTop: '#0B0E17',
    bgBottom: '#1C2538',
    cardBg: '#131A29',
    cardSoft: '#1E2940',
    ink: '#F8FAFC',
    muted: '#94A3B8',
    accent: '#8CF3EC',
    accentInk: '#0B1536',
    secondary: '#E8B6FF',
    border: '#64748B',
    shadow: '#03050A',
  },
};

export const DONUT_PALETTE = [
  '#1646CE',
  '#32E05B',
  '#FF4D8D',
  '#F59E0B',
  '#8B5CF6',
  '#06B6D4',
  '#EC4899',
];

export function pluralRu(count, one, few, many) {
  const num = Math.abs(Math.trunc(Number(count) || 0));
  const mod10 = num % 10;
  const mod100 = num % 100;
  if (mod10 === 1 && mod100 !== 11) return `${num} ${one}`;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return `${num} ${few}`;
  return `${num} ${many}`;
}

export function safeNum(val, fallback = 0) {
  const n = Number(val);
  return Number.isFinite(n) ? n : fallback;
}

export function formatScore2(val) {
  const n = Number(val);
  return val !== null && val !== undefined && Number.isFinite(n) ? n.toFixed(2) : '—';
}

export function formatDateRu(iso, withYear = true) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    ...(withYear ? { year: 'numeric' } : {}),
  });
}

export function getItemId(item) {
  return item?.item_id ?? item?.id ?? '';
}

export function getItemRoute(item) {
  const id = getItemId(item);
  if (!id) return '/categories';
  const catId =
    item?.category_id ??
    item?.subcategory?.category_id ??
    item?.subcategory?.category?.id ??
    'archive';
  const subId = item?.subcategory_id ?? item?.subcategory?.id ?? 'general';
  return `/categories/${catId}/${subId}/${id}/rate`;
}

export function getItemCover(item) {
  const raw =
    item?.thumbnail_url ||
    item?.cover_url ||
    item?.image_url ||
    item?.photo?.thumbnail_url ||
    item?.photo?.url ||
    '';
  return resolveMediaUrl(raw);
}

export function getUserAvatar(user) {
  const raw = user?.avatar_url || user?.avatar || '';
  return resolveMediaUrl(raw) || defaultAvatar;
}

export function resolveCategoryLabel(rawName) {
  if (!rawName) return 'Без категории';
  return translateSeededName(String(rawName));
}

export function normalizeItem(raw) {
  if (!raw || typeof raw !== 'object') return null;
  const itemSource = raw.item && typeof raw.item === 'object' ? { ...raw.item, ...raw } : raw;
  const score =
    itemSource.user_score ??
    itemSource.score ??
    itemSource.result ??
    itemSource.avg_score ??
    itemSource.avg_result ??
    null;
  const communityScore =
    itemSource.community_score ??
    itemSource.crowd_avg ??
    itemSource.crowd_score ??
    itemSource.avg_result ??
    itemSource.avg_score ??
    null;

  return {
    ...itemSource,
    id: getItemId(itemSource),
    title: itemSource.title || itemSource.item_title || 'Без названия',
    score: score !== null && score !== undefined ? Number(score) : null,
    communityScore:
      communityScore !== null && communityScore !== undefined ? Number(communityScore) : null,
    rawScore:
      itemSource.raw_score !== null && itemSource.raw_score !== undefined
        ? Number(itemSource.raw_score)
        : null,
    penalty:
      itemSource.penalty !== null && itemSource.penalty !== undefined
        ? Number(itemSource.penalty)
        : 0,
    categoryName: resolveCategoryLabel(
      itemSource.category_name || itemSource.category || itemSource.subcategory?.category?.name
    ),
    subcategoryName: resolveCategoryLabel(
      itemSource.subcategory_name || itemSource.subcategory?.name
    ),
    coverUrl: getItemCover(itemSource),
    route: getItemRoute(itemSource),
    verdict:
      itemSource.review_excerpt ||
      itemSource.review ||
      itemSource.verdict ||
      itemSource.excerpt ||
      itemSource.description ||
      itemSource.comment ||
      '',
    ratedAt: itemSource.rated_at || itemSource.created_at || null,
    rankMeta: getRankMeta(
      itemSource.rank || itemSource.user_rank || itemSource.tier || itemSource.icon || score || 0
    ),
  };
}

export function resolveArchetype(raw) {
  if (!raw) return ARCHETYPE_CATALOG.pioneer;
  if (typeof raw === 'string') {
    const key = raw.trim().toLowerCase();
    if (ARCHETYPE_CATALOG[key]) return ARCHETYPE_CATALOG[key];
    const byTitle = Object.values(ARCHETYPE_CATALOG).find(
      (a) => a.title.toLowerCase() === key
    );
    if (byTitle) return byTitle;
    return { ...ARCHETYPE_CATALOG.pioneer, title: raw };
  }
  const key = String(raw.key || raw.code || raw.id || '').trim().toLowerCase();
  const titleText = String(raw.title_ru || raw.title || raw.name || '').trim();
  const base =
    ARCHETYPE_CATALOG[key] ||
    Object.values(ARCHETYPE_CATALOG).find(
      (a) => a.title.toLowerCase() === titleText.toLowerCase()
    ) ||
    ARCHETYPE_CATALOG.pioneer;
  return {
    ...base,
    title: titleText || base.title,
    desc: raw.tagline_ru || raw.description || raw.desc || base.desc,
    badge: raw.badge || raw.tagline || base.badge,
    accent: raw.badge_color || base.accent,
  };
}

export function normalizeScaleScreen(raw = {}, allScreens = {}) {
  const streakObj =
    raw.longest_streak && typeof raw.longest_streak === 'object' ? raw.longest_streak : null;
  const streakDays = safeNum(
    streakObj?.days ??
      raw.longest_streak ??
      raw.max_streak ??
      raw.streak_days ??
      raw.streak ??
      allScreens?.screen_3_seasonal_pulse?.longest_streak_days,
    0
  );

  const dayObj =
    raw.most_productive_day && typeof raw.most_productive_day === 'object'
      ? raw.most_productive_day
      : raw.best_day && typeof raw.best_day === 'object'
        ? raw.best_day
        : raw.peak_day && typeof raw.peak_day === 'object'
          ? raw.peak_day
          : null;

  const rawDayItems =
    dayObj?.items ||
    dayObj?.ratings ||
    raw.most_productive_day_items ||
    raw.peak_day_items ||
    [];

  const totalRatings = safeNum(raw.total_ratings ?? raw.ratings_count ?? raw.count, 0);
  const hasReviewChars = raw.review_chars !== undefined || raw.reviews_chars !== undefined || raw.total_review_chars !== undefined;
  const reviewVolume = hasReviewChars
    ? safeNum(raw.review_chars ?? raw.reviews_chars ?? raw.total_review_chars, 0)
    : safeNum(raw.total_words_written, 0);

  const percentileRaw =
    raw.community_percentile ??
    raw.percentile ??
    raw.active_percentile ??
    allScreens?.screen_10_community_pulse?.user_percentile_activity ??
    0;

  return {
    totalRatings,
    sliderMoves: safeNum(raw.slider_moves, totalRatings * 7),
    reviewChars: reviewVolume,
    isWordMetric: !hasReviewChars && raw.total_words_written !== undefined,
    reviewsCount: safeNum(raw.reviews_count, 0),
    activeDays: safeNum(raw.active_days, 0),
    kxpEarned: safeNum(raw.total_kxp_earned, 0),
    avgScore: raw.avg_score !== undefined ? safeNum(raw.avg_score, 0) : null,
    percentile: Math.max(0, Math.min(100, Math.round(safeNum(percentileRaw, 0)))),
    longestStreak: streakDays,
    streakRange:
      streakObj?.start_date && streakObj?.end_date
        ? `${formatDateRu(streakObj.start_date, false)} — ${formatDateRu(streakObj.end_date, false)}`
        : '',
    peakMonth: allScreens?.screen_3_seasonal_pulse?.peak_month || null,
    productiveDay: {
      date:
        dayObj?.date ||
        (typeof raw.most_productive_day === 'string' ? raw.most_productive_day : '') ||
        raw.most_productive_day_date ||
        '',
      count: safeNum(
        dayObj?.count ?? dayObj?.ratings_count ?? raw.most_productive_day_count,
        Array.isArray(rawDayItems) ? rawDayItems.length : 0
      ),
      items: Array.isArray(rawDayItems) ? rawDayItems.map(normalizeItem).filter(Boolean) : [],
    },
  };
}

export function normalizeVibeScreen(raw = {}) {
  const rawCats = Array.isArray(raw.categories)
    ? raw.categories
    : Array.isArray(raw.categories_breakdown)
      ? raw.categories_breakdown
      : Array.isArray(raw.breakdown)
        ? raw.breakdown
        : Array.isArray(raw.distribution)
          ? raw.distribution
          : [];

  const totalFromCats = rawCats.reduce(
    (sum, c) => sum + safeNum(c.count ?? c.ratings_count, 0),
    0
  );

  const categories = rawCats
    .map((c, idx) => {
      const count = safeNum(c.count ?? c.ratings_count, 0);
      const nameRaw = c.name || c.label || c.category_name || `Категория ${idx + 1}`;
      const share =
        c.share ??
        c.share_pct ??
        c.percent ??
        c.percentage ??
        (totalFromCats > 0 ? Math.round((count / totalFromCats) * 1000) / 10 : 0);
      const items = Array.isArray(c.items) ? c.items.map(normalizeItem).filter(Boolean) : [];
      return {
        id: String(c.category_id ?? c.id ?? nameRaw),
        rawName: String(nameRaw),
        label: resolveCategoryLabel(nameRaw),
        count,
        percent: safeNum(share, 0),
        avgScore: c.avg_score ?? c.avg_result ?? null,
        color: DONUT_PALETTE[idx % DONUT_PALETTE.length],
        items,
      };
    })
    .sort((a, b) => b.count - a.count);

  const rawTop = raw.top_category ?? raw.correct_category ?? raw.winner;
  const topLabel =
    typeof rawTop === 'object' && rawTop !== null
      ? resolveCategoryLabel(rawTop.name || rawTop.label)
      : rawTop
        ? resolveCategoryLabel(rawTop)
        : categories[0]?.label || '';

  const rawOptions = Array.isArray(raw.options)
    ? raw.options
    : Array.isArray(raw.quiz_options)
      ? raw.quiz_options
      : Array.isArray(raw.choices)
        ? raw.choices
        : [];

  const optionLabels = [];
  const seen = new Set();
  const pushOpt = (val) => {
    const label =
      typeof val === 'object' && val !== null
        ? resolveCategoryLabel(val.name || val.label || val.category_name)
        : resolveCategoryLabel(val);
    const key = label.toLowerCase();
    if (label && !seen.has(key)) {
      seen.add(key);
      optionLabels.push(label);
    }
  };

  rawOptions.forEach(pushOpt);
  if (!optionLabels.length && topLabel) pushOpt(topLabel);
  categories.forEach((c) => {
    if (optionLabels.length < 3) pushOpt(c.label);
  });
  ['Фильмы', 'Музыка', 'Аниме', 'Мультфильмы'].forEach((fallbackName) => {
    if (optionLabels.length < 3) pushOpt(fallbackName);
  });

  const topSub = raw.top_subcategory
    ? {
        name: resolveCategoryLabel(raw.top_subcategory.name),
        categoryName: resolveCategoryLabel(raw.top_subcategory.category_name),
        count: safeNum(raw.top_subcategory.count, 0),
        avgScore: raw.top_subcategory.avg_score ?? null,
      }
    : null;

  return {
    question: raw.question || 'В какой категории ты оставил больше всего оценок?',
    topCategory: topLabel || optionLabels[0] || '',
    topSubcategory: topSub,
    options: optionLabels.slice(0, 3),
    categories,
    totalRatings: totalFromCats,
  };
}

export function normalizeSeasonalScreen(raw = {}, allScreens = {}) {
  const source = raw.seasons;
  const mapByKey = {};

  if (Array.isArray(source)) {
    source.forEach((entry) => {
      const codePrefix = String(entry.season_code || '').split('_')[0].toLowerCase();
      const k = String(entry.key || entry.season || codePrefix || entry.id || '').toLowerCase();
      if (k) mapByKey[k] = entry;
      const nameLo = String(entry.name || entry.label || '').toLowerCase();
      if (nameLo.includes('зим') || nameLo.includes('win')) mapByKey.winter = entry;
      if (nameLo.includes('вес') || nameLo.includes('spr')) mapByKey.spring = entry;
      if (nameLo.includes('лет') || nameLo.includes('sum')) mapByKey.summer = entry;
      if (nameLo.includes('осен') || nameLo.includes('aut') || nameLo.includes('fall'))
        mapByKey.autumn = entry;
    });
  } else if (source && typeof source === 'object') {
    Object.entries(source).forEach(([k, val]) => {
      mapByKey[k.toLowerCase()] = val;
    });
  }

  const peakObj = typeof raw.peak_season === 'object' && raw.peak_season !== null ? raw.peak_season : null;
  const peakCodePrefix = String(peakObj?.season_code || '').split('_')[0].toLowerCase();
  const peakRaw = String(
    peakCodePrefix || peakObj?.key || peakObj?.name || peakObj?.label || raw.peak_season || ''
  ).toLowerCase();

  const seasons = SEASON_META.map((meta) => {
    const entry = mapByKey[meta.key] || mapByKey[meta.label.toLowerCase()] || {};
    const count = safeNum(entry.count ?? entry.ratings_count, 0);
    const avg = entry.avg_score ?? entry.avg_result ?? null;
    const isPeak = Boolean(
      entry.is_peak ||
        entry.peak ||
        peakRaw === meta.key ||
        peakRaw.includes(meta.label.toLowerCase())
    );
    return {
      ...meta,
      count,
      avgScore: avg !== null && avg !== undefined ? safeNum(avg, 0) : null,
      kxpEarned: safeNum(entry.kxp_earned, 0),
      themeName: entry.theme_name_ru || '',
      isPeak,
      trophy: entry.trophy || entry.badge || null,
      topItem: entry.top_item ? normalizeItem(entry.top_item) : null,
    };
  });

  const maxCount = Math.max(0, ...seasons.map((s) => s.count));
  if (maxCount > 0 && !seasons.some((s) => s.isPeak)) {
    const peak = seasons.find((s) => s.count === maxCount);
    if (peak) peak.isPeak = true;
  }

  const rawTrophies =
    raw.trophies ||
    raw.seasonal_trophies ||
    raw.cups ||
    raw.badges ||
    allScreens?.screen_11_awards?.season_trophies ||
    [];

  const trophies = Array.isArray(rawTrophies)
    ? rawTrophies.map((tr, idx) =>
        typeof tr === 'string'
          ? { key: `tr-${idx}`, title: tr, desc: '', season: '', unlocked: true }
          : {
              key: tr.key || tr.id || tr.season_code || `tr-${idx}`,
              title: tr.title || tr.title_ru || tr.name || tr.season_label || 'Сезонный кубок',
              desc: tr.description || tr.desc || (tr.tier ? `Лига ${String(tr.tier).toUpperCase()}` : ''),
              season: tr.season || tr.season_code || '',
              unlocked: tr.unlocked !== false,
            }
      )
    : [];

  return {
    seasons,
    maxCount,
    trophies,
    peakSeason: seasons.find((s) => s.isPeak) || null,
    peakMonth: raw.peak_month || null,
  };
}

export function normalizeRadarScreen(raw = {}) {
  const userObj =
    raw.user_axes ||
    raw.user_attributes ||
    raw.avg_attributes ||
    raw.user ||
    raw.personal ||
    {};
  const commObj =
    raw.community_axes || raw.community_attributes || raw.community || raw.global_avg || {};
  const axesArr = Array.isArray(raw.axes) ? raw.axes : [];

  const axes = CRITERIA_META.map((cfg) => {
    const fromArr = axesArr.find((a) => a.key === cfg.key);
    const userVal = safeNum(
      fromArr?.user_value ?? fromArr?.user ?? userObj[cfg.key],
      0
    );
    const commVal = safeNum(
      fromArr?.community_value ?? fromArr?.community ?? commObj[cfg.key],
      0
    );
    const userRatio = Math.max(0, Math.min(1, userVal / cfg.max));
    const commRatio = Math.max(0, Math.min(1, commVal / cfg.max));
    return {
      ...cfg,
      userVal,
      commVal,
      userRatio,
      commRatio,
      userPct: Math.round(userRatio * 100),
      commPct: Math.round(commRatio * 100),
      diff: userVal - commVal,
    };
  });

  const nonZeroAxes = axes.filter((a) => a.userVal > 0);
  const hasCommunityData = axes.some((a) => a.commVal > 0);
  const pool = nonZeroAxes.length ? nonZeroAxes : axes;
  const maxAxis = [...pool].sort((a, b) => b.userRatio - a.userRatio)[0];
  const minAxis = [...pool].sort((a, b) => a.userRatio - b.userRatio)[0];

  const resolveHighlight = (candidate, fallbackAxis) => {
    if (!candidate) return fallbackAxis;
    if (typeof candidate === 'string') {
      return axes.find((a) => a.key === candidate) || fallbackAxis;
    }
    const found = axes.find((a) => a.key === candidate.key);
    return found
      ? {
          ...found,
          userVal: safeNum(candidate.value ?? candidate.score ?? candidate.avg, found.userVal),
          userPct:
            candidate.normalized_pct !== undefined
              ? Math.round(safeNum(candidate.normalized_pct, found.userPct))
              : found.userPct,
          note: candidate.note || candidate.description || '',
        }
      : fallbackAxis;
  };

  return {
    axes,
    hasUserData: nonZeroAxes.length > 0,
    hasCommunityData,
    mainTrigger: resolveHighlight(
      raw.main_trigger ?? raw.strongest_criterion ?? raw.top_criterion ?? raw.strongest,
      maxAxis
    ),
    mainNitpick: resolveHighlight(
      raw.main_nitpick ??
        raw.strictest_criterion ??
        raw.weakest_criterion ??
        raw.lowest_criterion ??
        raw.weakest,
      minAxis
    ),
  };
}

export function normalizeTiersScreen(raw = {}, allScreens = {}) {
  const distSource = raw.tiers || raw.pyramid || raw.tier_distribution || raw.distribution || {};
  const pctSource = raw.percentages || {};
  const counts = {};

  if (Array.isArray(distSource)) {
    distSource.forEach((entry) => {
      const k = String(entry.tier || entry.key || entry.name || '').toLowerCase();
      counts[k] = {
        count: safeNum(entry.count, 0),
        percent: entry.percent ?? entry.percentage ?? null,
      };
    });
  } else if (distSource && typeof distSource === 'object') {
    Object.entries(distSource).forEach(([k, val]) => {
      const key = k.toLowerCase();
      if (typeof val === 'object' && val !== null) {
        counts[key] = {
          count: safeNum(val.count, 0),
          percent: val.percent ?? val.percentage ?? pctSource[key] ?? null,
        };
      } else {
        counts[key] = { count: safeNum(val, 0), percent: pctSource[key] ?? null };
      }
    });
  }

  const total = TIER_ORDER.reduce((sum, k) => sum + (counts[k]?.count || 0), 0);
  const pyramid = TIER_ORDER.map((key, idx) => {
    const meta = getRankMeta(key);
    const count = counts[key]?.count || 0;
    const pct =
      counts[key]?.percent !== null && counts[key]?.percent !== undefined
        ? Math.round(safeNum(counts[key].percent, 0))
        : total > 0
          ? Math.round((count / total) * 100)
          : 0;
    return {
      ...meta,
      key,
      count,
      percent: pct,
      pyramidWidthPct: 44 + idx * 11.2,
    };
  });

  return {
    total,
    pyramid,
    archetype: resolveArchetype(
      raw.archetype || allScreens?.screen_12_passport?.archetype || raw
    ),
  };
}

export function normalizeRebelScreen(raw = {}) {
  const matchPercent = Math.max(
    0,
    Math.min(
      100,
      Math.round(
        safeNum(
          raw.mainstream_index ??
            raw.sync_percent ??
            raw.match_percent ??
            raw.agreement_percent ??
            raw.similarity_percent ??
            raw.consensus_rate_pct,
          50
        )
      )
    )
  );

  const rawMasterpiece =
    raw.misunderstood_masterpiece ??
    raw.underrated_gem ??
    raw.hidden_gem ??
    raw.biggest_overrate;
  const rawHype =
    raw.hype_missed ??
    raw.overrated_hype ??
    raw.skipped_hype ??
    raw.biggest_underrate;

  return {
    matchPercent,
    rebelPercent: Math.max(0, 100 - matchPercent),
    label:
      raw.rebel_label ||
      raw.verdict ||
      (matchPercent >= 70
        ? 'Свой среди своих'
        : matchPercent >= 45
          ? 'Баланс вкусов'
          : 'Вольный бунтарь'),
    masterpiece: normalizeItem(rawMasterpiece),
    hypeMissed: normalizeItem(rawHype),
  };
}

export function normalizeSoulmateScreen(raw = {}) {
  const src = raw.soulmate || raw.match || raw.twin || (raw.username ? raw : null);
  const social = {
    followersGained: safeNum(raw.followers_gained, 0),
    likesReceived: safeNum(raw.likes_received, 0),
    commentsWritten: safeNum(raw.comments_written, 0),
  };

  if (!src || !src.username) {
    return { soulmate: null, social };
  }

  const sharedItems = Array.isArray(src.shared_items || src.common_items)
    ? (src.shared_items || src.common_items).map((it) => ({
        ...normalizeItem(it),
        viewerScore: it.viewer_score ?? it.user_score ?? it.my_score ?? null,
        targetScore: it.target_score ?? it.twin_score ?? it.their_score ?? null,
      }))
    : [];

  return {
    social,
    soulmate: {
      username: src.username,
      avatarUrl: getUserAvatar(src),
      cardTheme: src.card_theme || 'diamond',
      matchPercent: Math.max(
        0,
        Math.min(
          100,
          Number(
            safeNum(
              src.compatibility_percent ??
                src.compatibility_pct ??
                src.match_percent ??
                src.percentage ??
                src.similarity,
              0
            ).toFixed(1)
          )
        )
      ),
      sharedCount: safeNum(
        src.shared_count ?? src.common_items_count ?? src.shared_items_count,
        sharedItems.length
      ),
      sharedItems,
    },
  };
}

export function normalizeHallOfFameScreen(raw = {}) {
  const rawTop = raw.top_items || raw.top_5 || raw.podium || raw.best_items || [];
  const topItems = Array.isArray(rawTop)
    ? rawTop.slice(0, 5).map(normalizeItem).filter(Boolean)
    : [];

  const rawCats = raw.top_categories || raw.category_winners || raw.best_by_category || [];
  const topCategories = Array.isArray(rawCats)
    ? rawCats
        .slice(0, 3)
        .map((entry) => {
          const item = normalizeItem(entry.item || entry);
          return {
            categoryName: resolveCategoryLabel(
              entry.category_name || entry.name || item?.categoryName
            ),
            item,
          };
        })
        .filter((e) => e.item)
    : [];

  return {
    topItems,
    topCategories,
    mostLikedReview: raw.most_liked_review || null,
  };
}

export function normalizeHallOfShameScreen(raw = {}, allScreens = {}) {
  const rawWorst =
    raw.worst_items ||
    raw.lowest_items ||
    raw.bottom_3 ||
    raw.top_3_worst ||
    raw.shame_items ||
    [];
  const worstItems = Array.isArray(rawWorst)
    ? rawWorst.slice(0, 3).map(normalizeItem).filter(Boolean)
    : [];

  const rawLetdown =
    raw.biggest_letdown ||
    raw.main_disappointment ||
    raw.main_flop ||
    raw.biggest_flop ||
    raw.heaviest_penalty_item;
  const letdownItem = normalizeItem(rawLetdown);
  const letdown = letdownItem
    ? {
        ...letdownItem,
        ideaScore: rawLetdown?.idea !== undefined || rawLetdown?.idea_score !== undefined
          ? safeNum(rawLetdown.idea ?? rawLetdown.idea_score, 0)
          : null,
        qualityScore: rawLetdown?.quality !== undefined || rawLetdown?.quality_score !== undefined
          ? safeNum(rawLetdown.quality ?? rawLetdown.quality_score, 0)
          : null,
        rawScore: rawLetdown?.raw_score !== undefined ? safeNum(rawLetdown.raw_score, 0) : null,
        penalty: rawLetdown?.penalty !== undefined ? safeNum(rawLetdown.penalty, 0) : 0,
      }
    : null;

  const totalPenalty = safeNum(
    raw.total_penalty ??
      raw.penalty_points ??
      raw.lost_points ??
      allScreens?.screen_4_radar?.total_penalty_deducted,
    0
  );

  return {
    worstItems,
    totalPenalty,
    letdown,
  };
}

export function normalizeCommunityScreen(raw = {}) {
  const rawBattle = raw.category_battle || raw.categories || raw.top_categories || [];
  const totalVotes = Array.isArray(rawBattle)
    ? rawBattle.reduce((s, c) => s + safeNum(c.count ?? c.ratings_count, 0), 0)
    : 0;

  const categoryBattle = Array.isArray(rawBattle)
    ? rawBattle.slice(0, 5).map((c, idx) => {
        const count = safeNum(c.count ?? c.ratings_count, 0);
        const share =
          c.share ??
          c.share_pct ??
          c.percent ??
          c.percentage ??
          (totalVotes > 0 ? Math.round((count / totalVotes) * 1000) / 10 : 0);
        return {
          id: String(c.category_id ?? c.id ?? idx),
          name: resolveCategoryLabel(c.name || c.label || c.category_name),
          count,
          percent: safeNum(share, 0),
          avgScore: c.avg_score ?? c.avg_result ?? null,
          color: DONUT_PALETTE[idx % DONUT_PALETTE.length],
        };
      })
    : [];

  const rawControversial =
    raw.most_controversial || raw.biggest_debate || raw.main_controversy;
  const controversial = rawControversial
    ? {
        ...normalizeItem(rawControversial),
        spread: safeNum(
          rawControversial.spread ?? rawControversial.std_dev ?? rawControversial.delta,
          0
        ),
        minScore: rawControversial.min_score ?? null,
        maxScore: rawControversial.max_score ?? null,
        ratingsCount: safeNum(rawControversial.ratings_count ?? rawControversial.votes, 0),
      }
    : null;

  const rawDirtKing = raw.dirt_king || raw.anti_rating || raw.peoples_dirt;
  const dirtKing = rawDirtKing
    ? {
        ...normalizeItem(rawDirtKing),
        ratingsCount: safeNum(rawDirtKing.ratings_count ?? rawDirtKing.votes, 0),
        dirtCount: safeNum(rawDirtKing.dirt_count, 0),
      }
    : null;

  return {
    categoryBattle,
    controversial,
    dirtKing,
    topCommunityItem: raw.top_community_item ? normalizeItem(raw.top_community_item) : null,
    platformStats: {
      totalRatings: safeNum(raw.total_platform_ratings, 0),
      totalItems: safeNum(raw.total_platform_items, 0),
      activeCritics: safeNum(raw.active_critics_count, 0),
      avgScore: raw.community_avg_score !== undefined ? safeNum(raw.community_avg_score, 0) : null,
    },
  };
}

export function normalizeAwardsScreen(raw = {}, allScreens = {}) {
  const rawOoty =
    raw.object_of_the_year ||
    raw.item_of_the_year ||
    raw.winner ||
    allScreens?.screen_10_community_pulse?.top_community_item;
  const objectOfTheYear = rawOoty
    ? {
        ...normalizeItem(rawOoty),
        ratingsCount: safeNum(rawOoty.ratings_count ?? rawOoty.votes, 0),
      }
    : null;

  const rawChamps = raw.category_champions || raw.champions_by_category || [];
  const categoryChampions = Array.isArray(rawChamps)
    ? rawChamps
        .map((entry) => {
          const item = normalizeItem(entry.item || entry);
          if (!item) return null;
          return {
            categoryName: resolveCategoryLabel(
              entry.category_name || entry.name || item.categoryName
            ),
            item,
            ratingsCount: safeNum(
              entry.ratings_count ?? entry.item?.ratings_count ?? item.ratings_count,
              0
            ),
          };
        })
        .filter(Boolean)
    : [];

  const rawLegends =
    raw.legends || raw.top_users || raw.kxp_podium || raw.legends_of_the_year || [];
  const legends = Array.isArray(rawLegends)
    ? rawLegends.slice(0, 3).map((u, idx) => ({
        place: idx + 1,
        id: u.id || u.user_id || u.username || `u-${idx}`,
        username: u.username || 'critic',
        avatarUrl: getUserAvatar(u),
        kxp: safeNum(u.kxp ?? u.year_kxp ?? u.xp, 0),
        ratingsCount: safeNum(u.ratings_count ?? u.count, 0),
        cardTheme: u.card_theme || (idx === 0 ? 'diamond' : idx === 1 ? 'platinum' : 'gold'),
      }))
    : [];

  return {
    objectOfTheYear,
    categoryChampions,
    legends,
    recentAchievements: Array.isArray(raw.recent_achievements) ? raw.recent_achievements : [],
    achievementsUnlocked: safeNum(raw.achievements_unlocked_count, 0),
    achievementsTotal: safeNum(raw.achievements_total, 0),
    pioneerCount: safeNum(raw.pioneer_items_count, 0),
    userRank: raw.user_rank || null,
  };
}

export function normalizePassportScreen(raw = {}, fallbackData = {}) {
  const { user, scale, vibe, tiers, hof, hos } = fallbackData;
  const summary = raw.summary_numbers || {};
  const bestItem =
    normalizeItem(raw.best_item || raw.top_item) || hof?.topItems?.[0] || null;
  const letdownItem =
    normalizeItem(raw.biggest_letdown || raw.main_flop) || hos?.letdown || null;

  const totalRatings = safeNum(
    raw.total_ratings ?? raw.ratings_count ?? summary.ratings,
    scale?.totalRatings || 0
  );
  const avgScoreRaw = raw.avg_score ?? summary.avg_score ?? scale?.avgScore;
  const avgScore =
    avgScoreRaw !== null && avgScoreRaw !== undefined ? safeNum(avgScoreRaw, 0) : null;

  return {
    year: safeNum(raw.year ?? fallbackData.year, 2027),
    username: raw.username || user?.username || 'kocker',
    avatarUrl: getUserAvatar(raw.user || (raw.avatar_url ? raw : user)),
    totalRatings,
    avgScore,
    kxpTotal: safeNum(summary.kxp, scale?.kxpEarned || 0),
    topCategory: raw.top_category
      ? resolveCategoryLabel(raw.top_category)
      : vibe?.topCategory || '—',
    archetype: resolveArchetype(raw.archetype || tiers?.archetype),
    percentile: safeNum(raw.percentile ?? raw.community_percentile, scale?.percentile || 0),
    longestStreak: safeNum(
      raw.longest_streak ?? raw.streak_days ?? summary.streak,
      scale?.longestStreak || 0
    ),
    signatureQuote: raw.signature_quote || '',
    bestItem,
    letdownItem,
    radarAxes: Array.isArray(raw.radar_axes) ? raw.radar_axes : null,
    shareText: raw.share_text || '',
  };
}

function drawRoundedRectPath(ctx, x, y, w, h, r) {
  const radius = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.lineTo(x + w - radius, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
  ctx.lineTo(x + w, y + h - radius);
  ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
  ctx.lineTo(x + radius, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
  ctx.lineTo(x, y + radius);
  ctx.quadraticCurveTo(x, y, x + radius, y);
  ctx.closePath();
}

function fillOffsetBox(ctx, x, y, w, h, r, fill, border, shadow, borderW = 4, offset = 8) {
  drawRoundedRectPath(ctx, x + offset, y + offset, w, h, r);
  ctx.fillStyle = shadow;
  ctx.fill();

  drawRoundedRectPath(ctx, x, y, w, h, r);
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.lineWidth = borderW;
  ctx.strokeStyle = border;
  ctx.stroke();
}

function wrapCanvasText(ctx, text, maxWidth, maxLines = 2) {
  const words = String(text || '').trim().split(/\s+/).filter(Boolean);
  if (!words.length) return ['—'];
  const lines = [];
  let current = '';

  for (const word of words) {
    const test = current ? `${current} ${word}` : word;
    if (ctx.measureText(test).width <= maxWidth) {
      current = test;
    } else {
      if (current) lines.push(current);
      if (ctx.measureText(word).width > maxWidth) {
        let trimmed = word;
        while (trimmed.length > 1 && ctx.measureText(`${trimmed}…`).width > maxWidth) {
          trimmed = trimmed.slice(0, -1);
        }
        current = `${trimmed}…`;
      } else {
        current = word;
      }
      if (lines.length === maxLines) break;
    }
  }
  if (current && lines.length < maxLines) {
    lines.push(current);
  } else if (lines.length === maxLines && current) {
    let last = lines[maxLines - 1];
    if (!last.endsWith('…')) {
      while (last.length > 1 && ctx.measureText(`${last}…`).width > maxWidth) {
        last = last.slice(0, -1);
      }
      lines[maxLines - 1] = `${last}…`;
    }
  }
  return lines;
}

function loadCorsImage(src) {
  return new Promise((resolve) => {
    if (!src) {
      resolve(null);
      return;
    }
    const img = new Image();
    img.crossOrigin = 'anonymous';
    const timer = setTimeout(() => resolve(null), 4000);
    img.onload = () => {
      clearTimeout(timer);
      resolve(img);
    };
    img.onerror = () => {
      clearTimeout(timer);
      resolve(null);
    };
    img.src = src;
  });
}

/**
 * Renders the Kockers Passport '27 poster onto an offscreen HTML5 Canvas at
 * 1080x1920 (9:16) or 1080x1350 (4:5) and triggers a PNG download.
 */
export async function exportPassportToPng({
  passport,
  format = '9:16',
  themeKey = 'blue_neon',
  showLetdown = true,
  radarAxes = [],
}) {
  if (typeof document === 'undefined') return false;
  if (document.fonts?.ready) {
    await document.fonts.ready;
  }

  const theme = PASSPORT_THEMES[themeKey] || PASSPORT_THEMES.blue_neon;
  const isStory = format === '9:16';
  const W = 1080;
  const H = isStory ? 1920 : 1350;

  const canvas = document.createElement('canvas');
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext('2d');
  if (!ctx) return false;

  const bgGrad = ctx.createLinearGradient(0, 0, W, H);
  bgGrad.addColorStop(0, theme.bgTop);
  bgGrad.addColorStop(1, theme.bgBottom);
  ctx.fillStyle = bgGrad;
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  ctx.fillStyle = theme.ink;
  ctx.globalAlpha = 0.08;
  for (let gx = 28; gx < W; gx += 32) {
    for (let gy = 28; gy < H; gy += 32) {
      ctx.beginPath();
      ctx.arc(gx, gy, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();

  const pad = 48;
  drawRoundedRectPath(ctx, pad, pad, W - pad * 2, H - pad * 2, 42);
  ctx.lineWidth = 4;
  ctx.strokeStyle = theme.border;
  ctx.stroke();

  const [avatarImg, coverImg] = await Promise.all([
    loadCorsImage(passport.avatarUrl),
    loadCorsImage(passport.bestItem?.coverUrl || ''),
  ]);

  let cursorY = isStory ? 106 : 92;
  fillOffsetBox(ctx, 88, cursorY, 470, 52, 26, theme.accent, theme.border, theme.shadow, 3, 5);
  ctx.fillStyle = theme.accentInk;
  ctx.font = '700 22px "Space Mono", monospace';
  ctx.textBaseline = 'middle';
  ctx.fillText(`KOCKERS PASSPORT '${String(passport.year).slice(-2)}`, 114, cursorY + 27);

  ctx.fillStyle = theme.muted;
  ctx.font = '700 22px "Space Mono", monospace';
  ctx.textAlign = 'right';
  ctx.fillText('NO ALGO // PURE TASTE', W - 88, cursorY + 27);
  ctx.textAlign = 'left';

  cursorY += isStory ? 96 : 80;

  const identityH = isStory ? 236 : 196;
  fillOffsetBox(
    ctx,
    88,
    cursorY,
    W - 176,
    identityH,
    34,
    theme.cardBg,
    theme.border,
    theme.shadow,
    4,
    10
  );

  const avR = isStory ? 72 : 60;
  const avX = 186;
  const avY = cursorY + identityH / 2;
  ctx.save();
  ctx.beginPath();
  ctx.arc(avX, avY, avR, 0, Math.PI * 2);
  ctx.fillStyle = theme.cardSoft;
  ctx.fill();
  ctx.clip();
  if (avatarImg) {
    try {
      ctx.drawImage(avatarImg, avX - avR, avY - avR, avR * 2, avR * 2);
    } catch {
      // ignore
    }
  }
  ctx.restore();
  ctx.beginPath();
  ctx.arc(avX, avY, avR, 0, Math.PI * 2);
  ctx.lineWidth = 4;
  ctx.strokeStyle = theme.border;
  ctx.stroke();

  const textX = avX + avR + 36;
  const maxTextW = W - 120 - textX;
  ctx.fillStyle = theme.ink;
  ctx.font = `800 ${isStory ? 44 : 38}px "Syne", sans-serif`;
  const userLines = wrapCanvasText(ctx, `@${passport.username}`, maxTextW, 1);
  ctx.fillText(userLines[0], textX, cursorY + (isStory ? 70 : 56));

  const archTitle = passport.archetype?.title || 'Первопроходец';
  ctx.font = '700 24px "Space Mono", monospace';
  const pillW = Math.min(maxTextW, ctx.measureText(archTitle).width + 52);
  fillOffsetBox(
    ctx,
    textX,
    cursorY + (isStory ? 108 : 88),
    pillW,
    52,
    26,
    theme.secondary,
    theme.border,
    theme.shadow,
    3,
    4
  );
  ctx.fillStyle = '#0B1536';
  ctx.fillText(archTitle, textX + 24, cursorY + (isStory ? 135 : 115));

  ctx.fillStyle = theme.muted;
  ctx.font = '700 21px "Space Mono", monospace';
  ctx.fillText(
    `Топ-категория: ${String(passport.topCategory || '—')}`.toUpperCase(),
    textX,
    cursorY + (isStory ? 192 : 162)
  );

  cursorY += identityH + (isStory ? 38 : 26);

  const stats = [
    { label: 'Оценок за год', val: String(passport.totalRatings || 0) },
    { label: 'Средний балл', val: formatScore2(passport.avgScore) },
    { label: 'Активнее', val: `${Math.round(passport.percentile || 0)}%` },
    { label: 'Макс. стрик', val: `${passport.longestStreak || 0} дн.` },
  ];
  const statGap = 20;
  const statW = (W - 176 - statGap * 3) / 4;
  const statH = isStory ? 148 : 122;
  stats.forEach((st, idx) => {
    const sx = 88 + idx * (statW + statGap);
    fillOffsetBox(
      ctx,
      sx,
      cursorY,
      statW,
      statH,
      28,
      theme.cardSoft,
      theme.border,
      theme.shadow,
      3,
      6
    );
    ctx.fillStyle = theme.muted;
    ctx.font = '700 17px "Space Mono", monospace';
    ctx.fillText(st.label.toUpperCase(), sx + 18, cursorY + (isStory ? 40 : 34));

    ctx.fillStyle = theme.ink;
    ctx.font = `800 ${isStory ? 44 : 36}px "Syne", sans-serif`;
    ctx.fillText(st.val, sx + 18, cursorY + (isStory ? 98 : 82));
  });

  cursorY += statH + (isStory ? 38 : 26);

  const bestH = isStory ? 390 : 288;
  fillOffsetBox(
    ctx,
    88,
    cursorY,
    W - 176,
    bestH,
    34,
    theme.cardBg,
    theme.border,
    theme.shadow,
    4,
    10
  );

  const covW = isStory ? 232 : 172;
  const covH = bestH - 56;
  const covX = 116;
  const covY = cursorY + 28;
  drawRoundedRectPath(ctx, covX, covY, covW, covH, 24);
  ctx.save();
  ctx.clip();
  ctx.fillStyle = theme.cardSoft;
  ctx.fillRect(covX, covY, covW, covH);
  if (coverImg) {
    try {
      const scale = Math.max(covW / coverImg.width, covH / coverImg.height);
      const dw = coverImg.width * scale;
      const dh = coverImg.height * scale;
      ctx.drawImage(coverImg, covX + (covW - dw) / 2, covY + (covH - dh) / 2, dw, dh);
    } catch {
      // ignore
    }
  } else {
    ctx.fillStyle = theme.ink;
    ctx.font = '800 30px "Syne", sans-serif';
    ctx.fillText('KOCKERS', covX + 24, covY + covH / 2);
  }
  ctx.restore();
  drawRoundedRectPath(ctx, covX, covY, covW, covH, 24);
  ctx.lineWidth = 3;
  ctx.strokeStyle = theme.border;
  ctx.stroke();

  const bTextX = covX + covW + 34;
  const bTextW = W - 120 - bTextX;
  ctx.fillStyle = theme.accent;
  ctx.font = '700 21px "Space Mono", monospace';
  ctx.fillText('Топ-объект года // #1'.toUpperCase(), bTextX, cursorY + (isStory ? 62 : 48));

  ctx.fillStyle = theme.ink;
  ctx.font = `800 ${isStory ? 44 : 34}px "Syne", sans-serif`;
  const titleLines = wrapCanvasText(
    ctx,
    passport.bestItem?.title || 'Пока без лидера года',
    bTextW,
    2
  );
  titleLines.forEach((line, i) => {
    ctx.fillText(line, bTextX, cursorY + (isStory ? 124 + i * 52 : 96 + i * 42));
  });

  if (passport.bestItem?.score !== null && passport.bestItem?.score !== undefined) {
    const scoreStr = `${formatScore2(passport.bestItem.score)} · ${getRankFromScore(
      passport.bestItem.score
    ).toUpperCase()}`;
    const scorePillW = Math.min(bTextW, ctx.measureText(scoreStr).width + 64);
    const pillY = cursorY + bestH - (isStory ? 98 : 82);
    fillOffsetBox(
      ctx,
      bTextX,
      pillY,
      scorePillW,
      58,
      29,
      theme.accent,
      theme.border,
      theme.shadow,
      3,
      5
    );
    ctx.fillStyle = theme.accentInk;
    ctx.font = '700 26px "Space Mono", monospace';
    ctx.fillText(scoreStr, bTextX + 26, pillY + 30);
  }

  cursorY += bestH + (isStory ? 38 : 26);

  if (showLetdown && passport.letdownItem) {
    const flopH = isStory ? 184 : 150;
    fillOffsetBox(
      ctx,
      88,
      cursorY,
      W - 176,
      flopH,
      30,
      theme.cardSoft,
      theme.border,
      theme.shadow,
      3,
      8
    );
    ctx.fillStyle = theme.secondary;
    ctx.font = '700 20px "Space Mono", monospace';
    ctx.fillText('Главный облом года'.toUpperCase(), 120, cursorY + (isStory ? 48 : 40));

    ctx.fillStyle = theme.ink;
    ctx.font = `800 ${isStory ? 34 : 28}px "Syne", sans-serif`;
    const flopLines = wrapCanvasText(ctx, passport.letdownItem.title, W - 400, 1);
    ctx.fillText(flopLines[0], 120, cursorY + (isStory ? 104 : 84));

    ctx.fillStyle = theme.muted;
    ctx.font = '700 21px "Space Mono", monospace';
    ctx.fillText(
      `Итог: ${formatScore2(passport.letdownItem.score)} / 25.00`,
      120,
      cursorY + (isStory ? 148 : 120)
    );
    cursorY += flopH + (isStory ? 36 : 24);
  }

  const axesToDraw = (radarAxes.length ? radarAxes : CRITERIA_META.map((c) => ({ ...c, userPct: 60 }))).slice(0, 7);
  const availH = H - 150 - cursorY;
  if (availH >= 170) {
    fillOffsetBox(
      ctx,
      88,
      cursorY,
      W - 176,
      availH,
      32,
      theme.cardBg,
      theme.border,
      theme.shadow,
      4,
      8
    );
    ctx.fillStyle = theme.muted;
    ctx.font = '700 20px "Space Mono", monospace';
    ctx.fillText('ДНК 7 критериев'.toUpperCase(), 122, cursorY + 42);

    const rowStart = cursorY + 78;
    const rowH = (availH - 96) / axesToDraw.length;
    axesToDraw.forEach((ax, i) => {
      const ry = rowStart + i * rowH;
      ctx.fillStyle = theme.ink;
      ctx.font = '700 20px "Space Mono", monospace';
      ctx.fillText(ax.label.toUpperCase(), 122, ry + rowH * 0.45);

      const barX = 330;
      const barW = W - 510;
      const barH = Math.min(20, Math.max(12, rowH * 0.42));
      const barY = ry + (rowH - barH) / 2;

      drawRoundedRectPath(ctx, barX, barY, barW, barH, barH / 2);
      ctx.fillStyle = theme.cardSoft;
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = theme.border;
      ctx.stroke();

      const pct = Math.max(6, Math.min(100, safeNum(ax.userPct, 0)));
      drawRoundedRectPath(ctx, barX, barY, (barW * pct) / 100, barH, barH / 2);
      ctx.fillStyle = i % 2 === 0 ? theme.accent : theme.secondary;
      ctx.fill();

      ctx.fillStyle = theme.ink;
      ctx.textAlign = 'right';
      ctx.fillText(`${Math.round(safeNum(ax.userPct, 0))}%`, W - 122, ry + rowH * 0.45);
      ctx.textAlign = 'left';
    });
  }

  ctx.fillStyle = theme.muted;
  ctx.font = '700 20px "Space Mono", monospace';
  ctx.fillText(`KOCKERS.RATINGS // WRAPPED '${String(passport.year).slice(-2)}`, 88, H - 84);

  const barPattern = [4, 8, 3, 6, 10, 4, 3, 8, 5, 3, 9, 4];
  let bx = W - 260;
  ctx.fillStyle = theme.ink;
  barPattern.forEach((w, idx) => {
    if (idx % 2 === 0) {
      ctx.fillRect(bx, H - 102, w, 34);
    }
    bx += w + 5;
  });

  const fileName = `kockers-passport-${passport.year || 2027}.png`;
  return new Promise((resolve) => {
    try {
      canvas.toBlob((blob) => {
        if (blob) {
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = fileName;
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(() => URL.revokeObjectURL(url), 1000);
          resolve(true);
        } else {
          resolve(false);
        }
      }, 'image/png');
    } catch {
      resolve(false);
    }
  });
}
