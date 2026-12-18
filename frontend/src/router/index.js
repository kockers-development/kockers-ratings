import { createRouter, createWebHistory } from 'vue-router';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';

import HomePage from '@/pages/HomePage.vue';
import SearchPage from '@/pages/SearchPage.vue';
import FavoritesPage from '@/pages/FavoritesPage.vue';
import LoginPage from '@/pages/LoginPage.vue';
import RegisterPage from '@/pages/RegisterPage.vue';
import ResetPasswordPage from '@/pages/ResetPasswordPage.vue';
import ProfilePage from '@/pages/ProfilePage.vue';
import CategoriesPage from '@/pages/CategoriesPage.vue';
import SubcategoriesPage from '@/pages/SubcategoriesPage.vue';
import ItemsPage from '@/pages/ItemsPage.vue';
import RatePage from '@/pages/RatePage.vue';
import CreateCategory from '@/pages/CreateCategory.vue';
import CreateSubcategory from '@/pages/CreateSubcategory.vue';
import CreateItem from '@/pages/CreateItem.vue';
import PublicProfilePage from '@/pages/PublicProfilePage.vue';
import SharedRatingPage from '@/pages/SharedRatingPage.vue';
import FeedPage from '@/pages/FeedPage.vue';
import CollectionsPage from '@/pages/CollectionsPage.vue';
import CollectionDetailPage from '@/pages/CollectionDetailPage.vue';
import ComparePage from '@/pages/ComparePage.vue';
import ModerationPage from '@/pages/ModerationPage.vue';
import CreatorPage from '@/pages/CreatorPage.vue';
import NotFoundPage from '@/pages/NotFoundPage.vue';

const routes = [
  { path: '/', name: 'home', component: HomePage },
  { path: '/search', name: 'search', component: SearchPage },
  { path: '/favorites', name: 'favorites', component: FavoritesPage },
  { path: '/feed', name: 'feed', component: FeedPage },
  { path: '/collections', name: 'collections', component: CollectionsPage },
  { path: '/collections/:collection_id', name: 'collection-detail', component: CollectionDetailPage },
  { path: '/compare', name: 'compare', component: ComparePage },
  { path: '/seasons', name: 'seasons', component: () => import('@/pages/SeasonsPage.vue') },
  {
    path: '/wrapped',
    name: 'wrapped',
    component: () => import('@/pages/WrappedPage.vue'),
    meta: { requiresAuth: true },
  },
  { path: '/u/:username', name: 'public-profile', component: PublicProfilePage },
  { path: '/creators/:creator_id', name: 'creator', component: CreatorPage },
  { path: '/share/rating/:rating_id', name: 'shared-rating', component: SharedRatingPage },
  {
    path: '/moderation',
    name: 'moderation',
    component: ModerationPage,
    meta: { requiresAuth: true, requiresModerator: true },
  },
  {
    path: '/registration',
    name: 'register',
    component: RegisterPage,
    meta: { guestOnly: true },
  },
  {
    path: '/login',
    name: 'login',
    component: LoginPage,
    meta: { guestOnly: true },
  },
  {
    path: '/reset-password',
    name: 'reset-password',
    component: ResetPasswordPage,
  },
  {
    path: '/profile',
    name: 'profile',
    component: ProfilePage,
    meta: { requiresAuth: true },
  },
  { path: '/categories', name: 'categories', component: CategoriesPage },
  {
    path: '/categories/create',
    name: 'category-create',
    component: CreateCategory,
    meta: { requiresAuth: true },
  },
  {
    path: '/categories/:category_id',
    name: 'subcategories',
    component: SubcategoriesPage,
  },
  {
    path: '/categories/:category_id/create',
    name: 'subcategory-create',
    component: CreateSubcategory,
    meta: { requiresAuth: true },
  },
  {
    path: '/categories/:category_id/:subcategory_id',
    name: 'items',
    component: ItemsPage,
  },
  {
    path: '/categories/:category_id/:subcategory_id/create',
    name: 'item-create',
    component: CreateItem,
    meta: { requiresAuth: true },
  },
  {
    path: '/categories/:category_id/:subcategory_id/:item_id/rate',
    name: 'rate',
    component: RatePage,
  },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundPage },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 };
  },
});

router.beforeEach(async (to) => {
  if (!authStore.state.initialized) {
    await authStore.init();
  }

  if (to.meta.requiresAuth && !authStore.isAuth.value) {
    toast.info(t('toast.authRequired'));
    return { name: 'login', query: { redirect: to.fullPath } };
  }

  if (to.meta.requiresModerator) {
    const role = authStore.user.value?.role;
    if (role !== 'admin' && role !== 'moderator') {
      toast.error(t('toast.moderatorOnly'));
      return { name: 'home' };
    }
  }

  if (to.meta.guestOnly && authStore.isAuth.value) {
    return { name: 'profile' };
  }

  return true;
});

export default router;
