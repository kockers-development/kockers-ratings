import {createRouter, createWebHistory} from 'vue-router';
import HomePage from '../pages/HomePage.vue';
import RegisterPage from "../pages/RegisterPage.vue";
import LoginPage from "../pages/LoginPage.vue";

const routes = [
    {
        path: '/',
        component: HomePage,
    },
    {
        path: '/registration',
        component: RegisterPage,
    },
    {
        path: '/login',
        component: LoginPage,
    }
];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

export default router;
