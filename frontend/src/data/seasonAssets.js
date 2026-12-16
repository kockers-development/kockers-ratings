export const SEASON_TROPHY_TIERS = [
  {
    key: 'SEASON_CHAMPION',
    shortLabel: '#1',
    labelRu: 'Чемпион сезона',
    labelEn: 'Season Champion',
    badgeBg: '#F4D35E',
    badgeText: '#0B1536',
    rimHex: '#FFE47A',
    emissiveBoost: 1.35,
    particleCount: 14,
  },
  {
    key: 'TOP_2',
    shortLabel: '#2',
    labelRu: 'Топ-2 сезона',
    labelEn: 'Top 2',
    badgeBg: '#D6E6FF',
    badgeText: '#0B1536',
    rimHex: '#B6D4FF',
    emissiveBoost: 1.12,
    particleCount: 9,
  },
  {
    key: 'TOP_3',
    shortLabel: '#3',
    labelRu: 'Топ-3 сезона',
    labelEn: 'Top 3',
    badgeBg: '#E39B6D',
    badgeText: '#0B1536',
    rimHex: '#EEA875',
    emissiveBoost: 0.95,
    particleCount: 6,
  },
  {
    key: 'SEASON_ELITE',
    shortLabel: 'ELITE',
    labelRu: 'Элита сезона',
    labelEn: 'Season Elite',
    badgeBg: '#32E05B',
    badgeText: '#0B1536',
    rimHex: '#63F286',
    emissiveBoost: 0.85,
    particleCount: 4,
  },
  {
    key: 'FINISHER',
    shortLabel: 'FIN',
    labelRu: 'Финишёр сезона',
    labelEn: 'Finisher',
    badgeBg: '#E6EEFF',
    badgeText: '#0B1536',
    rimHex: '#9EB8EA',
    emissiveBoost: 0.65,
    particleCount: 0,
  },
];

export function getTrophyTierMeta(tierKey) {
  const key = String(tierKey || 'SEASON_CHAMPION').toUpperCase();
  return (
    SEASON_TROPHY_TIERS.find((t) => t.key === key) || SEASON_TROPHY_TIERS[0]
  );
}

const RAW_SEASONS = [
  // ===== 2027 =====
  {
    code: 'WINTER_2027',
    year: 2027,
    season: 'winter',
    stamp: "WINTER '27",
    titleRu: 'Зима 2027',
    titleEn: 'Winter 2027',
    trophyNameRu: 'Ледяной обелиск',
    trophyNameEn: 'Glacial Obelisk',
    archetype: 'obelisk',
    palette: {
      primary: '#72F2EB',
      secondary: '#1B5CE0',
      emissive: '#38F2FF',
      metal: '#E2F5FF',
      bgDark: '#0A1E3D',
      textLight: '#E8FCFF',
      foilGradient: 'linear-gradient(135deg, #98FFF8 0%, #50B6FF 48%, #1646CE 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.38, tiltZ: 0.25, hasHandles: false, handleStyle: 'none', ringType: 'halo', crestType: 'shard' },
    sticker: {
      shape: 'diamond',
      iconKind: 'snowflake',
      foilGradient: 'linear-gradient(135deg, #A4FBF4 0%, #4E9BFF 52%, #E1EFFF 100%)',
      mottoRu: 'Холодный расчёт',
      mottoEn: 'Zero Chill Bias',
    },
  },
  {
    code: 'SPRING_2027',
    year: 2027,
    season: 'spring',
    stamp: "SPRING '27",
    titleRu: 'Весна 2027',
    titleEn: 'Spring 2027',
    trophyNameRu: 'Кислотный баллон',
    trophyNameEn: 'Acid Spray Can',
    archetype: 'spray_can',
    palette: {
      primary: '#32E05B',
      secondary: '#FF4D8D',
      emissive: '#45FF72',
      metal: '#E8F0FF',
      bgDark: '#0F2922',
      textLight: '#E6FFEE',
      foilGradient: 'linear-gradient(135deg, #75FF95 0%, #32E05B 45%, #FF4D8D 100%)',
    },
    orbitStyle: { count: 1, tiltX: 0.55, tiltZ: -0.35, hasHandles: false, handleStyle: 'nozzle', ringType: 'spray', crestType: 'cap' },
    sticker: {
      shape: 'starburst',
      iconKind: 'spray',
      foilGradient: 'linear-gradient(135deg, #86F7A2 0%, #32E05B 55%, #FF6FA5 100%)',
      mottoRu: 'Свежий слой',
      mottoEn: 'Fresh Coat',
    },
  },
  {
    code: 'SUMMER_2027',
    year: 2027,
    season: 'summer',
    stamp: "SUMMER '27",
    titleRu: 'Лето 2027',
    titleEn: 'Summer 2027',
    trophyNameRu: 'Неоновая чаша',
    trophyNameEn: 'Solar Chalice',
    archetype: 'chalice',
    palette: {
      primary: '#FFD23F',
      secondary: '#FF5A36',
      emissive: '#FFBA08',
      metal: '#FFF1BD',
      bgDark: '#331A0A',
      textLight: '#FFF6D6',
      foilGradient: 'linear-gradient(135deg, #FFF08A 0%, #FFB703 50%, #FB5607 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.2, tiltZ: 0.45, hasHandles: true, handleStyle: 'classic', ringType: 'sun', crestType: 'flame' },
    sticker: {
      shape: 'oval',
      iconKind: 'sun',
      foilGradient: 'linear-gradient(135deg, #FFE875 0%, #FF9F1C 52%, #FF4D6D 100%)',
      mottoRu: 'Пиковая жара',
      mottoEn: 'Peak Heat',
    },
  },
  {
    code: 'AUTUMN_2027',
    year: 2027,
    season: 'autumn',
    stamp: "AUTUMN '27",
    titleRu: 'Осень 2027',
    titleEn: 'Autumn 2027',
    trophyNameRu: 'Корона зина',
    trophyNameEn: 'Zine Crown',
    archetype: 'crown',
    palette: {
      primary: '#FF4D8D',
      secondary: '#8F3BFF',
      emissive: '#FF5CA1',
      metal: '#FFE0EC',
      bgDark: '#260E2E',
      textLight: '#FFE6F2',
      foilGradient: 'linear-gradient(135deg, #FF99C2 0%, #FF4D8D 48%, #7B2CBF 100%)',
    },
    orbitStyle: { count: 1, tiltX: 0.15, tiltZ: 0.15, hasHandles: false, handleStyle: 'none', ringType: 'royal', crestType: 'spikes' },
    sticker: {
      shape: 'crest',
      iconKind: 'crown',
      foilGradient: 'linear-gradient(135deg, #FF7EB3 0%, #A960FF 55%, #FFB703 100%)',
      mottoRu: 'Сбор урожая',
      mottoEn: 'Heavy Crown',
    },
  },

  // ===== 2028 =====
  {
    code: 'WINTER_2028',
    year: 2028,
    season: 'winter',
    stamp: "WINTER '28",
    titleRu: 'Зима 2028',
    titleEn: 'Winter 2028',
    trophyNameRu: 'Хрустальная призма',
    trophyNameEn: 'Cryo Prism',
    archetype: 'prism',
    palette: {
      primary: '#9D8BFF',
      secondary: '#62F5EC',
      emissive: '#B49CFF',
      metal: '#EFF3FF',
      bgDark: '#161438',
      textLight: '#ECEBFF',
      foilGradient: 'linear-gradient(135deg, #A4FBF4 0%, #9D8BFF 52%, #E8B6FF 100%)',
    },
    orbitStyle: { count: 3, tiltX: 0.65, tiltZ: 0.5, hasHandles: false, handleStyle: 'none', ringType: 'gyro', crestType: 'octa' },
    sticker: {
      shape: 'hex',
      iconKind: 'prism',
      foilGradient: 'linear-gradient(135deg, #8CF3EC 0%, #8E82FF 52%, #F3B8FF 100%)',
      mottoRu: 'Грань истины',
      mottoEn: 'Refracted Truth',
    },
  },
  {
    code: 'SPRING_2028',
    year: 2028,
    season: 'spring',
    stamp: "SPRING '28",
    titleRu: 'Весна 2028',
    titleEn: 'Spring 2028',
    trophyNameRu: 'Био-спираль',
    trophyNameEn: 'Cyber Helix',
    archetype: 'helix',
    palette: {
      primary: '#00F5A0',
      secondary: '#00D9F5',
      emissive: '#29FFBE',
      metal: '#D9FFF5',
      bgDark: '#062B2B',
      textLight: '#D9FFF6',
      foilGradient: 'linear-gradient(135deg, #00F5A0 0%, #00D9F5 55%, #38B6FF 100%)',
    },
    orbitStyle: { count: 2, tiltX: -0.4, tiltZ: 0.32, hasHandles: false, handleStyle: 'double', ringType: 'dna', crestType: 'orb' },
    sticker: {
      shape: 'ticket',
      iconKind: 'helix',
      foilGradient: 'linear-gradient(135deg, #32E05B 0%, #00E5FF 55%, #B8FFD8 100%)',
      mottoRu: 'ДНК вкуса',
      mottoEn: 'Taste Helix',
    },
  },
  {
    code: 'SUMMER_2028',
    year: 2028,
    season: 'summer',
    stamp: "SUMMER '28",
    titleRu: 'Лето 2028',
    titleEn: 'Summer 2028',
    trophyNameRu: 'Базальтовый монолит',
    trophyNameEn: 'Volt Monolith',
    archetype: 'monolith',
    palette: {
      primary: '#FF7A00',
      secondary: '#262D47',
      emissive: '#FF9838',
      metal: '#CED7EC',
      bgDark: '#1C1612',
      textLight: '#FFEBD9',
      foilGradient: 'linear-gradient(135deg, #FFB56B 0%, #FF6B00 50%, #3E4C7A 100%)',
    },
    orbitStyle: { count: 1, tiltX: 0.12, tiltZ: -0.22, hasHandles: false, handleStyle: 'none', ringType: 'slab', crestType: 'beacon' },
    sticker: {
      shape: 'shield',
      iconKind: 'monolith',
      foilGradient: 'linear-gradient(135deg, #FF9E44 0%, #FF4D8D 55%, #243366 100%)',
      mottoRu: 'Чистый вес',
      mottoEn: 'Solid Slab',
    },
  },
  {
    code: 'AUTUMN_2028',
    year: 2028,
    season: 'autumn',
    stamp: "AUTUMN '28",
    titleRu: 'Осень 2028',
    titleEn: 'Autumn 2028',
    trophyNameRu: 'Уличный факел',
    trophyNameEn: 'Street Torch',
    archetype: 'torch',
    palette: {
      primary: '#FF3D5A',
      secondary: '#FFC845',
      emissive: '#FF5C74',
      metal: '#FFE6E9',
      bgDark: '#2E0F19',
      textLight: '#FFE4E8',
      foilGradient: 'linear-gradient(135deg, #FFD166 0%, #FF3D5A 52%, #9B1B30 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.25, tiltZ: 0.4, hasHandles: true, handleStyle: 'flare', ringType: 'ember', crestType: 'flame' },
    sticker: {
      shape: 'badge',
      iconKind: 'torch',
      foilGradient: 'linear-gradient(135deg, #FF6B6B 0%, #FFD93D 52%, #FF3D5A 100%)',
      mottoRu: 'Живой огонь',
      mottoEn: 'Keep It Lit',
    },
  },

  // ===== 2029 =====
  {
    code: 'WINTER_2029',
    year: 2029,
    season: 'winter',
    stamp: "WINTER '29",
    titleRu: 'Зима 2029',
    titleEn: 'Winter 2029',
    trophyNameRu: 'Алмазный шпиль',
    trophyNameEn: 'Diamond Spire',
    archetype: 'diamond_spire',
    palette: {
      primary: '#C2F8FF',
      secondary: '#4A7CFF',
      emissive: '#7CEEFF',
      metal: '#F2FCFF',
      bgDark: '#0D1C3D',
      textLight: '#EBFAFF',
      foilGradient: 'linear-gradient(135deg, #E2FDFF 0%, #64DFDF 48%, #5E60CE 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.5, tiltZ: -0.45, hasHandles: false, handleStyle: 'none', ringType: 'halo', crestType: 'spire' },
    sticker: {
      shape: 'diamond',
      iconKind: 'spire',
      foilGradient: 'linear-gradient(135deg, #B5F8FE 0%, #69A2FF 55%, #D0BFFF 100%)',
      mottoRu: 'Выше нуля',
      mottoEn: 'Subzero Apex',
    },
  },
  {
    code: 'SPRING_2029',
    year: 2029,
    season: 'spring',
    stamp: "SPRING '29",
    titleRu: 'Весна 2029',
    titleEn: 'Spring 2029',
    trophyNameRu: 'Лаймовая башня',
    trophyNameEn: 'Lime Tower',
    archetype: 'lime_tower',
    palette: {
      primary: '#A3F732',
      secondary: '#128C4A',
      emissive: '#B6FF4D',
      metal: '#EEFFD6',
      bgDark: '#13260A',
      textLight: '#F0FFD9',
      foilGradient: 'linear-gradient(135deg, #D9FF78 0%, #68E832 50%, #0F8B4D 100%)',
    },
    orbitStyle: { count: 3, tiltX: 0.22, tiltZ: 0.28, hasHandles: false, handleStyle: 'none', ringType: 'stack', crestType: 'antenna' },
    sticker: {
      shape: 'hex',
      iconKind: 'tower',
      foilGradient: 'linear-gradient(135deg, #C7FF66 0%, #32E05B 55%, #16A34A 100%)',
      mottoRu: 'Рост сигнала',
      mottoEn: 'Signal Bloom',
    },
  },
  {
    code: 'SUMMER_2029',
    year: 2029,
    season: 'summer',
    stamp: "SUMMER '29",
    titleRu: 'Лето 2029',
    titleEn: 'Summer 2029',
    trophyNameRu: 'Синт-пирамида',
    trophyNameEn: 'Synth Pyramid',
    archetype: 'synth_pyramid',
    palette: {
      primary: '#FF2E93',
      secondary: '#00E5FF',
      emissive: '#FF52A8',
      metal: '#FFDDF0',
      bgDark: '#23092C',
      textLight: '#FFE6F6',
      foilGradient: 'linear-gradient(135deg, #FF2E93 0%, #9E47FF 48%, #00E5FF 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.08, tiltZ: 0.08, hasHandles: false, handleStyle: 'none', ringType: 'horizon', crestType: 'sun' },
    sticker: {
      shape: 'starburst',
      iconKind: 'pyramid',
      foilGradient: 'linear-gradient(135deg, #FF3B9A 0%, #FFB703 48%, #00E5FF 100%)',
      mottoRu: 'Синт-волна',
      mottoEn: 'Outrun Grid',
    },
  },
  {
    code: 'AUTUMN_2029',
    year: 2029,
    season: 'autumn',
    stamp: "AUTUMN '29",
    titleRu: 'Осень 2029',
    titleEn: 'Autumn 2029',
    trophyNameRu: 'Наковальня вкуса',
    trophyNameEn: 'Iron Anvil',
    archetype: 'anvil',
    palette: {
      primary: '#E09F5A',
      secondary: '#7C4321',
      emissive: '#FFAB4C',
      metal: '#EBD7C3',
      bgDark: '#261810',
      textLight: '#FFF0DF',
      foilGradient: 'linear-gradient(135deg, #FFD29D 0%, #D9822B 52%, #5C2E14 100%)',
    },
    orbitStyle: { count: 1, tiltX: 0.4, tiltZ: -0.25, hasHandles: true, handleStyle: 'forged', ringType: 'spark', crestType: 'hammer' },
    sticker: {
      shape: 'shield',
      iconKind: 'anvil',
      foilGradient: 'linear-gradient(135deg, #F4C08A 0%, #BA6B32 55%, #4A2511 100%)',
      mottoRu: 'Закалено делом',
      mottoEn: 'Forged Taste',
    },
  },

  // ===== 2030 =====
  {
    code: 'WINTER_2030',
    year: 2030,
    season: 'winter',
    stamp: "WINTER '30",
    titleRu: 'Зима 2030',
    titleEn: 'Winter 2030',
    trophyNameRu: 'Крио-крыло',
    trophyNameEn: 'Cryo Wing',
    archetype: 'cryo_wing',
    palette: {
      primary: '#7EE8FA',
      secondary: '#5271FF',
      emissive: '#9DF0FF',
      metal: '#EBF8FF',
      bgDark: '#0D1B3E',
      textLight: '#E8F7FF',
      foilGradient: 'linear-gradient(135deg, #BDF4FF 0%, #63B3FF 50%, #3E54FF 100%)',
    },
    orbitStyle: { count: 2, tiltX: -0.32, tiltZ: 0.5, hasHandles: true, handleStyle: 'wings', ringType: 'aero', crestType: 'gem' },
    sticker: {
      shape: 'crest',
      iconKind: 'wing',
      foilGradient: 'linear-gradient(135deg, #9BF6FF 0%, #5390D9 52%, #7209B7 100%)',
      mottoRu: 'Над облаками',
      mottoEn: 'Cryo Flight',
    },
  },
  {
    code: 'SPRING_2030',
    year: 2030,
    season: 'spring',
    stamp: "SPRING '30",
    titleRu: 'Весна 2030',
    titleEn: 'Spring 2030',
    trophyNameRu: 'Хромовый кубок',
    trophyNameEn: 'Chrome Goblet',
    archetype: 'goblet',
    palette: {
      primary: '#5CF2B8',
      secondary: '#4568DC',
      emissive: '#6EFFCA',
      metal: '#F1F7FF',
      bgDark: '#0E242E',
      textLight: '#E6FFF6',
      foilGradient: 'linear-gradient(135deg, #C1FFE6 0%, #48E5A8 48%, #4C6EF5 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.25, tiltZ: -0.3, hasHandles: true, handleStyle: 'classic', ringType: 'halo', crestType: 'orb' },
    sticker: {
      shape: 'oval',
      iconKind: 'goblet',
      foilGradient: 'linear-gradient(135deg, #A3FFD6 0%, #38D399 52%, #5C7CFA 100%)',
      mottoRu: 'Жидкий хром',
      mottoEn: 'Liquid Bloom',
    },
  },
  {
    code: 'SUMMER_2030',
    year: 2030,
    season: 'summer',
    stamp: "SUMMER '30",
    titleRu: 'Лето 2030',
    titleEn: 'Summer 2030',
    trophyNameRu: 'Солнечная сфера',
    trophyNameEn: 'Solar Orb',
    archetype: 'solar_orb',
    palette: {
      primary: '#FFE047',
      secondary: '#FF4E50',
      emissive: '#FFE870',
      metal: '#FFF6CC',
      bgDark: '#2E140B',
      textLight: '#FFF8DB',
      foilGradient: 'linear-gradient(135deg, #FFF385 0%, #FF9E00 48%, #FF3B5C 100%)',
    },
    orbitStyle: { count: 3, tiltX: 0.58, tiltZ: 0.42, hasHandles: false, handleStyle: 'none', ringType: 'astrolabe', crestType: 'sun' },
    sticker: {
      shape: 'starburst',
      iconKind: 'orb',
      foilGradient: 'linear-gradient(135deg, #FFE66D 0%, #FF6B6B 52%, #FFA62B 100%)',
      mottoRu: 'Зенит 2030',
      mottoEn: 'Solar Zenith',
    },
  },
  {
    code: 'AUTUMN_2030',
    year: 2030,
    season: 'autumn',
    stamp: "AUTUMN '30",
    titleRu: 'Осень 2030',
    titleEn: 'Autumn 2030',
    trophyNameRu: 'Щит критика',
    trophyNameEn: 'Critic Shield',
    archetype: 'shield',
    palette: {
      primary: '#F75590',
      secondary: '#4338CA',
      emissive: '#FF70A4',
      metal: '#F7E7FF',
      bgDark: '#1F1135',
      textLight: '#FFEAF4',
      foilGradient: 'linear-gradient(135deg, #FF85B3 0%, #9D4EDD 52%, #3A0CA3 100%)',
    },
    orbitStyle: { count: 1, tiltX: 0.1, tiltZ: 0.25, hasHandles: false, handleStyle: 'none', ringType: 'aegis', crestType: 'chevron' },
    sticker: {
      shape: 'shield',
      iconKind: 'shield',
      foilGradient: 'linear-gradient(135deg, #FF6FA5 0%, #6C5CE7 55%, #1646CE 100%)',
      mottoRu: 'Честный щит',
      mottoEn: 'Zero Compromise',
    },
  },

  // ===== 2031 =====
  {
    code: 'WINTER_2031',
    year: 2031,
    season: 'winter',
    stamp: "WINTER '31",
    titleRu: 'Зима 2031',
    titleEn: 'Winter 2031',
    trophyNameRu: 'Колонна сияния',
    trophyNameEn: 'Aurora Pillar',
    archetype: 'aurora_pillar',
    palette: {
      primary: '#5CFFC2',
      secondary: '#9E6BFF',
      emissive: '#78FFD0',
      metal: '#E6FFF9',
      bgDark: '#0C1E2B',
      textLight: '#E8FFF7',
      foilGradient: 'linear-gradient(135deg, #64FFDA 0%, #48BFE3 45%, #B56BFF 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.44, tiltZ: -0.44, hasHandles: false, handleStyle: 'none', ringType: 'aurora', crestType: 'crystal' },
    sticker: {
      shape: 'ticket',
      iconKind: 'aurora',
      foilGradient: 'linear-gradient(135deg, #56CFE1 0%, #64DFDF 45%, #B5179E 100%)',
      mottoRu: 'Полярный луч',
      mottoEn: 'Aurora Borealis',
    },
  },
  {
    code: 'SPRING_2031',
    year: 2031,
    season: 'spring',
    stamp: "SPRING '31",
    titleRu: 'Весна 2031',
    titleEn: 'Spring 2031',
    trophyNameRu: 'Вольт-корона',
    trophyNameEn: 'Volt Crown',
    archetype: 'volt_crown',
    palette: {
      primary: '#D4FF29',
      secondary: '#00C2FF',
      emissive: '#E0FF5C',
      metal: '#F7FFE0',
      bgDark: '#162409',
      textLight: '#F7FFD6',
      foilGradient: 'linear-gradient(135deg, #EAFF6B 0%, #32E05B 50%, #00B4D8 100%)',
    },
    orbitStyle: { count: 2, tiltX: -0.25, tiltZ: 0.35, hasHandles: false, handleStyle: 'none', ringType: 'volt', crestType: 'bolt' },
    sticker: {
      shape: 'badge',
      iconKind: 'bolt',
      foilGradient: 'linear-gradient(135deg, #D9FF38 0%, #32E05B 52%, #00B4D8 100%)',
      mottoRu: 'Высокий заряд',
      mottoEn: 'High Voltage',
    },
  },
  {
    code: 'SUMMER_2031',
    year: 2031,
    season: 'summer',
    stamp: "SUMMER '31",
    titleRu: 'Лето 2031',
    titleEn: 'Summer 2031',
    trophyNameRu: 'Звезда миража',
    trophyNameEn: 'Mirage Star',
    archetype: 'mirage_star',
    palette: {
      primary: '#FF8A47',
      secondary: '#FF3E9D',
      emissive: '#FFA26B',
      metal: '#FFF0E6',
      bgDark: '#2E111E',
      textLight: '#FFECE6',
      foilGradient: 'linear-gradient(135deg, #FFC371 0%, #FF5F6D 50%, #C84B9E 100%)',
    },
    orbitStyle: { count: 3, tiltX: 0.62, tiltZ: -0.3, hasHandles: false, handleStyle: 'none', ringType: 'gyro', crestType: 'star' },
    sticker: {
      shape: 'starburst',
      iconKind: 'star',
      foilGradient: 'linear-gradient(135deg, #FFBA42 0%, #FF4D8D 55%, #A34BFF 100%)',
      mottoRu: 'Слепящий блеск',
      mottoEn: 'Mirage Shine',
    },
  },
  {
    code: 'AUTUMN_2031',
    year: 2031,
    season: 'autumn',
    stamp: "AUTUMN '31",
    titleRu: 'Осень 2031',
    titleEn: 'Autumn 2031',
    trophyNameRu: 'Кованая шестерня',
    trophyNameEn: 'Forged Gear',
    archetype: 'forged_gear',
    palette: {
      primary: '#F59E0B',
      secondary: '#475569',
      emissive: '#FBBF24',
      metal: '#E2E8F0',
      bgDark: '#1E1B18',
      textLight: '#FEF3C7',
      foilGradient: 'linear-gradient(135deg, #FDE68A 0%, #D97706 50%, #334155 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.35, tiltZ: 0.12, hasHandles: true, handleStyle: 'industrial', ringType: 'cog', crestType: 'bolt' },
    sticker: {
      shape: 'hex',
      iconKind: 'gear',
      foilGradient: 'linear-gradient(135deg, #FCD34D 0%, #EA580C 52%, #475569 100%)',
      mottoRu: 'Точный ход',
      mottoEn: 'Clockwork Craft',
    },
  },

  // ===== 2032 =====
  {
    code: 'WINTER_2032',
    year: 2032,
    season: 'winter',
    stamp: "WINTER '32",
    titleRu: 'Зима 2032',
    titleEn: 'Winter 2032',
    trophyNameRu: 'Ядро мерзлоты',
    trophyNameEn: 'Permafrost Core',
    archetype: 'permafrost_core',
    palette: {
      primary: '#A8F5FF',
      secondary: '#1D4ED8',
      emissive: '#C4FAFF',
      metal: '#F8FDFF',
      bgDark: '#091534',
      textLight: '#ECFCFF',
      foilGradient: 'linear-gradient(135deg, #D9FBFF 0%, #56B4FF 48%, #1E3A8A 100%)',
    },
    orbitStyle: { count: 3, tiltX: 0.72, tiltZ: 0.62, hasHandles: false, handleStyle: 'none', ringType: 'core', crestType: 'octa' },
    sticker: {
      shape: 'diamond',
      iconKind: 'core',
      foilGradient: 'linear-gradient(135deg, #CFFAFE 0%, #38BDF8 52%, #3B82F6 100%)',
      mottoRu: 'Вечный лёд',
      mottoEn: 'Absolute Zero',
    },
  },
  {
    code: 'SPRING_2032',
    year: 2032,
    season: 'spring',
    stamp: "SPRING '32",
    titleRu: 'Весна 2032',
    titleEn: 'Spring 2032',
    trophyNameRu: 'Био-грааль',
    trophyNameEn: 'Bio Grail',
    archetype: 'bio_grail',
    palette: {
      primary: '#3DF066',
      secondary: '#14B8A6',
      emissive: '#66FF88',
      metal: '#E6FFF0',
      bgDark: '#0A291F',
      textLight: '#E8FFF2',
      foilGradient: 'linear-gradient(135deg, #86EFAC 0%, #22C55E 48%, #0D9488 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.28, tiltZ: -0.38, hasHandles: true, handleStyle: 'organic', ringType: 'vine', crestType: 'leaf' },
    sticker: {
      shape: 'crest',
      iconKind: 'grail',
      foilGradient: 'linear-gradient(135deg, #6EE7B7 0%, #32E05B 52%, #0EA5E9 100%)',
      mottoRu: 'Свежий пульс',
      mottoEn: 'Living Pulse',
    },
  },
  {
    code: 'SUMMER_2032',
    year: 2032,
    season: 'summer',
    stamp: "SUMMER '32",
    titleRu: 'Лето 2032',
    titleEn: 'Summer 2032',
    trophyNameRu: 'Кольцо горизонта',
    trophyNameEn: 'Horizon Ring',
    archetype: 'horizon_ring',
    palette: {
      primary: '#FF5C97',
      secondary: '#FFD166',
      emissive: '#FF7AA8',
      metal: '#FFF2F7',
      bgDark: '#260E24',
      textLight: '#FFEBF3',
      foilGradient: 'linear-gradient(135deg, #FF70A6 0%, #FF9770 48%, #FFD670 100%)',
    },
    orbitStyle: { count: 2, tiltX: 0.5, tiltZ: 0.18, hasHandles: false, handleStyle: 'none', ringType: 'horizon', crestType: 'sun' },
    sticker: {
      shape: 'oval',
      iconKind: 'horizon',
      foilGradient: 'linear-gradient(135deg, #FF4D8D 0%, #FF9F1C 52%, #FFE66D 100%)',
      mottoRu: 'За горизонт',
      mottoEn: 'Beyond Horizon',
    },
  },
  {
    code: 'AUTUMN_2032',
    year: 2032,
    season: 'autumn',
    stamp: "AUTUMN '32",
    titleRu: 'Осень 2032',
    titleEn: 'Autumn 2032',
    trophyNameRu: 'Железный гребень',
    trophyNameEn: 'Iron Crest',
    archetype: 'iron_crest',
    palette: {
      primary: '#E2E8F0',
      secondary: '#EF4444',
      emissive: '#FF6B6B',
      metal: '#F8FAFC',
      bgDark: '#171A24',
      textLight: '#F1F5F9',
      foilGradient: 'linear-gradient(135deg, #F8FAFC 0%, #94A3B8 48%, #DC2626 100%)',
    },
    orbitStyle: { count: 1, tiltX: 0.2, tiltZ: -0.2, hasHandles: true, handleStyle: 'wings', ringType: 'crest', crestType: 'crown' },
    sticker: {
      shape: 'badge',
      iconKind: 'crest',
      foilGradient: 'linear-gradient(135deg, #E2E8F0 0%, #EF4444 52%, #1E293B 100%)',
      mottoRu: 'Финал пятилетки',
      mottoEn: 'Five-Year Apex',
    },
  },
];

export const SEASON_ASSETS = RAW_SEASONS.map((entry, idx) => ({
  ...entry,
  index: idx + 1,
  sticker: {
    ...entry.sticker,
    stamp: entry.stamp,
  },
}));

export const SEASON_ASSETS_MAP = Object.fromEntries(
  SEASON_ASSETS.map((s) => [s.code, s])
);

export function getSeasonAsset(code) {
  const key = String(code || '').toUpperCase().trim();
  return SEASON_ASSETS_MAP[key] || SEASON_ASSETS[0];
}

export function getSeasonTitle(asset, isRu = true) {
  if (!asset) return '';
  return isRu ? asset.titleRu : asset.titleEn;
}

export function getSeasonTrophyName(asset, isRu = true) {
  if (!asset) return '';
  return isRu ? asset.trophyNameRu : asset.trophyNameEn;
}

export function getCurrentSeasonFallback() {
  const now = new Date();
  const year = now.getUTCFullYear();
  const month = now.getUTCMonth() + 1; // 1..12

  let seasonName = 'WINTER';
  let targetYear = year;
  if (month === 12) {
    seasonName = 'WINTER';
    targetYear = year + 1;
  } else if (month <= 2) {
    seasonName = 'WINTER';
  } else if (month <= 5) {
    seasonName = 'SPRING';
  } else if (month <= 8) {
    seasonName = 'SUMMER';
  } else {
    seasonName = 'AUTUMN';
  }

  const clampedYear = Math.min(2032, Math.max(2027, targetYear));
  const code = `${seasonName}_${clampedYear}`;
  const asset = getSeasonAsset(code);

  // Compute quarter end cleanly
  let endMonth = 2;
  let endYear = clampedYear;
  if (seasonName === 'WINTER') {
    endMonth = 2; // end of Feb (March 1)
  } else if (seasonName === 'SPRING') {
    endMonth = 5; // June 1
  } else if (seasonName === 'SUMMER') {
    endMonth = 8; // Sept 1
  } else {
    endMonth = 11; // Dec 1
  }
  const endsAt = new Date(Date.UTC(endYear, endMonth + 1, 1, 0, 0, 0));

  return {
    code: asset.code,
    name: asset.titleEn,
    name_ru: asset.titleRu,
    ends_at: endsAt.toISOString(),
    asset,
  };
}
