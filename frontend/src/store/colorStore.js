import { reactive } from 'vue';
import { getContrastInk, getPastelColor, hexToRgba } from '@/utils/colors';

export const TIER_THEMES_LIGHT = {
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
    orb3: 'rgba(50, 224, 91, 0.30)',
    ring: 'conic-gradient(from 0deg, rgba(84, 240, 232, 0.52), rgba(154, 128, 255, 0.48), rgba(232, 166, 255, 0.44), rgba(50, 224, 91, 0.32), rgba(84, 240, 232, 0.52))',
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
    bgColor: '#F3F6FF',
    lightColor: '#E6EEFF',
    blockColor: '#FFFFFF',
    surfaceSoft: '#E6EEFF',
    accentColor: '#32E05B',
    accentHover: '#22CC4B',
    accentSoft: '#D9FCE2',
    logoColor: '#FF4D8D',
    barColor: '#32E05B',
    darkColor: '#0B1536',
    contrastInk: '#0B1536',
    mutedColor: '#33457A',
    orb1: 'rgba(50, 224, 91, 0.30)',
    orb2: 'rgba(22, 70, 206, 0.20)',
    orb3: 'rgba(255, 77, 141, 0.22)',
    ring: 'conic-gradient(from 0deg, rgba(50, 224, 91, 0.34), rgba(22, 70, 206, 0.26), rgba(255, 77, 141, 0.26), rgba(50, 224, 91, 0.34))',
  },
};

export const TIER_THEMES_DARK = {
  diamond: {
    bgColor: '#0C141C',
    lightColor: '#111C27',
    blockColor: '#142230',
    surfaceSoft: '#1B2D3E',
    accentColor: '#5AEAE2',
    accentHover: '#3DD8D0',
    accentSoft: '#16353B',
    logoColor: '#7FF6EE',
    barColor: '#5AEAE2',
    darkColor: '#ECF9FB',
    contrastInk: '#0C141C',
    mutedColor: '#99C5D4',
    orb1: 'rgba(90, 234, 226, 0.24)',
    orb2: 'rgba(154, 128, 255, 0.24)',
    orb3: 'rgba(61, 240, 102, 0.14)',
    ring: 'conic-gradient(from 0deg, rgba(90, 234, 226, 0.32), rgba(154, 128, 255, 0.28), rgba(232, 166, 255, 0.22), rgba(90, 234, 226, 0.32))',
  },
  platinum: {
    bgColor: '#0F1521',
    lightColor: '#141D2D',
    blockColor: '#182336',
    surfaceSoft: '#202E46',
    accentColor: '#7EB0EA',
    accentHover: '#639BDD',
    accentSoft: '#1C2E4A',
    logoColor: '#A9CDFA',
    barColor: '#7EB0EA',
    darkColor: '#EDF3FC',
    contrastInk: '#0F1521',
    mutedColor: '#9FB5D4',
    orb1: 'rgba(126, 176, 234, 0.24)',
    orb2: 'rgba(168, 188, 235, 0.20)',
    orb3: 'rgba(82, 124, 184, 0.22)',
    ring: 'conic-gradient(from 40deg, rgba(126, 176, 234, 0.28), rgba(206, 224, 250, 0.20), rgba(92, 134, 194, 0.24), rgba(126, 176, 234, 0.28))',
  },
  gold: {
    bgColor: '#17130B',
    lightColor: '#1F1A10',
    blockColor: '#251F13',
    surfaceSoft: '#312817',
    accentColor: '#F0C63D',
    accentHover: '#DFB224',
    accentSoft: '#3A2E12',
    logoColor: '#F7D76B',
    barColor: '#F0C63D',
    darkColor: '#FCF4DC',
    contrastInk: '#17130B',
    mutedColor: '#D4BE88',
    orb1: 'rgba(240, 198, 61, 0.24)',
    orb2: 'rgba(242, 152, 62, 0.18)',
    orb3: 'rgba(255, 235, 136, 0.16)',
    ring: 'conic-gradient(from 20deg, rgba(240, 198, 61, 0.28), rgba(240, 148, 56, 0.20), rgba(255, 238, 150, 0.22), rgba(240, 198, 61, 0.28))',
  },
  silver: {
    bgColor: '#12151C',
    lightColor: '#181C25',
    blockColor: '#1D222D',
    surfaceSoft: '#262D3B',
    accentColor: '#A8BDD6',
    accentHover: '#8FA8C7',
    accentSoft: '#253042',
    logoColor: '#C8DAEE',
    barColor: '#A8BDD6',
    darkColor: '#EEF3F9',
    contrastInk: '#12151C',
    mutedColor: '#A4B3C7',
    orb1: 'rgba(168, 189, 214, 0.22)',
    orb2: 'rgba(208, 220, 238, 0.18)',
    orb3: 'rgba(130, 154, 186, 0.18)',
    ring: 'conic-gradient(from 60deg, rgba(168, 189, 214, 0.24), rgba(226, 235, 247, 0.18), rgba(128, 150, 182, 0.20), rgba(168, 189, 214, 0.24))',
  },
  bronze: {
    bgColor: '#18110D',
    lightColor: '#211812',
    blockColor: '#271C15',
    surfaceSoft: '#34251C',
    accentColor: '#E09B64',
    accentHover: '#C98249',
    accentSoft: '#3C2518',
    logoColor: '#EBB07F',
    barColor: '#E09B64',
    darkColor: '#FBF0E6',
    contrastInk: '#18110D',
    mutedColor: '#D1A98C',
    orb1: 'rgba(224, 155, 100, 0.22)',
    orb2: 'rgba(240, 188, 138, 0.16)',
    orb3: 'rgba(166, 94, 48, 0.20)',
    ring: 'conic-gradient(from 10deg, rgba(224, 155, 100, 0.26), rgba(244, 196, 146, 0.18), rgba(164, 92, 46, 0.20), rgba(224, 155, 100, 0.26))',
  },
  dirt: {
    bgColor: '#15120F',
    lightColor: '#1D1915',
    blockColor: '#231E19',
    surfaceSoft: '#2F2821',
    accentColor: '#C4A07E',
    accentHover: '#AE8967',
    accentSoft: '#342A20',
    logoColor: '#D6B89A',
    barColor: '#C4A07E',
    darkColor: '#F2EAE1',
    contrastInk: '#15120F',
    mutedColor: '#BBA997',
    orb1: 'rgba(196, 160, 126, 0.20)',
    orb2: 'rgba(186, 152, 120, 0.16)',
    orb3: 'rgba(104, 78, 56, 0.22)',
    ring: 'conic-gradient(from 90deg, rgba(196, 160, 126, 0.22), rgba(196, 166, 136, 0.16), rgba(102, 74, 52, 0.20), rgba(196, 160, 126, 0.22))',
  },
  unrated: {
    bgColor: '#0A1330',
    lightColor: '#101D47',
    blockColor: '#101D47',
    surfaceSoft: '#16265C',
    accentColor: '#3DF066',
    accentHover: '#2AD953',
    accentSoft: '#113826',
    logoColor: '#FF5C97',
    barColor: '#3DF066',
    darkColor: '#F5F8FF',
    contrastInk: '#08112B',
    mutedColor: '#A8B9E8',
    orb1: 'rgba(61, 240, 102, 0.20)',
    orb2: 'rgba(22, 70, 206, 0.26)',
    orb3: 'rgba(255, 92, 151, 0.18)',
    ring: 'conic-gradient(from 0deg, rgba(61, 240, 102, 0.24), rgba(255, 92, 151, 0.20), rgba(22, 70, 206, 0.24), rgba(61, 240, 102, 0.24))',
  },
};

export const TIER_THEMES = TIER_THEMES_LIGHT;

export const DEFAULT_PALETTE_LIGHT = {
  ...TIER_THEMES_LIGHT.unrated,
  tierKey: 'unrated',
  isDynamic: false,
};

export const DEFAULT_PALETTE_DARK = {
  ...TIER_THEMES_DARK.unrated,
  tierKey: 'unrated',
  isDynamic: false,
};

export const DEFAULT_PALETTE = DEFAULT_PALETTE_LIGHT;

function isDarkModeActive() {
  if (typeof document === 'undefined') return false;
  return document.documentElement.dataset.theme === 'dark';
}

function getDefaultPaletteForCurrentTheme() {
  return isDarkModeActive() ? DEFAULT_PALETTE_DARK : DEFAULT_PALETTE_LIGHT;
}

export function getTierTheme(tierKey = 'unrated') {
  const map = isDarkModeActive() ? TIER_THEMES_DARK : TIER_THEMES_LIGHT;
  return map[tierKey] || map.unrated;
}

/**
 * Syncs tier chrome and semantic surface/outline tokens onto root CSS custom properties.
 */
export function syncTierCssVars(theme = getDefaultPaletteForCurrentTheme(), isDynamic = false) {
  if (typeof document === 'undefined') return;
  const dark = isDarkModeActive();
  const fallback = dark ? DEFAULT_PALETTE_DARK : DEFAULT_PALETTE_LIGHT;
  const style = document.documentElement.style;

  style.setProperty('--tier-bg', theme.bgColor || fallback.bgColor);
  style.setProperty('--tier-light', theme.lightColor || fallback.lightColor);
  style.setProperty('--tier-surface', theme.blockColor || fallback.blockColor);
  style.setProperty('--tier-surface-soft', theme.surfaceSoft || fallback.surfaceSoft);
  style.setProperty('--tier-accent', theme.accentColor || fallback.accentColor);
  style.setProperty('--tier-accent-hover', theme.accentHover || fallback.accentHover);
  style.setProperty('--tier-accent-soft', theme.accentSoft || fallback.accentSoft);
  style.setProperty('--tier-logo', theme.logoColor || fallback.logoColor);
  style.setProperty('--tier-bar', theme.barColor || fallback.barColor);
  style.setProperty('--tier-ink', theme.darkColor || fallback.darkColor);
  style.setProperty('--tier-contrast-ink', theme.contrastInk || fallback.contrastInk);
  style.setProperty('--tier-muted', theme.mutedColor || fallback.mutedColor);

  if (dark) {
    style.setProperty('--kr-surface', isDynamic ? theme.blockColor || '#101D47' : '#101D47');
    style.setProperty(
      '--kr-surface-soft',
      isDynamic ? theme.surfaceSoft || '#16265C' : '#16265C'
    );
    style.setProperty(
      '--kr-surface-elevated',
      isDynamic ? theme.surfaceSoft || '#1B2F6E' : '#1B2F6E'
    );
    style.setProperty(
      '--kr-outline',
      isDynamic && theme.darkColor
        ? hexToRgba(theme.darkColor, 0.28)
        : 'rgba(245, 248, 255, 0.28)'
    );
    style.setProperty('--kr-shadow', '#040818');
    style.setProperty('--kr-crimson', '#FF5C97');
    style.setProperty('--kr-crimson-ink', '#FF78AA');
    style.setProperty('--kr-danger-bg', '#3E142B');
    style.setProperty('--kr-skeleton', '#1B2D66');
  } else {
    style.setProperty('--kr-surface', '#FFFFFF');
    style.setProperty(
      '--kr-surface-soft',
      isDynamic ? theme.surfaceSoft || '#E6EEFF' : '#E6EEFF'
    );
    style.setProperty('--kr-surface-elevated', '#FFFFFF');
    style.setProperty('--kr-outline', theme.darkColor || '#0B1536');
    style.setProperty('--kr-shadow', theme.darkColor || '#0B1536');
    style.setProperty('--kr-crimson', '#FF4D8D');
    style.setProperty('--kr-crimson-ink', '#D9266B');
    style.setProperty('--kr-danger-bg', '#FFE2EC');
    style.setProperty('--kr-skeleton', '#D7E2FF');
  }
}

const initialPalette = getDefaultPaletteForCurrentTheme();
syncTierCssVars(initialPalette, false);

export const colorStore = reactive({ ...initialPalette });

export function applyTierTheme(tierKey = 'unrated') {
  const map = isDarkModeActive() ? TIER_THEMES_DARK : TIER_THEMES_LIGHT;
  const normalized = map[tierKey] ? tierKey : 'unrated';
  const theme = map[normalized];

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

  syncTierCssVars(theme, true);
  if (typeof document !== 'undefined') {
    document.body.style.backgroundColor = theme.bgColor;
  }
}

export function applyVibrantPalette(palette) {
  if (!palette) {
    resetColors();
    return;
  }

  const darkMode = isDarkModeActive();
  const vibrantHex =
    palette.Vibrant?.hex || palette.LightVibrant?.hex || (darkMode ? '#3DF066' : '#32E05B');
  const contrast = getContrastInk(vibrantHex);

  if (darkMode) {
    const baseDark = DEFAULT_PALETTE_DARK;
    colorStore.bgColor = baseDark.bgColor;
    colorStore.lightColor = baseDark.lightColor;
    colorStore.blockColor = baseDark.blockColor;
    colorStore.surfaceSoft = baseDark.surfaceSoft;
    colorStore.accentColor = vibrantHex;
    colorStore.accentHover = vibrantHex;
    colorStore.accentSoft = hexToRgba(vibrantHex, 0.22);
    colorStore.logoColor = palette.LightVibrant?.hex || '#FF5C97';
    colorStore.barColor = vibrantHex;
    colorStore.darkColor = baseDark.darkColor;
    colorStore.contrastInk = contrast;
    colorStore.mutedColor = baseDark.mutedColor;
    colorStore.isDynamic = true;

    syncTierCssVars(colorStore, true);
    if (typeof document !== 'undefined') {
      document.body.style.backgroundColor = baseDark.bgColor;
    }
    return;
  }

  const darkHex = palette.DarkVibrant?.hex || palette.DarkMuted?.hex || '#0B1536';
  const lightHex = palette.LightVibrant?.hex || palette.LightMuted?.hex || '#E6EEFF';
  const mutedHex = palette.Muted?.hex || palette.Vibrant?.hex || '#E6EEFF';

  const pastelLight = getPastelColor(lightHex, 0.86, 0.58);
  const pastelBlock = getPastelColor(mutedHex, 0.82, 0.55);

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

  syncTierCssVars(colorStore, true);
  if (typeof document !== 'undefined') {
    document.body.style.backgroundColor = hexToRgba(pastelLight, 0.72);
  }
}

export function resetColors() {
  const def = getDefaultPaletteForCurrentTheme();
  Object.assign(colorStore, def);
  syncTierCssVars(def, false);
  if (typeof document !== 'undefined') {
    document.body.style.backgroundColor = def.bgColor;
  }
}

export function refreshActiveTheme() {
  if (colorStore.isDynamic) {
    applyTierTheme(colorStore.tierKey || 'unrated');
  } else {
    resetColors();
  }
}
