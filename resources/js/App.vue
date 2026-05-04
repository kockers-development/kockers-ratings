<template>
    <Header @navigate="handleNavigate" />

    <transition name="reveal" mode="out-in">
        <router-view />
    </transition>

    <div
        v-if="isTransitioning"
        class="overlay"
        @animationend="onOverlayEnd"
    ></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from "vue";
import axios from "axios";
import { useRouter } from "vue-router";
import Header from "@/widgets/Header.vue";

let interval = null;
const isTransitioning = ref(false);
const router = useRouter();
let isInitialLoad = true;

function onOverlayEnd() {
    isTransitioning.value = false;
}

async function refreshToken() {
    try {
        const token = localStorage.getItem("access_token");
        if (!token) return;
        const res = await axios.post(
            "/graphql",
            { query: `mutation { refreshToken { token } }` },
            { headers: { Authorization: `Bearer ${token}` } }
        );
        localStorage.setItem("access_token", res.data.data.refreshToken.token);
    } catch (e) {
        console.error("Ошибка: ", e.message);
    }
}

onMounted(() => {
    refreshToken();
    interval = setInterval(refreshToken, 1000 * 60 * 60 * 23);

    router.beforeEach((to, from, next) => {
        if (isInitialLoad) {
            isInitialLoad = false;
            return next();
        }
        isTransitioning.value = true;
        setTimeout(() => next(), 200);
    });
});

onUnmounted(() => clearInterval(interval));

function handleNavigate(path) {
    isTransitioning.value = true;
    setTimeout(() => router.push(path), 200);
}
</script>
