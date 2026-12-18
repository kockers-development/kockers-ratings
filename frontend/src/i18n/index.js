import { computed, ref } from 'vue';
import en from './messages/en';
import ru from './messages/ru';

const LOCALE_STORAGE_KEY = 'kockers_locale';
const MESSAGES = { en, ru };

function detectInitialLocale() {
  if (typeof window === 'undefined') return 'en';
  try {
    const saved = localStorage.getItem(LOCALE_STORAGE_KEY);
    if (saved === 'ru' || saved === 'en') {
      return saved;
    }
  } catch {
    // Ignore storage access errors
  }

  const navLang =
    (typeof navigator !== 'undefined' && (navigator.language || navigator.userLanguage)) || '';
  return String(navLang).toLowerCase().startsWith('ru') ? 'ru' : 'en';
}

function syncHtmlLang(lang) {
  if (typeof document === 'undefined') return;
  document.documentElement.lang = lang;
}

const locale = ref(detectInitialLocale());
syncHtmlLang(locale.value);

function setLocale(lang) {
  const next = lang === 'ru' ? 'ru' : 'en';
  locale.value = next;
  syncHtmlLang(next);
  if (typeof window !== 'undefined') {
    try {
      localStorage.setItem(LOCALE_STORAGE_KEY, next);
    } catch {
      // Ignore storage access errors
    }
  }
}

function toggleLocale() {
  setLocale(locale.value === 'ru' ? 'en' : 'ru');
}

export const localeStore = {
  locale,
  isRu: computed(() => locale.value === 'ru'),
  setLocale,
  toggleLocale,
};

function resolveMessage(obj, path) {
  if (!obj || !path) return undefined;
  const parts = String(path).split('.');
  let current = obj;
  for (const part of parts) {
    if (current && typeof current === 'object' && part in current) {
      current = current[part];
    } else {
      return undefined;
    }
  }
  return current;
}

function interpolate(template, params = {}) {
  if (typeof template !== 'string') return '';
  return template.replace(/\{(\w+)\}/g, (match, key) =>
    params[key] !== undefined && params[key] !== null ? String(params[key]) : match
  );
}

/**
 * Resolves a dot-separated i18n key with optional parameter interpolation.
 */
export function t(key, params = {}) {
  const activeDict = MESSAGES[locale.value] || MESSAGES.en;
  let value = resolveMessage(activeDict, key);
  if (value === undefined && activeDict !== MESSAGES.en) {
    value = resolveMessage(MESSAGES.en, key);
  }
  if (typeof value !== 'string') {
    return String(key);
  }
  return interpolate(value, params);
}

/**
 * Resolves a raw non-string i18n entry (e.g. arrays/objects for scale descriptions).
 */
export function tm(key) {
  const activeDict = MESSAGES[locale.value] || MESSAGES.en;
  let value = resolveMessage(activeDict, key);
  if (value === undefined && activeDict !== MESSAGES.en) {
    value = resolveMessage(MESSAGES.en, key);
  }
  return value;
}

const pluralRulesCache = {};
function getPluralRules(lang) {
  const tag = lang === 'ru' ? 'ru-RU' : 'en-US';
  if (!pluralRulesCache[tag]) {
    pluralRulesCache[tag] = new Intl.PluralRules(tag);
  }
  return pluralRulesCache[tag];
}

/**
 * Pluralizes a dictionary entry containing `{ one, few, many, other }` using Intl.PluralRules.
 */
export function tp(key, count, params = {}) {
  const num = Number(count);
  const safeCount = Number.isFinite(num) ? num : 0;
  const activeDict = MESSAGES[locale.value] || MESSAGES.en;
  let entry = resolveMessage(activeDict, key);
  if (entry === undefined && activeDict !== MESSAGES.en) {
    entry = resolveMessage(MESSAGES.en, key);
  }

  if (typeof entry === 'string') {
    return interpolate(entry, { count: safeCount, ...params });
  }
  if (!entry || typeof entry !== 'object') {
    return String(key);
  }

  const category = getPluralRules(locale.value).select(Math.abs(safeCount));
  const template =
    entry[category] ?? entry.many ?? entry.other ?? entry.one ?? Object.values(entry)[0] ?? key;

  return interpolate(String(template), { count: safeCount, ...params });
}

/**
 * Formats an ISO timestamp according to the active locale.
 */
export function formatDate(
  iso,
  options = { month: 'short', day: 'numeric', year: 'numeric' }
) {
  if (!iso) return '';
  try {
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return '';
    return date.toLocaleDateString(locale.value === 'ru' ? 'ru-RU' : 'en-US', options);
  } catch {
    return '';
  }
}

const SEEDED_NAMES_RU = {
  // 4 seeded root categories
  films: 'Фильмы',
  movies: 'Фильмы',
  cinema: 'Кино',
  series: 'Сериалы',
  music: 'Музыка',
  anime: 'Аниме',
  cartoon: 'Мультфильмы',
  cartoons: 'Мультфильмы',
  games: 'Игры',
  'video games': 'Видеоигры',
  'board games': 'Настольные игры',
  books: 'Книги',
  manga: 'Манга',
  comics: 'Комиксы',
  podcasts: 'Подкасты',
  shows: 'Шоу',
  food: 'Еда',
  drinks: 'Напитки',
  places: 'Места',
  people: 'Люди',
  tech: 'Технологии',

  // All 31 seeded subcategories (seeder.py) + common extensions
  horror: 'Ужасы',
  thriller: 'Триллер',
  drama: 'Драма',
  melodrama: 'Мелодрама',
  comedy: 'Комедия',
  fantasy: 'Фэнтези',
  action: 'Боевик',

  rock: 'Рок',
  'hip-hop': 'Хип-хоп',
  rap: 'Рэп',
  'r&b': 'R&B',
  edm: 'EDM',
  pop: 'Поп',
  reggae: 'Регги',
  chanson: 'Шансон',
  mixed: 'Смешанное',
  phonk: 'Фонк',
  punk: 'Панк',
  blues: 'Блюз',
  country: 'Кантри',
  folk: 'Фолк',
  techno: 'Техно',
  house: 'Хаус',
  dubstep: 'Дабстеп',
  ambient: 'Эмбиент',

  romance: 'Романтика',
  mystery: 'Детектив',
  detective: 'Детектив',
  isekai: 'Исекай',

  adventure: 'Приключения',
  science: 'Научное',
  musical: 'Мюзикл',
  childrens: 'Детские',

  // Additional standard catalog genres
  'sci-fi': 'Фантастика',
  documentary: 'Документальное',
  electronic: 'Электроника',
  jazz: 'Джаз',
  metal: 'Метал',
  classical: 'Классика',
  classic: 'Классика',
  indie: 'Инди',
  shonen: 'Сёнэн',
  seinen: 'Сэйнэн',
  shojo: 'Сёдзё',
  mecha: 'Меха',
  'slice of life': 'Повседневность',
  '2d animation': '2D-анимация',
  '3d animation': '3D-анимация',
  'stop motion': 'Стоп-моушн',
  'adult animation': 'Взрослая анимация',
  crime: 'Криминал',
  animation: 'Анимация',
  alternative: 'Альтернатива',
  soundtrack: 'Саундтрек',
  western: 'Вестерн',
  biography: 'Биография',
  biopic: 'Байопик',
  history: 'История',
  war: 'Военный',
  family: 'Семейный',
  sport: 'Спорт',
  sports: 'Спорт',
  noir: 'Нуар',
  arthouse: 'Артхаус',
  mysticism: 'Мистика',
  superhero: 'Супергероика',
  shooter: 'Шутер',
  strategy: 'Стратегия',
  simulator: 'Симулятор',
  platformer: 'Платформер',
  fighting: 'Файтинг',
  racing: 'Гонки',
  puzzle: 'Головоломка',
  survival: 'Выживание',
  roguelike: 'Рогалик',
  'visual novel': 'Визуальная новелла',
};

const SEEDED_NAMES_EN = {
  // Root categories (Russian -> English)
  фильмы: 'Films',
  фильм: 'Film',
  кино: 'Cinema',
  сериалы: 'Series',
  сериал: 'Series',
  музыка: 'Music',
  аниме: 'Anime',
  мультфильмы: 'Cartoons',
  мультфильм: 'Cartoon',
  мультики: 'Cartoons',
  игры: 'Games',
  видеоигры: 'Video Games',
  'настольные игры': 'Board Games',
  настолки: 'Board Games',
  книги: 'Books',
  литература: 'Literature',
  манга: 'Manga',
  комиксы: 'Comics',
  подкасты: 'Podcasts',
  шоу: 'Shows',
  еда: 'Food',
  напитки: 'Drinks',
  места: 'Places',
  люди: 'People',
  технологии: 'Tech',

  // Film / Series / Anime / Cartoon genres
  ужасы: 'Horror',
  ужастик: 'Horror',
  ужастики: 'Horror',
  хоррор: 'Horror',
  триллер: 'Thriller',
  триллеры: 'Thriller',
  драма: 'Drama',
  драмы: 'Drama',
  мелодрама: 'Melodrama',
  мелодрамы: 'Melodrama',
  комедия: 'Comedy',
  комедии: 'Comedy',
  фэнтези: 'Fantasy',
  боевик: 'Action',
  боевики: 'Action',
  экшн: 'Action',
  экшен: 'Action',
  романтика: 'Romance',
  детектив: 'Mystery',
  детективы: 'Mystery',
  исекай: 'Isekai',
  приключения: 'Adventure',
  приключение: 'Adventure',
  научное: 'Science',
  мюзикл: 'Musical',
  мюзиклы: 'Musical',
  детские: 'Childrens',
  детское: 'Childrens',
  детский: 'Childrens',
  фантастика: 'Sci-Fi',
  'научная фантастика': 'Sci-Fi',
  документальное: 'Documentary',
  документальный: 'Documentary',
  документальные: 'Documentary',
  документалка: 'Documentary',
  криминал: 'Crime',
  анимация: 'Animation',
  '2d-анимация': '2D Animation',
  '3d-анимация': '3D Animation',
  'стоп-моушн': 'Stop Motion',
  'взрослая анимация': 'Adult Animation',
  сенен: 'Shonen',
  сэйнэн: 'Seinen',
  седзе: 'Shojo',
  меха: 'Mecha',
  повседневность: 'Slice of Life',
  вестерн: 'Western',
  вестерны: 'Western',
  биография: 'Biography',
  байопик: 'Biopic',
  история: 'History',
  исторический: 'History',
  историческое: 'History',
  военный: 'War',
  военное: 'War',
  военные: 'War',
  семейный: 'Family',
  семейное: 'Family',
  семейные: 'Family',
  спорт: 'Sports',
  спортивный: 'Sports',
  нуар: 'Noir',
  артхаус: 'Arthouse',
  мистика: 'Mysticism',
  супергероика: 'Superhero',

  // Music genres
  рок: 'Rock',
  'хип-хоп': 'Hip-hop',
  рэп: 'Rap',
  поп: 'Pop',
  регги: 'Reggae',
  шансон: 'Chanson',
  смешанное: 'Mixed',
  электроника: 'Electronic',
  джаз: 'Jazz',
  метал: 'Metal',
  металл: 'Metal',
  классика: 'Classical',
  инди: 'Indie',
  альтернатива: 'Alternative',
  саундтрек: 'Soundtrack',
  саундтреки: 'Soundtracks',
  фонк: 'Phonk',
  панк: 'Punk',
  блюз: 'Blues',
  кантри: 'Country',
  фолк: 'Folk',
  техно: 'Techno',
  хаус: 'House',
  дабстеп: 'Dubstep',
  эмбиент: 'Ambient',

  // Game genres
  шутер: 'Shooter',
  шутеры: 'Shooter',
  стратегия: 'Strategy',
  стратегии: 'Strategy',
  симулятор: 'Simulator',
  симуляторы: 'Simulator',
  платформер: 'Platformer',
  файтинг: 'Fighting',
  гонки: 'Racing',
  головоломка: 'Puzzle',
  головоломки: 'Puzzle',
  выживание: 'Survival',
  рогалик: 'Roguelike',
  'визуальная новелла': 'Visual Novel',
};

/**
 * Translates known category/subcategory names bidirectionally (EN <-> RU).
 * Custom names without a dictionary match pass through untouched.
 */
export function translateSeededName(name) {
  if (!name || typeof name !== 'string') return name || '';
  const key = name.trim().toLowerCase().replace(/ё/g, 'е');
  if (locale.value === 'ru') {
    return SEEDED_NAMES_RU[key] || name;
  }
  return SEEDED_NAMES_EN[key] || name;
}

const EXACT_API_ERRORS_RU = {
  'Invalid email or password': 'Неверная почта или пароль',
  'Email is already registered': 'Эта почта уже занята',
  'Username is already taken': 'Это имя уже занято',
  'You have already rated this item': 'Ты уже оценивал этот объект',
  'You do not have permission to delete this rating': 'Удалять можно только свои оценки',
  'Current password is incorrect': 'Текущий пароль неверный',
  'New password must be different from the current password': 'Новый пароль совпадает со старым — выбери другой',
  'Not authenticated': 'Войди в аккаунт',
  'Invalid or expired authentication token': 'Сессия устарела — войди снова',
  'Invalid authentication token type': 'Сессия устарела — войди снова',
  'Malformed authentication token': 'Некорректный токен входа',
  'Authentication token has been revoked or user not found': 'Сессия завершена — войди снова',
  'Missing refresh token': 'Сессия устарела — войди снова',
  'Invalid or expired refresh token': 'Сессия устарела — войди снова',
  'Invalid refresh token type': 'Сессия устарела — войди снова',
  'Malformed refresh token': 'Сессия устарела — войди снова',
  'Refresh token has been revoked or user not found': 'Сессия завершена — войди снова',
  'Moderator or admin privileges required': 'Доступ только для модераторов и администраторов',
  'Category not found': 'Категория не найдена',
  'Subcategory not found': 'Подкатегория не найдена',
  'Item not found': 'Объект не найден',
  'Rating not found': 'Оценка не найдена',
  'Title must be between 1 and 200 characters': 'В названии от 1 до 200 символов',
  'Description must be between 1 and 5000 characters': 'В описании от 1 до 5000 символов',
  'Uploaded image file is empty': 'Файл изображения пустой',
  'Unsupported image format. Allowed: JPEG, PNG, WEBP': 'Формат не подходит — загрузи JPEG, PNG или WEBP',
  'Image resolution exceeds safe processing limits': 'Разрешение картинки слишком большое',
  'Too many requests. Please wait before creating another entry.': 'Слишком частые запросы — подожди немного',
  'Username must be at least 2 characters long': 'Имя от 2 символов',
  'Username must be between 2 and 64 characters long': 'Имя от 2 до 64 символов',
  'Bio must be at most 280 characters long': 'В био не больше 280 символов',
  'Network Error': 'Нет связи с сервером — проверь интернет',
  'Request failed. Please try again.': 'Запрос не прошёл — попробуй ещё раз',
  'Field required': 'Заполни это поле',
  'Collection title must be at least 2 characters': 'Название подборки — от 2 символов',
  'Collection not found': 'Подборка не найдена',
  'This collection is private': 'Эта подборка приватная',
  'Only the collection owner can edit it': 'Редактировать подборку может только автор',
  'Only the owner can modify this collection': 'Менять подборку может только автор',
  'Item is already in this collection': 'Этот объект уже есть в подборке',
  'Item not in collection': 'Объекта нет в подборке',
  'Provide between 2 and 3 distinct item IDs to compare': 'Выбери от 2 до 3 разных объектов',
  'Not enough valid items found for comparison': 'Недостаточно объектов для сравнения',
  'User not found': 'Пользователь не найден',
  'You cannot follow yourself': 'Нельзя подписаться на себя',
  'Comment cannot be empty': 'Напиши текст комментария',
  'You have already reported this content': 'Жалоба уже отправлена',
  'New accounts must wait 24 hours and post at least 3 ratings before creating categories':
    'Новым аккаунтам нужно подождать 24 часа и поставить хотя бы 3 оценки, прежде чем создавать категории',
  'New accounts must wait 24 hours and post at least 3 ratings before creating subcategories':
    'Новым аккаунтам нужно подождать 24 часа и поставить хотя бы 3 оценки, прежде чем создавать подкатегории',
  'Selected profile_banner_theme is not unlocked': 'Выбранная тема баннера ещё не открыта',
  'Selected avatar_frame is not unlocked': 'Выбранная рамка аватара ещё не открыта',
  'Selected equipped_title is not unlocked': 'Выбранный титул ещё не открыт',
  'Selected trophy is not unlocked': 'Выбранный трофей ещё не получен',
  'Selected badge sticker is not unlocked': 'Выбранный стикер ещё не открыт',
  'Admin privileges required': 'Доступ только для администраторов',
  'Not allowed to delete this collection': 'Удалять подборку может только автор или модератор',
  'Cover photo file or metadata photo_url is required': 'Загрузи обложку или выбери её через поиск метаданных',
  'Report not found': 'Жалоба не найдена',
  'Auto-flag not found': 'Автофлаг не найден',
  'Target subcategory not found': 'Целевая подкатегория не найдена',
  'Source and target items must be different': 'Выбери два разных объекта для объединения',
  'Source or target item not found': 'Исходный или целевой объект не найден',
  'Cannot moderate an administrator': 'Нельзя применять модерацию к администратору',
  'Notification not found': 'Уведомление не найдено',
  'You can only edit your own rating': 'Редактировать можно только свою оценку',
  'Parent comment not found': 'Родительский комментарий не найден',
  'Comment not found': 'Комментарий не найден',
  'You do not have permission to delete this comment': 'Удалять можно только свои комментарии',
  'Reported target not found': 'Объект жалобы не найден',
  'TMDB API key is not configured on the server': 'Ключ TMDB API не настроен на сервере',
  "Unsupported metadata source. Use 'jikan' or 'tmdb'":
    'Неподдерживаемый источник метаданных (доступны Jikan и TMDB)',
  'Remote photo URL must use HTTPS from an allowlisted metadata provider':
    'Укажи HTTPS-ссылку на обложку с разрешённого источника',
  'Customization ID must be between 1 and 64 characters': 'Идентификатор оформления — от 1 до 64 символов',
  'equipped_title must be at most 80 characters': 'Титул — не больше 80 символов',
  'Invalid profile_accent value': 'Некорректный цвет акцента профиля',
  'At most 4 trophies can be pinned': 'В шапке можно закрепить не больше 4 кубков',
  'At most 6 badges can be pinned': 'В шапке можно закрепить не больше 6 стикеров',
  'profile_layout payload is too large': 'Слишком большой объём настроек профиля',
  'Category name cannot be empty': 'Введи название категории',
  'Subcategory name cannot be empty': 'Введи название подкатегории',
  'An account with this email or username already exists.':
    'Аккаунт с такой почтой или именем уже есть',
  'You already have an open report for this target':
    'Жалоба на этот объект уже отправлена и ждёт проверки',
  'Password must not exceed 72 bytes': 'Сократи пароль — максимум 72 байта',
  'Cannot moderate yourself': 'Нельзя модерировать свой аккаунт',
  'Insufficient privileges to moderate a staff account':
    'Недостаточно прав для модерации сотрудника',
  'Cannot demote the last administrator':
    'Нельзя снять права у последнего администратора',
  'Too many requests. Please try again later.':
    'Слишком много попыток подряд. Подожди немного и попробуй снова.',
  'Account is pending administrator approval':
    'Администратор ещё проверяет твою заявку',
  'Your account is pending administrator approval':
    'Администратор ещё проверяет твою заявку',
  'Account is pending approval':
    'Администратор ещё проверяет твою заявку',
  'Account registration was rejected':
    'Заявка на регистрацию отклонена',
  'Your registration request was rejected':
    'Заявка на регистрацию отклонена',
  'Invalid or expired password reset token':
    'Ссылка для смены пароля недействительна или устарела',
  'Invalid or expired reset token':
    'Ссылка для смены пароля недействительна или устарела',
  'Password reset token has expired':
    'Ссылка для смены пароля устарела',
  'Password reset token has already been used':
    'Эта ссылка для смены пароля уже использована',
  'Registration reason must be at least 10 characters long':
    'Напиши хотя бы 10 символов о цели регистрации',
  'Rejection reason must be at least 5 characters long':
    'Укажи причину отказа — минимум 5 символов',
  'Only the creator can request edits': 'Предлагать правки может только автор',
  'An edit request for this entry is already pending': 'Заявка на правку для этой записи уже на проверке',
  'No changes specified': 'Нет изменений для сохранения',
  'Edit request not found': 'Заявка на правку не найдена',
  'Edit request has already been reviewed': 'Эта заявка на правку уже рассмотрена',
  'Category name must be between 2 and 120 characters': 'В названии категории от 2 до 120 символов',
  'Subcategory name must be between 2 and 120 characters': 'В названии подкатегории от 2 до 120 символов',
  'Name must be between 2 and 120 characters': 'В названии от 2 до 120 символов',
  'Reason must be between 3 and 500 characters': 'Укажи причину правки — от 3 до 500 символов',
  'Comment must be between 3 and 500 characters': 'Укажи причину отказа — от 3 до 500 символов',
  'Category with this name already exists': 'Категория с таким названием уже есть',
  'Lock reason is required': 'Укажи причину блокировки',
  'Avatar editing is locked': 'Смена аватара заблокирована модератором',
  'Profile bio editing is locked': 'Редактирование описания заблокировано модератором',
  'Creator not found': 'Создатель не найден',
  'Parent item not found': 'Родительский объект не найден',
  'At least one criterion must be rated': 'Оцени хотя бы один критерий',
  'Invalid rubric preset': 'Выбран некорректный пресет критериев',
  'Invalid metadata template': 'Выбран некорректный шаблон метаданных',
  'Maximum 100 child items allowed': 'Можно добавить не более 100 дочерних элементов',
  'Each child title must be at most 200 characters': 'Название каждого элемента — до 200 символов',
  'Release year must be between 1850 and 2100': 'Укажи год выхода от 1850 до 2100',
  'Creator name must be at most 160 characters': 'Имя автора — до 160 символов',
};

/**
 * Translates known FastAPI/Axios error strings to Russian when `ru` locale is active.
 */
export function translateApiError(message) {
  if (!message || typeof message !== 'string') return '';
  const trimmed = message.trim();
  if (locale.value !== 'ru') return trimmed;

  if (EXACT_API_ERRORS_RU[trimmed]) {
    return EXACT_API_ERRORS_RU[trimmed];
  }

  const frozenMatch = trimmed.match(/^Account is in read-only mode until (.+)$/i);
  if (frozenMatch) {
    return `Аккаунт в режиме только чтения до ${frozenMatch[1]}`;
  }

  const waitMatch = trimmed.match(
    /^New accounts must wait (\d+) hours? and post at least (\d+) ratings? before creating (categories|subcategories)$/i
  );
  if (waitMatch) {
    const target = waitMatch[3].toLowerCase() === 'categories' ? 'категории' : 'подкатегории';
    return `Новым аккаунтам нужно подождать ${waitMatch[1]} ч. и поставить хотя бы ${waitMatch[2]} оценки, прежде чем создавать ${target}`;
  }

  if (/^Invalid rubric_preset\b/i.test(trimmed)) {
    return 'Выбран некорректный пресет критериев';
  }

  if (/^Invalid meta_template\b/i.test(trimmed)) {
    return 'Выбран некорректный шаблон метаданных';
  }

  if (/^Custom label for\b/i.test(trimmed)) {
    const maxMatch = trimmed.match(/at most (\d+) characters?/i);
    if (maxMatch) {
      return `Название критерия — максимум ${maxMatch[1]} ${pluralRuChars(Number(maxMatch[1]))}`;
    }
    return 'Проверь своё название критерия (до 40 символов)';
  }

  if (/^Maximum 100 child items allowed/i.test(trimmed)) {
    return 'Можно добавить не более 100 дочерних элементов';
  }

  if (/^Each child title must be at most 200 characters/i.test(trimmed)) {
    return 'Название каждого элемента — до 200 символов';
  }

  if (/^Release year must be between 1850 and 2100/i.test(trimmed)) {
    return 'Укажи год выхода от 1850 до 2100';
  }

  if (/^Creator name must be at most 160 characters/i.test(trimmed)) {
    return 'Имя автора — до 160 символов';
  }

  if (/^Subgenres must belong to the same category/i.test(trimmed)) {
    return 'Выбирай дополнительные поджанры только из этой же категории';
  }

  if (/^Maximum 10 subgenres/i.test(trimmed) || /^At most 10 subgenres/i.test(trimmed)) {
    return 'Максимум 10 дополнительных поджанров для одного объекта';
  }

  if (trimmed.startsWith('Invalid rank value(s):')) {
    const vals = trimmed.slice('Invalid rank value(s):'.length).trim();
    return `Некорректное значение ранга: ${vals}`;
  }

  if (/^Invalid season/i.test(trimmed) || /^Unknown season/i.test(trimmed)) {
    return 'Некорректный код сезона';
  }

  if (trimmed === 'Jikan API lookup failed' || trimmed.startsWith('Jikan API lookup failed:')) {
    return 'Не удалось выполнить поиск в Jikan — попробуй ещё раз';
  }

  if (trimmed === 'TMDB API lookup failed' || trimmed.startsWith('TMDB API lookup failed:')) {
    return 'Не удалось выполнить поиск в TMDB — попробуй ещё раз';
  }

  if (
    trimmed === 'Failed to fetch remote cover image' ||
    trimmed.startsWith('Failed to fetch remote cover image:')
  ) {
    return 'Не удалось загрузить обложку по ссылке';
  }

  if (trimmed.startsWith('card_theme must be one of:')) {
    return 'Выбрана некорректная тема карточки';
  }

  if (/cannot be null$/i.test(trimmed)) {
    return 'Поле не может быть пустым';
  }

  const sizeMatch = trimmed.match(/^Image exceeds maximum upload size of (\d+(?:\.\d+)?) MB$/i);
  if (sizeMatch) {
    return `Картинка больше лимита в ${sizeMatch[1]} МБ`;
  }

  if (trimmed === 'Invalid image file') {
    return 'Не удалось прочитать картинку';
  }

  if (trimmed.startsWith('Invalid image file:')) {
    const reason = trimmed.slice('Invalid image file:'.length).trim();
    return reason ? `Не удалось прочитать картинку: ${reason}` : 'Не удалось прочитать картинку';
  }

  if (/timeout of \d+ms exceeded/i.test(trimmed)) {
    return 'Сервер отвечает дольше обычного — попробуй ещё раз через пару секунд';
  }

  const minCharsMatch = trimmed.match(/String should have at least (\d+) characters?/i);
  if (minCharsMatch) {
    return `Минимум ${minCharsMatch[1]} ${pluralRuChars(Number(minCharsMatch[1]))}`;
  }

  const maxCharsMatch = trimmed.match(/String should have at most (\d+) characters?/i);
  if (maxCharsMatch) {
    return `Максимум ${maxCharsMatch[1]} ${pluralRuChars(Number(maxCharsMatch[1]))}`;
  }

  const geMatch = trimmed.match(/Input should be greater than or equal to (\d+(?:\.\d+)?)/i);
  if (geMatch) {
    return `Укажи значение не меньше ${geMatch[1]}`;
  }

  const leMatch = trimmed.match(/Input should be less than or equal to (\d+(?:\.\d+)?)/i);
  if (leMatch) {
    return `Укажи значение не больше ${leMatch[1]}`;
  }

  if (/Input should be a valid integer/i.test(trimmed)) {
    return 'Введи целое число';
  }

  if (/Input should be a valid boolean/i.test(trimmed)) {
    return 'Выбери корректное значение';
  }

  if (/String should match pattern/i.test(trimmed)) {
    return 'Проверь формат значения';
  }

  if (/not a valid email address/i.test(trimmed)) {
    return 'Укажи корректный адрес почты';
  }

  if (trimmed.startsWith('Avatar editing is locked:')) {
    const reason = trimmed.slice('Avatar editing is locked:'.length).trim();
    return reason
      ? `Смена аватара заблокирована модератором: ${reason}`
      : 'Смена аватара заблокирована модератором';
  }

  if (trimmed.startsWith('Profile bio editing is locked:')) {
    const reason = trimmed.slice('Profile bio editing is locked:'.length).trim();
    return reason
      ? `Редактирование описания заблокировано модератором: ${reason}`
      : 'Редактирование описания заблокировано модератором';
  }

  if (/^Value error,\s*/i.test(trimmed)) {
    const inner = trimmed.replace(/^Value error,\s*/i, '');
    if (inner !== trimmed) {
      return translateApiError(inner);
    }
  }

  return trimmed;
}

function pluralRuChars(count) {
  const category = getPluralRules('ru').select(Math.abs(count));
  if (category === 'one') return 'символ';
  if (category === 'few') return 'символа';
  return 'символов';
}

export function translateApiField(field) {
  if (!field || typeof field !== 'string') return '';
  const clean = field.trim();
  if (!clean) return '';
  const map = tm('errors.fields');
  if (map && typeof map === 'object' && typeof map[clean] === 'string') {
    return map[clean];
  }
  return clean;
}
