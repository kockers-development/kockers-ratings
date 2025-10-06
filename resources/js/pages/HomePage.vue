<template>
    <div
        v-if="isLoading"
        class="container text-3xl pb-6 pt-2 text-[#4E140E] max-w-[30%]"
    ></div>

    <main v-else class="container pt-4">
        <section class="flex gap-[10vw] items-center">
            <img
                :src="popularRate.photo.url"
                alt="best-rate"
                class="w-[30%] h-[47rem] bg-gray-300 rounded-full object-cover"
            />
            <h1
                class="text-[18vw] w-[100%] leading-none font-black text-[#A8362C] flex flex-col"
            >
                <img
                    src="../../img/rate.svg"
                    class="-rotate-5 h-110"
                    style="-webkit-user-drag: none"
                    alt="rate"
                />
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

        <svg
            class="mt-30 mb-30 w-25 m-auto animate-bounce"
            width="162"
            height="162"
            viewBox="0 0 162 162"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
        >
            <path
                d="M92.126 25.4609L93.9404 28.499L96.958 26.6523L115.469 15.3232L116.662 36.9932L116.856 40.5264L120.387 40.2939L142.042 38.8652L133.028 58.6074L131.559 61.8262L134.793 63.2607L154.632 72.0586L137.475 85.3506L134.678 87.5176L136.875 90.291L150.353 107.302L128.984 111.098L125.5 111.717L126.157 115.193L130.185 136.519L109.501 129.949L106.129 128.878L105.095 132.263L98.75 153.017L83.4883 137.588L81 135.072L78.5117 137.588L63.249 153.017L56.9053 132.263L55.8711 128.878L52.499 129.949L31.8145 136.519L35.8428 115.193L36.5 111.717L33.0156 111.098L11.6465 107.302L25.125 90.291L27.3223 87.5176L24.5254 85.3506L7.36719 72.0586L27.207 63.2607L30.4414 61.8262L28.9717 58.6074L19.957 38.8652L41.6133 40.2939L45.1436 40.5264L45.3379 36.9932L46.5303 15.3232L65.042 26.6523L68.0596 28.499L69.874 25.4609L81 6.82617L92.126 25.4609Z"
                stroke="#A4D842"
                stroke-width="7"
            />
            <path
                d="M83.5 57C83.5 55.6193 82.3807 54.5 81 54.5C79.6193 54.5 78.5 55.6193 78.5 57L81 57L83.5 57ZM79.2322 106.768C80.2085 107.744 81.7915 107.744 82.7678 106.768L98.6777 90.8579C99.654 89.8816 99.654 88.2986 98.6777 87.3223C97.7014 86.346 96.1184 86.346 95.1421 87.3223L81 101.464L66.8579 87.3223C65.8816 86.346 64.2986 86.346 63.3223 87.3223C62.346 88.2986 62.346 89.8816 63.3223 90.8579L79.2322 106.768ZM81 57L78.5 57L78.5 105L81 105L83.5 105L83.5 57L81 57Z"
                fill="#A3D842"
            />
        </svg>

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
                    class="w-[500px] h-30 bg-gray-100 rounded-full text-[#A8362C] font-medium flex items-center justify-center"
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

        <section
            v-for="category in categories"
            :key="category.id"
            class="mt-10"
        >
            <h3 class="text-2xl font-bold text-[#A8362C]">
                {{ category.name }}.
            </h3>

            <div
                class="pb-5"
                v-if="category.subcategory && category.subcategory.length"
            >
                <div
                    v-for="sub in category.subcategory"
                    :key="sub.id"
                    class="mt-5 mb-10"
                >
                    <h4 class="text-l text-[#4E140E]">{{ sub.name }}</h4>
                    <div
                        class="container pt-5 grid grid-cols-8"
                        v-if="sub.items && sub.items.length"
                    >
                        <div
                            v-for="item in sub.items"
                            :key="item.id"
                            class="relative w-45 h-70 flex flex-col items-center mb-20"
                        >
                            <img
                                :src="`/public/img/${item.icon}.gif`"
                                :alt="item.icon"
                                class="absolute size-30 rounded-full left-[6rem] bottom-[11rem]"
                            />
                            <router-link
                                :to="`/categories/${category.id}/${sub.id}/${item.id}/rate`"
                                class="absolute size-22 right-[-0.7rem] bottom-0"
                            >
                                <p
                                    class="absolute bottom-[1.7rem] right-[2rem] font-medium text-3xl text-[#A8362C]"
                                >
                                    →
                                </p>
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
                                :src="
                                    item.photo ? item.photo.thumbnail_url : ''
                                "
                                :alt="item.title"
                                class="bg-gray-400 w-50 h-70 rounded-full object-fit"
                            />
                            <div class="max-w-45">
                                <h3
                                    class="pt-5 text-xl text-[#4E140E] truncate"
                                >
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
import { useRoute } from "vue-router";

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
            .map((cat) => ({
                ...cat,
                subcategory: cat.subcategory.filter(
                    (sub) => sub.items && sub.items.length
                ),
            }))
            .filter((cat) => cat.subcategory.length > 0);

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
