<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Rate object</h1>
    <div class="flex justify-between items-center container max-sm:flex-col max-sm:gap-5">
        <div class="max-sm:text-sm">
            <router-link to="/" class="text-[#A8362C]">main</router-link>
            <span class="text-[#A8362C]">/</span>
            <router-link to="/categories" class="text-[#A8362C]"
                >categories</router-link
            >
            <span class="text-[#A8362C]">/</span>
            <router-link
                :to="`/categories/${route.params.category_id}`"
                class="text-[#A8362C]"
                >subcategories</router-link
            >
            <span class="text-[#A8362C]">/</span>
            <router-link class="text-[#A8362C]" :to="`/categories/${route.params.category_id}/${route.params.subcategory_id}`">objects
            </router-link>
        </div>
        <router-link
            v-if="isAuth"
            :to="`/categories/${route.params.category_id}/${route.params.subcategory_id}/create`"
            class="bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full max-sm:text-sm">
            Create object
        </router-link>
    </div>
    <div class="container pt-5 grid grid-cols-8 max-sm:grid-cols-1" v-if="items.length !== 0">
        <div
            v-for="item in items"
            :key="item.id"
            class="relative w-45 h-70 flex flex-col items-center mb-20 max-sm:inline-flex max-sm:gap-4 max-sm:m-auto max-sm:mb-20"
        >
            <img
                :src="`/public/img/${item.icon}.gif`"
                :alt="item.icon"
                class="absolute size-30 rounded-full left-[6rem] bottom-[11rem]"
            />
            <router-link
                :to="`/categories/${route.params.category_id}/${route.params.subcategory_id}/${item.id}/rate`"
                class="absolute size-22 right-[-0.7rem] bottom-0 max-sm:-right-[1.4rem] max-sm:-bottom-4"
            >
                <p
                    class="absolute bottom-[1.7rem] right-[2rem] max-sm:bottom-[40%] max-sm:right-[45%] font-medium text-3xl text-[#A8362C]"
                >
                    →
                </p>
                <svg
                    class="size-22 max-sm:size-18"
                    xmlns="http://www.w3.org/2000/svg"
                    width="168"
                    height="166"
                    viewBox="0 0 168 166"
                    fill="none"
                >
                    <path
                        d="M84 0L98.6547 24.5434L123.037 9.6217L124.607 38.1642L153.131 36.2826L141.257 62.2854L167.388 73.8749L144.79 91.3812L162.541 113.787L134.396 118.786L139.702 146.875L112.458 138.222L104.103 165.559L84 145.236L63.8975 165.559L55.5422 138.222L28.2977 146.875L33.6038 118.786L5.45863 113.787L23.2105 91.3812L0.612457 73.8749L26.7433 62.2854L14.8694 36.2826L43.393 38.1642L44.9633 9.6217L69.3453 24.5434L84 0Z"
                        fill="#A3D842"
                    />
                </svg>
            </router-link>
            <img
                :src="item.photo ? `${item.photo.thumbnail_url}` : ''"
                :alt="item.title"
                class="bg-gray-400 w-50 h-70 rounded-full object-fit"
            />
            <div class="max-w-40">
                <h3 class="pt-5 text-xl text-[#4E140E] truncate max-sm:text-lg max-sm:pt-1">{{ item.title }}</h3>
            </div>
        </div>
    </div>
    <div class="container pt-5" v-else>Nothing yet...</div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();

const items = ref([]);
const isAuth = ref(!!localStorage.getItem("access_token"));
const subcategory_id = route.params.subcategory_id;

onMounted(async () => {
    try {
        const response = await axios.post("/graphql", {
            query: `
                query ($subcategory_id: ID!) {
                    getItems(subcategory_id: $subcategory_id) {
                        id
                        title
                        icon
                        photo {
                            thumbnail_url
                        }
                    }
                }
            `,
            variables: { subcategory_id },
        });
        items.value = response.data.data.getItems;
    } catch (e) {
        console.error("Fetch Error: ", e.message);
    }
});
</script>
