<template>
    <div v-if="isLoading" class="container text-3xl pb-6 pt-2 text-[#4E140E] max-w-[30%]">
    </div>

    <main v-else class="container pt-8">

        <section class="flex gap-[10vw] items-center">
            <img
                :src="popularRate.photo.url"
                alt="best-rate"
                class="w-[30%] h-[43rem] bg-gray-300 rounded-full object-cover"
            />
            <h1 class="text-[18vw] w-[100%] leading-none font-black text-[#A8362C] flex flex-col">
                <img src="../../img/rate.svg" class="-rotate-5 h-100" style="-webkit-user-drag: none" alt="rate">
                <span class="flex items-center justify-between">
                    <span class="flex gap-2 items-baseline">
                        ME
                        <span class="size-15 bg-[#A8362C] rounded-full"></span>
                    </span>

                    <router-link
                        :to="`/categories/${popularRate.subcategory.category.id}/${popularRate.subcategory.id}/${popularRate.id}/rate`"
                        class="mt-10 text-[#A8362C] font-bold w-[10rem] h-[16rem] flex items-center justify-center bg-[#A3D842] rounded-full text-2xl nav-animation"
                    >
                        Rate →
                    </router-link>
                </span>
            </h1>
        </section>

        <img src="../../img/nextBlockArrow.svg" alt="blockArrow" class="mt-30 mb-30 w-25 m-auto" />

        <!-- Заголовок -->
        <section class="flex flex-col justify-center items-center gap-7">
            <h2 class="text-5xl font-bold w-[600px] text-[#4E140E] text-center">
                LAST RATINGS, IT'S TIME TO RATE.
            </h2>
            <h3 class="text-2xl w-[600px] text-[#4E140E] text-center">
                You can rate any object.
            </h3>
        </section>

        <!-- Популярные категории -->
        <section class="mt-10" v-if="categories && categories.length">
            <h3 class="text-xl text-[#4E140E]">Most popular categories.</h3>
            <div class="flex justify-between items-center mt-5">
                <router-link
                    v-for="category in categories"
                    :to="`/categories/${category.id}`"
                    :key="category.id"
                    class="w-[500px] h-30 bg-black rounded-full text-white flex items-center justify-center"
                >
                    {{ category.name }}
                </router-link>
            </div>
        </section>
        <section class="mt-10" v-else>
            <h3 class="text-xl text-[#4E140E]">Most popular categories.</h3>
            <div class="flex justify-between items-center mt-5">
                <h3 class="text-[#4E140E]">Nothing...</h3>
            </div>
        </section>

        <section v-for="category in categories" :key="category.id" class="mt-10">
            <h3 class="text-2xl font-bold text-[#A8362C]">{{ category.name }}.</h3>

            <div class="pb-5" v-if="category.subcategory && category.subcategory.length">
                <div v-for="sub in category.subcategory" :key="sub.id" class="mt-5 mb-10">
                    <h4 class="text-l text-[#4E140E]">{{ sub.name }}</h4>
                    <div class="container pt-5 grid grid-cols-8" v-if="sub.items && sub.items.length">
                        <div
                            v-for="item in sub.items"
                            :key="item.id"
                            class="relative w-45 h-70 flex flex-col items-center mb-20"
                        >
                            <img
                                :src="`/img/${item.icon}.gif`"
                                :alt="item.icon"
                                class="absolute size-30 rounded-full left-[6rem] bottom-[11rem]"
                            />
                            <router-link
                                :to="`/categories/${category.id}/${sub.id}/${item.id}/rate`"
                                class="absolute size-22 right-[-0.7rem] bottom-0">

                                <p class="absolute bottom-[1.7rem] right-[2rem] font-medium text-3xl text-[#A8362C]">→</p>
                                <svg
                                    class="size-22"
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
                                :src="item.photo ? item.photo.thumbnail_url : ''"
                                :alt="item.title"
                                class="bg-gray-400 w-50 h-70 rounded-full object-fit"
                            />
                            <div class="max-w-45">
                                <h3 class="pt-5 text-xl text-[#4E140E] truncate">
                                    {{ item.title }}
                                </h3>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="text-[#4E140E]" v-else>Nothing...</div>
        </section>
    </main>
</template>

<script setup>
import { onMounted, ref } from "vue";
import {useRoute} from "vue-router";

const categories = ref([]);
const popularRate = ref(null);
const isLoading = ref(true);
const route = useRoute();

async function getPopularData() {
    try {
        const response = await axios.post("/graphql", {
            query: `
                query {
                    getPopularCategory {
                        id
                        name
                        subcategory {
                            id
                            name
                            items {
                                id
                                title
                                icon
                                photo {
                                    thumbnail_url
                                }
                            }
                        }
                    }
                    getPopularItem {
                        id
                        photo {
                            url
                        }
                        subcategory{
                            id
                            category{
                                id
                            }
                        }
                    }
                }
            `,
        });

        categories.value = response.data.data.getPopularCategory
            .map(cat => ({
                ...cat,
                subcategory: cat.subcategory.filter(sub => sub.items && sub.items.length)
            }))
            .filter(cat => cat.subcategory.length > 0);

        popularRate.value = response.data.data.getPopularItem[0] || null;

    } catch (e) {
        console.error("Error fetching data: ", e);
        categories.value = [];
        popularRate.value = null;
    } finally {
        isLoading.value = false;
    }
}

onMounted(getPopularData);
</script>
