import { localeStore, t, tm } from '@/i18n';

export const CRITERIA_CONFIG = [
  { key: 'quality', label: 'Execution Quality', weight: 1.0, min: 1, max: 5, hint: 'Craft, polish & technical execution' },
  { key: 'emotion', label: 'Emotion & Vibe', weight: 0.9, min: 1, max: 5, hint: 'Gut punch & emotional resonance' },
  { key: 'idea', label: 'Concept & Character', weight: 0.8, min: 1, max: 5, hint: 'Originality of concept & hook' },
  { key: 'structure', label: 'Balance & Flow', weight: 0.7, min: 1, max: 5, hint: 'Pacing, balance & usability' },
  { key: 'meaning', label: 'Craft & Details', weight: 0.6, min: 1, max: 5, hint: 'Depth, details & staying power' },
  { key: 're_experience', label: 'ReExperience', weight: 0.6, min: 1, max: 5, hint: 'Want to come back to it again' },
  { key: 'impression', label: 'Overall Impression', weight: 0.2, min: 1, max: 10, hint: 'Overall gut feeling & impression' },
];

export const RUBRIC_PRESETS = {
  universal: {
    id: 'universal',
    criteriaKeys: ['quality', 'emotion', 'idea', 'structure', 'meaning', 're_experience', 'impression'],
  },
  media: {
    id: 'media',
    criteriaKeys: ['quality', 'emotion', 'idea', 'structure', 'meaning', 're_experience', 'impression'],
  },
  music: {
    id: 'music',
    criteriaKeys: ['quality', 'emotion', 'idea', 'structure', 'meaning', 're_experience', 'impression'],
  },
  quick: {
    id: 'quick',
    criteriaKeys: ['quality', 'emotion', 'impression'],
  },
};

export const META_TEMPLATES = {
  none: { id: 'none', creatorKind: null, hasYear: false, hasCreator: false },
  film: { id: 'film', creatorKind: 'director', hasYear: true, hasCreator: true },
  music: { id: 'music', creatorKind: 'artist', hasYear: true, hasCreator: true },
  anime: { id: 'anime', creatorKind: 'studio', hasYear: true, hasCreator: true },
  brand_year: { id: 'brand_year', creatorKind: 'brand', hasYear: true, hasCreator: true },
};

export function getRubricPresets() {
  return Object.values(RUBRIC_PRESETS).map((preset) => ({
    ...preset,
    title: t(`rubrics.presets.${preset.id}.title`),
    desc: t(`rubrics.presets.${preset.id}.desc`),
    badge: t(`rubrics.presets.${preset.id}.badge`),
    criteria: getCriteriaConfigForCategory({ rubric_preset: preset.id }),
  }));
}

export function getMetaTemplateOptions() {
  return Object.keys(META_TEMPLATES).map((id) => ({
    value: id,
    label: t(`rubrics.metaTemplates.${id}`),
  }));
}

export const CATEGORY_CRITERIA_HINTS = {
  media: {
    id: 'media',
    labelRu: 'Кино, игры и музыка',
    labelEn: 'Movies / Games / Music',
    keywords: [
      'film', 'movie', 'cinema', 'кино', 'фильм', 'сериал',
      'music', 'музык', 'альбом', 'трек', 'рок', 'поп', 'рэп', 'хип-хоп',
      'anime', 'аниме', 'cartoon', 'мульт', 'анимац',
      'game', 'игр', 'книг', 'book',
    ],
    criteria: {
      quality: {
        ru: 'Картинка, звук, продакшн, монтаж, графика или игровой процесс',
        en: 'Visuals, sound, production craft, editing, or core gameplay feel',
      },
      emotion: {
        ru: 'Мурашки, драйв, смех, напряжение и сила эмоционального заряда',
        en: 'Chills, tension, hype, laughs, and emotional pull',
      },
      idea: {
        ru: 'Свежесть сюжета, сеттинга, звучания или авторской подачи',
        en: 'Originality of story, worldbuilding, sound, or artistic hook',
      },
      structure: {
        ru: 'Темп повествования, ритм сцен, кривая сложности и цельность',
        en: 'Pacing, scene flow, difficulty curve, and overall cohesion',
      },
      meaning: {
        ru: 'Подтекст, глубина персонажей, лор и детали, к которым возвращаешься',
        en: 'Subtext, character depth, lore, and details worth unpacking',
      },
      re_experience: {
        ru: 'Хочется ли пересмотреть, переслушать или пройти ещё раз',
        en: 'Replayability — wanting to rewatch, replay, or put on repeat',
      },
      impression: {
        ru: 'Личный вау-эффект и место в твоём персональном рейтинге',
        en: 'Personal wow-factor and lasting aftertaste',
      },
    },
  },
  food: {
    id: 'food',
    labelRu: 'Еда и напитки',
    labelEn: 'Food / Drinks',
    keywords: [
      'food', 'еда', 'кухн', 'блюд', 'фастфуд', 'рестор', 'кафе',
      'drink', 'напит', 'кофе', 'coffee', 'чай', 'tea', 'бар', 'пиво', 'коктейл', 'десерт', 'сладк',
    ],
    criteria: {
      quality: {
        ru: 'Свежесть ингредиентов, текстура, температура и мастерство кухни',
        en: 'Freshness, texture, temperature, and culinary execution',
      },
      emotion: {
        ru: 'Удовольствие с первого укуса или глотка, гастрономический уют',
        en: 'Pure delight from the first bite or sip and comfort vibe',
      },
      idea: {
        ru: 'Необычное сочетание вкусов, подача или авторский рецепт',
        en: 'Creative flavor pairing, plating, or signature recipe twist',
      },
      structure: {
        ru: 'Баланс соусов и слоёв, удобство подачи, размер порции',
        en: 'Ratio of components, portion balance, and ease of eating',
      },
      meaning: {
        ru: 'Аромат, послевкусие, аккуратность упаковки и внимание к мелочам',
        en: 'Aroma, aftertaste, packaging care, and fine culinary touches',
      },
      re_experience: {
        ru: 'Закажешь ли это снова и посоветуешь ли друзьям',
        en: 'Craving to order it again and recommend to friends',
      },
      impression: {
        ru: 'Насколько вкусно в целом и стоило ли своих денег',
        en: 'Overall flavor verdict and satisfaction for the price',
      },
    },
  },
  gear: {
    id: 'gear',
    labelRu: 'Гаджеты и одежда',
    labelEn: 'Gadgets / Apparel',
    keywords: [
      'gadget', 'гаджет', 'tech', 'техник', 'девайс', 'смартфон', 'наушник', 'ноут', 'клав', 'желез',
      'cloth', 'одежд', 'обув', 'кроссов', 'sneaker', 'бренд', 'аксессуар', 'вещ', 'шмот',
    ],
    criteria: {
      quality: {
        ru: 'Материалы, сборка, швы, экран/ткань и отсутствие люфтов',
        en: 'Materials, build finish, stitching, display/fabric, and zero creaks',
      },
      emotion: {
        ru: 'Тактильное удовольствие, стиль, силуэт и радость от владения',
        en: 'Tactile joy, aesthetic punch, and pride of daily ownership',
      },
      idea: {
        ru: 'Инженерная фишка, дизайн-код и выделяющийся характер вещи',
        en: 'Signature engineering, silhouette, and distinct design language',
      },
      structure: {
        ru: 'Эргономика, посадка, удобство кнопок/карманов и вес',
        en: 'Ergonomics, fit, intuitive controls, and comfortable weight',
      },
      meaning: {
        ru: 'Продуманность мелочей: фурнитура, разъёмы, комплект и износостойкость',
        en: 'Thoughtful touches: hardware, ports, kit, and long-term durability',
      },
      re_experience: {
        ru: 'Хочется ли носить или пользоваться каждый день без усталости',
        en: 'Daily-driver pull — keeping it in regular rotation',
      },
      impression: {
        ru: 'Итоговый баланс цены, стиля и реальной пользы',
        en: 'Holistic balance of price, style, and everyday utility',
      },
    },
  },
  places: {
    id: 'places',
    labelRu: 'Места и сервисы',
    labelEn: 'Places / Services',
    keywords: [
      'place', 'мест', 'локац', 'город', 'парк', 'бар', 'клуб', 'travel', 'путешеств',
      'service', 'сервис', 'app', 'прилож', 'сайт', 'платформ', 'доставк', 'подписк',
    ],
    criteria: {
      quality: {
        ru: 'Скорость и стабильность работы, чистота, уровень обслуживания',
        en: 'Service standard, cleanliness, speed, and reliability',
      },
      emotion: {
        ru: 'Атмосфера пространства, гостеприимство и настроение после визита',
        en: 'Atmosphere, hospitality, and how the space or UX makes you feel',
      },
      idea: {
        ru: 'Запоминающаяся концепция локации или польза идеи сервиса',
        en: 'Memorable venue concept or clarity of the service promise',
      },
      structure: {
        ru: 'Навигация, удобство сценариев, отсутствие очередей и хаоса',
        en: 'Wayfinding, smooth UX flows, wait times, and layout comfort',
      },
      meaning: {
        ru: 'Детали комфорта: свет, звук, поддержка, забота о госте',
        en: 'Comfort details: lighting, acoustics, support, and thoughtful care',
      },
      re_experience: {
        ru: 'Вернёшься ли сюда снова и позовёшь ли компанию',
        en: 'Desire to revisit and bring friends next time',
      },
      impression: {
        ru: 'Общее послевкусие от визита или пользовательского пути',
        en: 'Overall takeaway from the experience end-to-end',
      },
    },
  },
};

export function resolveCategoryHintGroup(categoryName = '', subcategoryName = '') {
  const haystack = `${String(categoryName || '')} ${String(subcategoryName || '')}`.toLowerCase();
  if (!haystack.trim()) return 'media';
  for (const group of Object.values(CATEGORY_CRITERIA_HINTS)) {
    if (group.keywords.some((kw) => haystack.includes(kw))) {
      return group.id;
    }
  }
  return 'media';
}

export function getCategoryCriteriaHints(groupOrCategory = 'media', subcategoryName = '') {
  const direct = CATEGORY_CRITERIA_HINTS[groupOrCategory];
  const group = direct || CATEGORY_CRITERIA_HINTS[resolveCategoryHintGroup(groupOrCategory, subcategoryName)];
  const isRu = localeStore.isRu.value;
  const criteria = {};
  for (const [key, entry] of Object.entries(group.criteria)) {
    criteria[key] = isRu ? entry.ru : entry.en;
  }
  return {
    id: group.id,
    label: isRu ? group.labelRu : group.labelEn,
    criteria,
  };
}

export const RANK_META = {
  dirt: {
    key: 'dirt',
    label: 'DIRT',
    edition: 'RAW EARTH',
    tierCode: 'T-06',
    bg: '#36281B',
    text: '#F2D8BE',
    range: '1.00 – 5.99',
    gif: '/img/dirt.gif',
    svg: '/img/dirt.svg',
    isDarkCard: false,
    sparkles: 0,
  },
  bronze: {
    key: 'bronze',
    label: 'BRONZE',
    edition: 'COPPER PRESS',
    tierCode: 'T-05',
    bg: '#8D5E38',
    text: '#FFF6EE',
    range: '6.00 – 10.99',
    gif: '/img/bronze.gif',
    svg: '/img/bronze.svg',
    isDarkCard: false,
    sparkles: 0,
  },
  silver: {
    key: 'silver',
    label: 'SILVER',
    edition: 'CHROME CUT',
    tierCode: 'T-04',
    bg: '#DBE4F3',
    text: '#0B1536',
    range: '11.00 – 15.49',
    gif: '/img/silver.gif',
    svg: '/img/silver.svg',
    isDarkCard: false,
    sparkles: 0,
  },
  gold: {
    key: 'gold',
    label: 'GOLD',
    edition: '24K FOIL',
    tierCode: 'T-03',
    bg: '#E6D370',
    text: '#0B1536',
    range: '15.50 – 19.49',
    gif: '/img/gold.gif',
    svg: '/img/gold.svg',
    isDarkCard: false,
    sparkles: 1,
  },
  platinum: {
    key: 'platinum',
    label: 'PLATINUM',
    edition: 'LIQUID CHROME',
    tierCode: 'T-02',
    bg: '#3D5675',
    text: '#E6F1FF',
    range: '19.50 – 22.99',
    gif: '/img/platinum.gif',
    svg: '/img/platinum.svg',
    isDarkCard: true,
    sparkles: 2,
  },
  diamond: {
    key: 'diamond',
    label: 'DIAMOND',
    edition: 'PRISM HOLO',
    tierCode: 'T-01',
    bg: '#D6EFEF',
    text: '#143335',
    range: '23.00 – 25.00',
    gif: '/img/diamond.gif',
    svg: '/img/diamond.svg',
    isDarkCard: true,
    sparkles: 3,
  },
};

export function getCriteriaConfig() {
  return CRITERIA_CONFIG.map((cfg) => ({
    ...cfg,
    label: t(`criteria.${cfg.key}.label`),
    hint: t(`criteria.${cfg.key}.hint`),
    details: t(`criteria.${cfg.key}.details`),
    formulaNote: t(`criteria.${cfg.key}.formulaNote`),
    scale: Array.isArray(tm(`criteria.${cfg.key}.scale`)) ? tm(`criteria.${cfg.key}.scale`) : [],
  }));
}

export function getCriteriaConfigForCategory(category = null) {
  const rawPreset = String(category?.rubric_preset || 'universal').toLowerCase();
  const preset = RUBRIC_PRESETS[rawPreset] || RUBRIC_PRESETS.universal;
  const customMap =
    category?.custom_criteria && typeof category.custom_criteria === 'object'
      ? category.custom_criteria
      : null;

  return CRITERIA_CONFIG.filter((cfg) => preset.criteriaKeys.includes(cfg.key)).map((cfg) => {
    const usePresetTexts = preset.id !== 'universal';
    const presetLabel = usePresetTexts ? t(`rubrics.presetCriteria.${preset.id}.${cfg.key}.label`) : '';
    const presetHint = usePresetTexts ? t(`rubrics.presetCriteria.${preset.id}.${cfg.key}.hint`) : '';

    let label =
      usePresetTexts && presetLabel && !presetLabel.startsWith('rubrics.')
        ? presetLabel
        : t(`criteria.${cfg.key}.label`);
    const hint =
      usePresetTexts && presetHint && !presetHint.startsWith('rubrics.')
        ? presetHint
        : t(`criteria.${cfg.key}.hint`);

    const customLabel = customMap?.[cfg.key];
    if (typeof customLabel === 'string' && customLabel.trim()) {
      label = customLabel.trim();
    }

    return {
      ...cfg,
      label,
      hint,
      details: t(`criteria.${cfg.key}.details`),
      formulaNote: t(`criteria.${cfg.key}.formulaNote`),
      scale: Array.isArray(tm(`criteria.${cfg.key}.scale`)) ? tm(`criteria.${cfg.key}.scale`) : [],
    };
  });
}

export function calculateRatingBreakdown(scores = {}) {
  let rawSum = 0;
  let penaltySum = 0;
  let activeMax = 0;
  let activeCount = 0;
  const rawPenalties = [];

  for (const cfg of CRITERIA_CONFIG) {
    const rawVal = scores?.[cfg.key];
    if (rawVal === null || rawVal === undefined || rawVal === '') continue;
    const num = Number(rawVal);
    if (!Number.isFinite(num) || num <= 0) continue;

    const val = Math.min(cfg.max, Math.max(cfg.min, num));
    activeCount += 1;
    activeMax += (cfg.key === 'impression' ? 10 : 5) * cfg.weight;
    rawSum += val * cfg.weight;

    if (val < 2) {
      const pRaw = (2 - val) * 2 * cfg.weight;
      penaltySum += pRaw;
      rawPenalties.push({ key: cfg.key, score: val, weight: cfg.weight, pRaw });
    }
  }

  if (activeCount === 0 || activeMax <= 0) {
    return {
      total: 0,
      raw: 0,
      penalty: 0,
      activeCount: 0,
      scale: 1,
      rank: 'dirt',
      penalties: [],
      isFloored: false,
    };
  }

  const scale = 25.0 / activeMax;
  const scaledRaw = rawSum * scale;
  const scaledPenalty = penaltySum * scale;
  const penalties = rawPenalties.map((entry) => ({
    key: entry.key,
    score: entry.score,
    weight: entry.weight,
    penalty: Number((entry.pRaw * scale).toFixed(2)),
  }));

  const raw = Number(scaledRaw.toFixed(2));
  const penalty = Number(scaledPenalty.toFixed(2));
  const diff = scaledRaw - scaledPenalty;
  const isFloored = diff < 1.0;
  const total = Number(Math.min(25.0, Math.max(1.0, diff)).toFixed(2));
  const rank = getRankFromScore(total);

  return { total, raw, penalty, activeCount, scale, rank, penalties, isFloored };
}

export function calculateRatingResult(scores = {}) {
  return calculateRatingBreakdown(scores).total;
}

export function getRankFromScore(score) {
  const val = Number(score);
  if (!Number.isFinite(val) || val <= 0) return 'dirt';
  if (val < 6.0) return 'dirt';
  if (val < 11.0) return 'bronze';
  if (val < 15.5) return 'silver';
  if (val < 19.5) return 'gold';
  if (val < 23.0) return 'platinum';
  return 'diamond';
}

export function getRankMeta(rankOrScore) {
  let base;
  if (typeof rankOrScore === 'string' && RANK_META[rankOrScore.toLowerCase()]) {
    base = RANK_META[rankOrScore.toLowerCase()];
  } else {
    base = RANK_META[getRankFromScore(rankOrScore)] || RANK_META.dirt;
  }

  return {
    ...base,
    label: t(`ranking.${base.key}.label`),
    edition: t(`ranking.${base.key}.edition`),
  };
}

export function getRankTiers() {
  return ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'].map((key) =>
    getRankMeta(key)
  );
}

export function formatScore(score) {
  const num = Number(score);
  if (score === null || score === undefined || !Number.isFinite(num)) {
    return '—';
  }
  return num.toFixed(2);
}
