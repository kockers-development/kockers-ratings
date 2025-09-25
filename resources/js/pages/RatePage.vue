<template>

    <div v-if="loading" class="container text-3xl pb-6 pt-2 text-[#4E140E] max-w-[30%]">
        loading...
    </div>

    <div v-else-if="item">

        <div class="container grid grid-cols-3 gap-30 pt-10">
            <img :src="item.photo.url" :alt="item.title" class="w-[90%] h-[35rem] bg-gray-300 rounded-full object-cover">
            <div>
                <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-w-[30%]">{{item.title}}</h1>
                <p class="text-[#4E140E]">
                    {{item.description}}
                </p>
                <form action="" class="bg-gray-500 w-full mt-10 px-20 py-2 flex flex-col">
                    <label>Idea</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>5</label>
                    </div>
                    <input v-model="rate.idea" type="range" min="1" max="5">
                    <label>Quality</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>5</label>
                    </div>
                    <input v-model="rate.quality" type="range" min="1" max="5">
                    <label>Emotion</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>5</label>
                    </div>
                    <input v-model="rate.emotion" type="range" min="1" max="5">
                    <label>Structure</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>5</label>
                    </div>
                    <input v-model="rate.structure" type="range" min="1" max="5">
                    <label>Meaning</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>5</label>
                    </div>
                    <input v-model="rate.meaning" type="range" min="1" max="5">
                    <label>Re-experience</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>5</label>
                    </div>
                    <input v-model="rate.re_experience" type="range" min="1" max="5">
                    <label>Impression</label>
                    <div class="flex justify-between items-center">
                        <label>1</label>
                        <label>10</label>
                    </div>
                    <input v-model="rate.impression" type="range" min="1" max="10">
                    <label>Review</label>
                    <textarea class="resize-none" v-model="rate.description"></textarea>
                    <div class="flex justify-between items-center">
                        <p>{{result}}</p>
                        <div class="flex flex-col justify-center items-center">
                            <img :src="`/img/${result_ico}.gif`" :alt="result_ico" class="size-20">
                            <p>{{result_ico}}</p>
                        </div>
                    </div>
                    <button type="submit" class="cursor-pointer mt-10">Rate</button>
                </form>
            </div>
            <div>
                <div class="flex items-center">
                    <img :src="`/img/${item.icon}.gif`" :alt="item.icon" class="size-50">
                    <div :class="` bg-[${color}] px-10 py-4 rounded-full`">
                        <p class="flex flex-col items-center text-white mix-blend-exclusion">
                            Average result
                            <span>
                            {{item.avg_result}}
                        </span>
                        </p>
                    </div>
                </div>
                <div class="w-full bg-black py-2"></div>
            </div>
        </div>
    </div>
</template>

<script setup>
import {computed, onMounted, ref} from "vue";
import {useRoute} from "vue-router";

    const isAuth = !!localStorage.getItem('access_token');
    const item = ref(null);
    const loading = ref(true);
    const route = useRoute();
    let color = ref("");
    const rate = ref({idea: 1, quality: 1, emotion: 1, structure: 1, meaning: 1, re_experience: 1, impression: 1, description: ""});
    const weight = {
        idea: 0.8,
        quality: 1,
        emotion: 0.6,
        structure: 0.85,
        meaning: 0.85,
        re_experience: 0.5,
        impression: 0.2,
    };
    let result_ico = ref("");
    const result = computed(() => {
        const res = (
            (Number(rate.value.idea)          || 1) * weight.idea +
            (Number(rate.value.quality)       || 1) * weight.quality +
            (Number(rate.value.emotion)       || 1) * weight.emotion +
            (Number(rate.value.structure)     || 1) * weight.structure +
            (Number(rate.value.meaning)       || 1) * weight.meaning +
            (Number(rate.value.re_experience) || 1) * weight.re_experience +
            (Number(rate.value.impression)    || 1) * weight.impression
        ).toFixed(2);

        switch (true) {
            case res <= 5:
                result_ico.value = 'dirt';
                break;
            case res <= 10:
                result_ico.value = 'bronze';
                break;
            case res <= 15:
                result_ico.value = 'silver';
                break;
            case res <= 19:
                result_ico.value = 'gold';
                break;
            case res <= 22:
                result_ico.value = 'platinum';
                break;
            case res <= 25:
                result_ico.value = 'diamond';
                break;
        }

        return res;
    });


    onMounted(async () => {
        try {
            const response = await axios.post("/graphql", {
                query: `
                query{
                    getItem (id: "${route.params.item_id}") {
                        title
                        description
                        icon
                        avg_result
                        subcategory {
                            name
                        }
                        photo {
                            url
                        }
                    }
                }
            `,
            });
            item.value = response.data.data.getItem[0];

            switch (true) {
                case item.value.icon === 'dirt':
                    color.value = "#36281B";
                    break;
                case item.value.icon === 'bronze':
                    color.value = "#8D5E38";
                    break;
                case item.value.icon === 'silver':
                    color.value = "#DBE4F3";
                    break;
                case item.value.icon === 'gold':
                    color.value = "#E6D370";
                    break;
                case item.value.icon === 'platinum':
                    color.value = "#4E6889";
                    break;
                case item.value.icon === 'diamond':
                    color.value = "#E0ECEC";
                    break;
            }
        } catch (e) {
            console.error("Fetching error: ", e);
            item.value = {};
        } finally {
            loading.value = false;
        }
    });
</script>
