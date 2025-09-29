import {createRouter, createWebHistory} from 'vue-router';
import HomePage from '../pages/HomePage.vue';
import RegisterPage from "../pages/RegisterPage.vue";
import LoginPage from "../pages/LoginPage.vue";
import CategoriesPage from "../pages/CategoriesPage.vue";
import SubcategoriesPage from "../pages/SubcategoriesPage.vue";
import SearchPage from "../pages/SearchPage.vue";
import FavoritesPage from "../pages/FavoritesPage.vue";
import NotFoundPage from "../404/NotFoundPage.vue";
import Profile from "../pages/Profile.vue";
import ItemsPage from "../pages/ItemsPage.vue";
import CreateCategory from "../pages/CreateCategory.vue";
import CreateSubcategory from "../pages/CreateSubcategory.vue";
import CreateItem from "../pages/CreateItem.vue";
import RatePage from "../pages/RatePage.vue";

const routes = [
    {
        path: '/',
        component: HomePage,
    },
    {
        path: '/search',
        component: SearchPage,
    },
    {
        path: '/favorites',
        component: FavoritesPage,
    },
    {
        path: '/registration',
        component: RegisterPage,
    },
    {
        path: '/login',
        component: LoginPage,
    },
    {
      path: '/profile',
      component: Profile,
    },
    {
        path: '/categories',
        component: CategoriesPage,
    },
    {
        path: '/categories/create',
        component: CreateCategory,
    },
    {
        path: '/categories/:category_id/create',
        component: CreateSubcategory,
    },
    {
        path: '/categories/:category_id/:subcategory_id/create',
        component: CreateItem,
    },
    {
        path: '/categories/:category_id',
        component: SubcategoriesPage,
    },
    {
        path: '/categories/:category_id/:subcategory_id',
        component: ItemsPage,
    },
    {
        path: "/categories/:category_id/:subcategory_id/:item_id/rate",
        component: RatePage,
    },
    {
      path: '/:pathMatch(.*)*',
      component: NotFoundPage,
    },
];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

export default router;
