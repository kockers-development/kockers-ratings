import {createRouter, createWebHistory} from 'vue-router';
import HomePage from '../pages/HomePage.vue';
import RegisterPage from "../pages/RegisterPage.vue";
import LoginPage from "../pages/LoginPage.vue";
import CategoriesPage from "../pages/CategoriesPage.vue";
import SubcategoriesPage from "../pages/SubcategoriesPage.vue";
import SearchPage from "../pages/SearchPage.vue";
import FavoritesPage from "../pages/FavoritesPage.vue";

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
        path: '/categories',
        component: CategoriesPage,
    },
    {
        path: '/categories/:id',
        component: SubcategoriesPage,
    },

];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

export default router;
