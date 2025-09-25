<template>
    <main class="container pt-8">
        <section class="flex gap-[10vw] items-center">
            <img
                src="../../img/test.jpeg"
                alt="best-rate"
                class="w-[30%] h-[43rem] bg-gray-300 rounded-full object-cover"
            />
            <h1
                class="text-[18vw] w-[100%] leading-none font-black text-[#A8362C] flex flex-col"
            >
                RATE <span class="flex items-center justify-between">
                ME.
                <router-link
                to=""
                class="mt-10 text-[#A8362C] font-bold w-[10rem] h-[16rem] flex items-center justify-center bg-[#A3D842] rounded-full text-2xl">Rate →</router-link>
            </span>
            </h1>
        </section>


        <img
            src="../../img/nextBlockArrow.svg"
            alt="blockArrow"
            class="mt-30 mb-30 w-25 m-auto"
        />

        <section class="flex flex-col justify-center items-center gap-7">
            <h2 class="text-5xl font-bold w-[600px] text-[#4E140E] text-center">
                LAST RATINGS, IT`S TIME TO RATE.
            </h2>
            <h3 class="text-2xl w-[600px] text-[#4E140E] text-center">
                You can rate any object.
            </h3>
        </section>
        <section class="mt-10" v-if="categories && categories.length">
            <h3 class="text-xl text-[#4E140E]">Most popular categories.</h3>
            <div class="flex justify-between items-center mt-5">
                <router-link
                    v-for="category in categories"
                    :to="`/categories/${category.id}`"
                    :key="category.id"
                    class="w-[500px] h-30 bg-black rounded-full text-white flex items-center justify-center"
                    >{{ category.name }}</router-link
                >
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
            <h3 class="text-xl text-[#4E140E]">{{ category.name }}.</h3>
            <div v-if="items"></div>
            <div class="text-[#4E140E]" v-else>Nothing...</div>
        </section>
    </main>
</template>

<script setup>
import { onMounted, ref } from "vue";

const categories = ref([]);

onMounted(async () => {
    try {
        const response = await axios.post("/graphql", {
            query: `
                        query{
                            getPopularCategory {
                                id
                                name
                            }
                        }
                    `,
        });
        categories.value = response.data.data.getPopularCategory;
    } catch (e) {
        console.error("Error fetching categories: ", e);
        categories.value = [];
    }
});
</script>
