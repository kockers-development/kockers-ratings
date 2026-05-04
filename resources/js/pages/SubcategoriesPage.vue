<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Subcategories</h1>
    <div class="flex justify-between items-center container max-sm:flex-col max-sm:gap-5">
        <div class="max-sm:text-sm">
            <router-link to="/" class="text-[#A8362C]">main</router-link>
            <span class="text-[#A8362C]">/</span>
            <router-link to="/categories" class="text-[#A8362C]"
                >categories</router-link
            >
            <span class="text-[#A8362C]">/</span>
            <router-link :to="`/categories/${route.params.category_id}`" class="text-[#A8362C]"
            >subcategories</router-link
            >
        </div>
        <router-link
            v-if="isAuth"
            :to="`/categories/${route.params.category_id}/create`"
            class="bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full max-sm:text-sm"
            >Create subcategory</router-link
        >
    </div>
    <div class="flex flex-col pt-5">
        <router-link
            class="first:border-y-1 border-b-1 border-[#A8362C] text-[#A8362C] px-[12rem] py-10 text-xl flex font-bold items-center justify-between max-sm:px-[2rem] max-sm:text-lg"
            v-for="subcategory in subcategories"
            :to="`/categories/${route.params.category_id}/${subcategory.id}`"
            :key="subcategory.id"
        >
            <p class="truncate">{{ subcategory.name }}</p>
            <img
                src="../../img/nextBlockArrow.svg"
                class="rotate-[-90deg] size-15 max-sm:size-10"
                alt="nextBlockArrow"
            />
        </router-link>
    </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import axios from "axios";

const route = useRoute();
const subcategories = ref([]);
const isAuth = ref(!!localStorage.getItem("access_token"));

onMounted(async () => {
    try {
        const response = await axios.post("/graphql", {
            query: `
                query ($category_id: ID!) {
                    getSubcategory(category_id: $category_id) {
                        id
                        name
                    }
                }
            `,
            variables: { category_id: route.params.category_id },
        });
        subcategories.value = response.data.data.getSubcategory;
    } catch (e) {
        console.error("Fetch error: ", e);
        subcategories.value = [];
    }
});
</script>
