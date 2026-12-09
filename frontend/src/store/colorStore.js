import { reactive } from 'vue';
import { getContrastInk, getPastelColor, hexToRgba } from '@/utils/colors';

export const TIER_THEMES = {
  diamond: {
    bgColor: '#E9F4FA',
    lightColor: '#E6F2FA',
    blockColor: '#ECF9FB',
    surfaceSoft: '#DFF4F7',
    accentColor: '#5AEAE2',
    accentHover: '#3DD8D0',
    accentSoft: '#CCF8F5',
    logoColor: '#097570',
    barColor: '#1EB5B0',
    darkColor: '#13162D',
    contrastInk: '#13162D',
    mutedColor: '#2A3958',
    orb1: 'rgba(84, 240, 232, 0.56)',
    orb2: 'rgba(154, 128, 255, 0.50)',
    orb3: 'rgba(163, 216, 66, 0.34)',
    ring: 'conic-gradient(from 0deg, rgba(84, 240, 232, 0.52), rgba(154, 128, 255, 0.48), rgba(232, 166, 255, 0.44), rgba(163, 216, 66, 0.36), rgba(84, 240, 232, 0.52))',
  },
  platinum: {
    bgColor: '#ECF2FA',
    lightColor: '#E7EFF8',
    blockColor: '#F0F6FD',
    surfaceSoft: '#E2ECF8',
    accentColor: '#7EB0EA',
    accentHover: '#639BDD',
    accentSoft: '#D4E6FA',
    logoColor: '#315C94',
    barColor: '#4873A8',
    darkColor: '#172336',
    contrastInk: '#121D2E',
    mutedColor: '#354B6B',
    orb1: 'rgba(120, 176, 242, 0.54)',
    orb2: 'rgba(168, 188, 235, 0.50)',
    orb3: 'rgba(82, 124, 184, 0.34)',
    ring: 'conic-gradient(from 40deg, rgba(130, 184, 246, 0.50), rgba(206, 224, 250, 0.46), rgba(92, 134, 194, 0.42), rgba(130, 184, 246, 0.50))',
  },
  gold: {
    bgColor: '#FBF5E2',
    lightColor: '#FAF2DA',
    blockColor: '#FFF9E5',
    surfaceSoft: '#F8ECC4',
    accentColor: '#F0C63D',
    accentHover: '#DFB224',
    accentSoft: '#FCEEB5',
    logoColor: '#8A5B00',
    barColor: '#CF9312',
    darkColor: '#3B2806',
    contrastInk: '#2C1D04',
    mutedColor: '#664914',
    orb1: 'rgba(248, 206, 72, 0.58)',
    orb2: 'rgba(242, 152, 62, 0.44)',
    orb3: 'rgba(255, 235, 136, 0.52)',
    ring: 'conic-gradient(from 20deg, rgba(248, 206, 72, 0.54), rgba(240, 148, 56, 0.44), rgba(255, 238, 150, 0.52), rgba(248, 206, 72, 0.54))',
  },
  silver: {
    bgColor: '#F0F4F9',
    lightColor: '#EBF0F7',
    blockColor: '#F6F9FD',
    surfaceSoft: '#E4ECF5',
    accentColor: '#A8BDD6',
    accentHover: '#8FA8C7',
    accentSoft: '#DCE6F2',
    logoColor: '#475C78',
    barColor: '#5B708E',
    darkColor: '#1F2A3A',
    contrastInk: '#1A2433',
    mutedColor: '#465870',
    orb1: 'rgba(168, 190, 220, 0.54)',
    orb2: 'rgba(208, 220, 238, 0.56)',
    orb3: 'rgba(130, 154, 186, 0.36)',
    ring: 'conic-gradient(from 60deg, rgba(168, 190, 220, 0.48), rgba(226, 235, 247, 0.50), rgba(128, 150, 182, 0.40), rgba(168, 190, 220, 0.48))',
  },
  bronze: {
    bgColor: '#FAF0E6',
    lightColor: '#F7E9DC',
    blockColor: '#FDF5ED',
    surfaceSoft: '#F2DEC9',
    accentColor: '#D9945E',
    accentHover: '#C57D46',
    accentSoft: '#F3D7BE',
    logoColor: '#944D22',
    barColor: '#A85F32',
    darkColor: '#3D2212',
    contrastInk: '#2A1508',
    mutedColor: '#693F26',
    orb1: 'rgba(222, 142, 84, 0.50)',
    orb2: 'rgba(240, 188, 138, 0.48)',
    orb3: 'rgba(166, 94, 48, 0.34)',
    ring: 'conic-gradient(from 10deg, rgba(222, 142, 84, 0.48), rgba(244, 196, 146, 0.46), rgba(164, 92, 46, 0.38), rgba(222, 142, 84, 0.48))',
  },
  dirt: {
    bgColor: '#F2EAE1',
    lightColor: '#ECE2D7',
    blockColor: '#F7F1EA',
    surfaceSoft: '#E8DCCF',
    accentColor: '#B89574',
    accentHover: '#A37F5D',
    accentSoft: '#E2D1BF',
    logoColor: '#6E4D32',
    barColor: '#73533A',
    darkColor: '#2E2015',
    contrastInk: '#24170D',
    mutedColor: '#594230',
    orb1: 'rgba(154, 118, 88, 0.44)',
    orb2: 'rgba(186, 152, 120, 0.44)',
    orb3: 'rgba(104, 78, 56, 0.32)',
    ring: 'conic-gradient(from 90deg, rgba(154, 118, 88, 0.42), rgba(196, 166, 136, 0.38), rgba(102, 74, 52, 0.36), rgba(154, 118, 88, 0.42))',
  },
  unrated: {
    bgColor: '#FFFBFB',
    lightColor: '#FAF3EE',
    blockColor: '#FAF3EE',
    surfaceSoft: '#FAF3EE',
    accentColor: '#A3D842',
    accentHover: '#8FC837',
    accentSoft: '#E6F4C7',
    logoColor: '#A8362C',
    barColor: '#A3D842',
    darkColor: '#240A07',
    contrastInk: '#240A07',
    mutedColor: '#4E140E',
    orb1: 'rgba(163, 216, 66, 0.34)',
    orb2: 'rgba(244, 210, 198, 0.44)',
    orb3: 'rgba(168, 54, 44, 0.16)',
    ring: 'conic-gradient(from 0deg, rgba(163, 216, 66, 0.34), rgba(244, 210, 198, 0.36), rgba(163, 216, 66, 0.28))',
  },
};

export const DEFAULT_PALETTE = {
  bgColor: '#FFFBFB',
  lightColor: '#FAF3EE',
  blockColor: '#FAF3EE',
  surfaceSoft: '#FAF3EE',
  accentColor: '#A3D842',
  accentHover: '#8FC837',
  accentSoft: '#E6F4C7',
  logoColor: '#A8362C',
  barColor: '#A3D842',
  darkColor: '#240A07',
  contrastInk: '#240A07',
  mutedColor: '#4E140E',
  tierKey: 'unrated',
  orb1: TIER_THEMES.unrated.orb1,
  orb2: TIER_THEMES.unrated.orb2,
  orb3: TIER_THEMES.unrated.orb3,
  ring: TIER_THEMES.unrated.ring,
  isDynamic: false,
};

/**
 * Syncs tier chrome and interactive control tokens onto root CSS custom properties.
 */
export function syncTierCssVars(theme = DEFAULT_PALETTE) {
  if (typeof document === 'undefined') return;
  const style = document.documentElement.style;
  style.setProperty('--tier-bg', theme.bgColor || DEFAULT_PALETTE.bgColor);
  style.setProperty('--tier-light', theme.lightColor || DEFAULT_PALETTE.lightColor);
  style.setProperty('--tier-surface', theme.blockColor || DEFAULT_PALETTE.blockColor);
  style.setProperty('--tier-surface-soft', theme.surfaceSoft || DEFAULT_PALETTE.surfaceSoft);
  style.setProperty('--tier-accent', theme.accentColor || DEFAULT_PALETTE.accentColor);
  style.setProperty('--tier-accent-hover', theme.accentHover || DEFAULT_PALETTE.accentHover);
  style.setProperty('--tier-accent-soft', theme.accentSoft || DEFAULT_PALETTE.accentSoft);
  style.setProperty('--tier-logo', theme.logoColor || DEFAULT_PALETTE.logoColor);
  style.setProperty('--tier-bar', theme.barColor || DEFAULT_PALETTE.barColor);
  style.setProperty('--tier-ink', theme.darkColor || DEFAULT_PALETTE.darkColor);
  style.setProperty('--tier-contrast-ink', theme.contrastInk || DEFAULT_PALETTE.contrastInk);
  style.setProperty('--tier-muted', theme.mutedColor || DEFAULT_PALETTE.mutedColor);
}

syncTierCssVars(DEFAULT_PALETTE);

export const colorStore = reactive({ ...DEFAULT_PALETTE });

export function applyTierTheme(tierKey = 'unrated') {
  const normalized = TIER_THEMES[tierKey] ? tierKey : 'unrated';
  const theme = TIER_THEMES[normalized];

  colorStore.bgColor = theme.bgColor;
  colorStore.lightColor = theme.lightColor;
  colorStore.blockColor = theme.blockColor;
  colorStore.surfaceSoft = theme.surfaceSoft;
  colorStore.accentColor = theme.accentColor;
  colorStore.accentHover = theme.accentHover;
  colorStore.accentSoft = theme.accentSoft;
  colorStore.logoColor = theme.logoColor;
  colorStore.barColor = theme.barColor;
  colorStore.darkColor = theme.darkColor;
  colorStore.contrastInk = theme.contrastInk;
  colorStore.mutedColor = theme.mutedColor;
  colorStore.tierKey = normalized;
  colorStore.orb1 = theme.orb1;
  colorStore.orb2 = theme.orb2;
  colorStore.orb3 = theme.orb3;
  colorStore.ring = theme.ring;
  colorStore.isDynamic = true;

  syncTierCssVars(theme);
  if (typeof document !== 'undefined') {
    document.body.style.backgroundColor = theme.bgColor;
  }
}

export function applyVibrantPalette(palette) {
  if (!palette) {
    resetColors();
    return;
  }

  const vibrantHex = palette.Vibrant?.hex || palette.LightVibrant?.hex || '#A3D842';
  const darkHex = palette.DarkVibrant?.hex || palette.DarkMuted?.hex || '#240A07';
  const lightHex = palette.LightVibrant?.hex || palette.LightMuted?.hex || '#FAF3EE';
  const mutedHex = palette.Muted?.hex || palette.Vibrant?.hex || '#FAF3EE';

  const pastelLight = getPastelColor(lightHex, 0.86, 0.58);
  const pastelBlock = getPastelColor(mutedHex, 0.82, 0.55);
  const contrast = getContrastInk(vibrantHex);

  colorStore.bgColor = pastelLight;
  colorStore.lightColor = pastelLight;
  colorStore.blockColor = pastelBlock;
  colorStore.surfaceSoft = pastelBlock;
  colorStore.accentColor = vibrantHex;
  colorStore.accentHover = vibrantHex;
  colorStore.accentSoft = pastelBlock;
  colorStore.logoColor = darkHex;
  colorStore.barColor = vibrantHex;
  colorStore.darkColor = darkHex;
  colorStore.contrastInk = contrast;
  colorStore.mutedColor = darkHex;
  colorStore.isDynamic = true;

  syncTierCssVars(colorStore);
  if (typeof document !== 'undefined') {
    document.body.style.backgroundColor = hexToRgba(pastelLight, 0.72);
  }
}

export function resetColors() {
  Object.assign(colorStore, DEFAULT_PALETTE);
  syncTierCssVars(DEFAULT_PALETTE);
  if (typeof document !== 'undefined') {
    document.body.style.backgroundColor = DEFAULT_PALETTE.bgColor;
  }
}
