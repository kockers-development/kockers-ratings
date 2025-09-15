import {createRouter, createWebHistory} from 'vue-router';
import HomePage from '../pages/HomePage.vue';
import RegisterPage from "../pages/RegisterPage.vue";

const routes = [
    {
        path: '/',
        component: HomePage,
    },
    {
        path: '/registration',
        component: RegisterPage,
    }
];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

export default router;
