import { t } from '@/i18n';

export const CRITERIA_CONFIG = [
  { key: 'idea', label: 'Idea', weight: 0.8, min: 1, max: 5, hint: 'Originality of concept & hook' },
  { key: 'quality', label: 'Quality', weight: 1.0, min: 1, max: 5, hint: 'Craft, polish & technical execution' },
  { key: 'emotion', label: 'Emotion', weight: 0.6, min: 1, max: 5, hint: 'Gut punch & emotional resonance' },
  { key: 'structure', label: 'Structure', weight: 0.85, min: 1, max: 5, hint: 'Pacing, flow & cohesion' },
  { key: 'meaning', label: 'Meaning', weight: 0.85, min: 1, max: 5, hint: 'Depth, themes & staying power' },
  { key: 're_experience', label: 'Re-experience', weight: 0.5, min: 1, max: 5, hint: 'Want to come back to it again' },
  { key: 'impression', label: 'Impression', weight: 0.2, min: 1, max: 10, hint: 'Overall gut feeling & impression' },
];

export const RANK_META = {
  dirt: {
    key: 'dirt',
    label: 'DIRT',
    edition: 'RAW EARTH',
    tierCode: 'T-06',
    bg: '#36281B',
    text: '#F2D8BE',
    range: '4.80 – 5.00',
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
    range: '5.01 – 10.00',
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
    range: '10.01 – 15.00',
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
    range: '15.01 – 19.00',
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
    range: '19.01 – 22.00',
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
    range: '22.01 – 25.00',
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
  }));
}

export function calculateRatingResult(scores = {}) {
  const idea = Number(scores.idea || 1);
  const quality = Number(scores.quality || 1);
  const emotion = Number(scores.emotion || 1);
  const structure = Number(scores.structure || 1);
  const meaning = Number(scores.meaning || 1);
  const reExperience = Number(scores.re_experience || 1);
  const impression = Number(scores.impression || 1);

  const raw =
    0.8 * idea +
    1.0 * quality +
    0.6 * emotion +
    0.85 * structure +
    0.85 * meaning +
    0.5 * reExperience +
    0.2 * impression;

  return Number(raw.toFixed(2));
}

export function getRankFromScore(score) {
  const val = Number(score);
  if (!Number.isFinite(val) || val <= 0) return 'dirt';
  if (val <= 5) return 'dirt';
  if (val <= 10) return 'bronze';
  if (val <= 15) return 'silver';
  if (val <= 19) return 'gold';
  if (val <= 22) return 'platinum';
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
