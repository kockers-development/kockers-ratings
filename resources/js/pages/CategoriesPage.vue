<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Categories</h1>
    <div class="container flex justify-between items-center max-sm:flex-col max-sm:gap-5">
        <div class="max-sm:text-sm">
            <router-link to="/" class="text-[#A8362C]">main</router-link>
            <span class="text-[#A8362C]">/</span>
            <router-link to="/categories" class="text-[#A8362C]"
            >categories</router-link
            >
        </div>
        <router-link
            v-if="isAuth"
            to="/categories/create"
            class="bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full nav-animation max-sm:text-sm"
            >Create category</router-link
        >
    </div>
    <div class="flex flex-col pt-5">
        <router-link
            class="first:border-y-1 border-b-1 border-[#A8362C] text-[#A8362C] px-[12rem] py-10 text-xl flex font-bold items-center justify-between max-sm:px-[2rem] max-sm:text-lg"
            v-for="category in categories"
            :to="`/categories/${category.id}`"
            :key="category.id"
        >
            <p class="truncate">{{ category.name }}</p>
            <img
                src="../../img/nextBlockArrow.svg"
                class="rotate-[-90deg] size-15 max-sm:size-10"
                alt="nextBlockArrow"
            />
        </router-link>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";

const categories = ref([]);
const isAuth = ref(!!localStorage.getItem("access_token"));

onMounted(async () => {
    try {
        const response = await axios.post("/graphql", {
            query: `
                query {
                    getCategory {
                        id
                        name
                    }
                }
            `,
        });
        categories.value = response.data.data.getCategory;
        console.log(categories.value);
        console.log(response.data);
    } catch (e) {
        console.error("Fetch error: ", e);
        categories.value = [];
    }
});
</script>
