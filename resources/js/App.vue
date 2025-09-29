<template>
    <Header />
    <transition name="reveal" mode="out-in">
        <router-view></router-view>
    </transition>

    <div
        v-if="isTransitioning"
        class="overlay"
        @animationend="onOverlayEnd"
    ></div>
</template>


<script setup>
import { onMounted, onUnmounted, ref } from "vue";
import axios from "axios";
import Header from "@/widgets/Header.vue";
import {useRouter} from "vue-router";

let interval = null;
const isTransitioning = ref(false);
const router = useRouter();
let isInitialLoad = true;

function onOverlayEnd() {
    isTransitioning.value = false; // скрываем оверлей после анимации
}
const refreshToken = async () => {
    try {
        const token = localStorage.getItem("access_token");
        if (!token) return;

        const response = await axios.post(
            "/graphql",
            {
                query: `
                    mutation {
                        refreshToken {
                            token
                        }
                    }
                `,
            },
            {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            }
        );
        const newToken = response.data.data.refreshToken.token;
        localStorage.setItem("access_token", newToken);
    } catch (e) {
        console.error("Ошибка: ", e.message);
    }
};

onMounted(() => {
    refreshToken();
    const expires = 60 * 60 * 23 * 1000;
    interval = setInterval(refreshToken, expires);

    router.beforeEach((to, from, next) => {
        if (isInitialLoad) {
            isInitialLoad = false;
            return next();
        }

        isTransitioning.value = true;
        setTimeout(() => next(), 200);
    });
});

onUnmounted(() => {
    clearInterval(interval);
});
</script>
