<template>
    <div
        v-if="loading"
        class="fixed inset-0 flex items-center justify-center bg-white bg-opacity-80 z-50"
    >
        <div class="text-center">
            <div class="w-16 h-16 border-4 border-[#A3D842] border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <div class="text-2xl text-[#4E140E]">Loading...</div>
        </div>
    </div>

    <div v-else-if="item" class="space-y-8">
        <div class="container pt-8 flex items-center max-sm:text-sm">
            <router-link
                :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                :to="`/categories/${route.params.category_id}/${route.params.subcategory_id}`"
                >objects</router-link
            >
            <span :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`">/</span>
            <router-link
                class="truncate inline-block w-20"
                :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                :to="`/categories/${route.params.category_id}/${route.params.subcategory_id}/${item.id}/rate`"
            >
                {{ item.title }}
            </router-link>
        </div>
        <div class="container grid grid-cols-3 gap-8 pt-10 max-sm:grid-cols-1">
            <img
                :src="item.photo.url"
                :alt="item.title"
                class="w-[80%] h-[30vw] bg-gray-300 rounded-full object-cover max-sm:w-[80%] max-sm:h-[100vw] max-sm:m-auto"
            />
            <div class="space-y-4">
                <h1
                    class="text-3xl max-w-[90%] font-medium truncate max-sm:text-2xl"
                    :style="`color: ${colorStore.darkColor ? colorStore.darkColor : 'text-[#4E140E]'}`"
                >
                    {{ item.title }}
                </h1>
                <p class="break-words scrollable max-h-30 max-sm:text-md" :style="`color: ${colorStore.darkColor ? colorStore.darkColor : 'text-[#4E140E]'}`">
                    {{ item.description }}
                </p>
                <div class="space-y-4 liquidGlass-wrapper max-sm:h-20 bg-gray-100/30 border-1 border-white px-10 rounded-full mt-10 relative overflow-hidden" :style="`border: 2px ${color} solid;`">

                    <div class="flex items-center justify-between space-x-4 relative z-10 max-sm:justify-center">
                        <img
                            :src="`/public/img/${item.icon}.gif`"
                            :alt="item.icon"
                            class="size-35 max-sm:size-20"
                        />
                        <div
                            class="px-6 py-3 rounded-full text-center max-sm:text-left max-sm:px-3"
                        >
                            <p
                                class="flex flex-col items-baseline font-medium max-sm:text-sm max-sm:truncate"
                                :style="`color: ${text_color}`"
                            >
                                Average result
                                <span class="text-2xl max-sm:text-xl">{{ item.avg_result }}</span>
                            </p>
                        </div>
                        <img
                            class="-z-1 absolute -right-15 star-animation"
                            :src="`/public/img/${item.icon}.svg`"
                            :alt="item.icon"
                        />
                        <img
                            class="-z-2 absolute -right-15 star-animation2"
                            :src="`/public/img/${item.icon}.svg`"
                            :alt="item.icon"
                        />
                    </div>

                </div>
            </div>

            <div
                class="w-[80%] ml-auto rounded-full flex flex-col h-[30vw] max-sm:ml-0 max-sm:w-full max-sm:h-100 max-sm:py-6"
                :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#FAF5F4'};`"
            >
                <Chart
                    class="text-2xl max-sm:text-sm"
                    :style="`color: ${colorStore.darkColor ? colorStore.darkColor : 'text-[#4E140E]'}`"
                    :avgAttributes="item.avg_attributes"
                    :progressColor="color"
                    title="User average rates"
                />
            </div>
        </div>

        <div class="container">
            <h3
                class="text-center text-3xl font-medium mb-10 mt-15 max-sm:text-2xl"
                :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
            >
                Rate
            </h3>

            <form
                @submit.prevent="addRating"
                v-if="isAuth"
                class="w-full grid grid-cols-3 gap-8 max-sm:grid-cols-1"
            >

                <div class="space-y-4">
                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Idea</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class="text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.idea"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Quality</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class=" text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.quality"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Emotion</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class=" text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.emotion"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Structure</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class=" text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.structure"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>
                </div>

                <div class="space-y-4">
                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Meaning</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class=" text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.meaning"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Re-experience</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class=" text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.re_experience"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Impression</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                :style="`color: ${colorStore.lightColor ? colorStore.lightColor : '#99a1af'}`"
                                class=" text-xs"
                                v-for="n in 10"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#ffd8d4'}; --thumb-color: ${colorStore.darkColor ? colorStore.darkColor : '#a8362c'}`"
                            v-model="rate.impression"
                            type="range"
                            min="1"
                            max="10"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium block mb-2"
                               :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                            >Review</label
                        >
                        <textarea
                            v-model="rate.description"
                            class="w-full resize-none px-4 py-2 rounded-full"
                            :style="`border: 2px solid ${colorStore.darkColor ? colorStore.darkColor : '#FFEEEB'}`"
                            placeholder="Write your review..."
                        ></textarea>
                    </div>
                </div>

                <div
                    class="flex flex-col items-center justify-center space-y-4"
                >
                    <div class="flex flex-col items-center justify-center">
                        <img
                            :src="`/public/img/${result_ico}.gif`"
                            :alt="result_ico"
                            class="size-50 mx-auto"
                        />
                        <p
                            class="px-4 text-center py-2 rounded-full mt-2 w-20"
                            :style="`background: ${result_color}`"
                        >
                            <span
                                class="font-medium"
                                :style="`color: ${result_text_color}`"
                                >{{ result }}</span
                            >
                        </p>
                    </div>
                    <button
                        :disabled="alreadyRated"
                        type="submit"
                        :class="[
                            ` px-6 py-2  font-medium w-50 rounded-full mt-10`,
                            alreadyRated ? 'opacity-50' : 'cursor-pointer nav-animation',
                        ]"
                        :style="`background: ${colorStore.accentColor ? colorStore.accentColor : '#A3D842'}; color: ${colorStore.darkColor ? colorStore.darkColor : '#A8362C'}`"
                    >
                        Rate
                    </button>
                </div>
            </form>
        </div>

        <div class="container mt-12 mb-10">
            <h3
                class="text-center text-3xl font-medium mb-8 mt-15 max-sm:text-2xl"
                :style="`color: ${colorStore.darkColor ? colorStore.darkColor : '#4E140E'}`"
            >
                Last Review
            </h3>
            <div class="mb-10 flex flex-wrap gap-10" v-if="ratings">
                <div
                    class="flex items-center grow justify-between gap-5 w-[28rem] px-14 py-6 rounded-full max-sm:h-20 max-sm:px-6 max-sm:h-25"
                    :style="`background: ${colorStore.blockColor ? colorStore.blockColor : '#FAF5F4'};`"
                    v-for="rate in ratings"
                    :key="rate.id"
                >
                    <div class="flex flex-col gap-3">
                        <div class="flex gap-3 items-center">
                            <img
                                class="size-10 max-sm:size-6 rounded-full bg-gray-500"
                                src="../../img/default-profile.png"
                                alt="default-avatar"
                            />
                            <p>{{ rate.user.username }}</p>
                        </div>
                        <p class="w-[15vw] h-20 scrollable max-sm:h-10 max-sm:w-[30vw] break-words">
                            {{ rate.description }}
                        </p>
                    </div>

                    <p
                        class="font-medium h-30 w-15 rounded-full flex items-center justify-center max-sm:h-8"
                        :style="`background: ${
                            rate_result_color[rate.id]
                        }; color: ${rate_result_text_color[rate.id]}`"
                    >
                        {{ rate.result }}
                    </p>
                </div>
            </div>
            <p v-else class="text-center text-gray-500 mb-10">Nothing yet...</p>
        </div>
    </div>
</template>

<script setup>
import {computed, onMounted, onUnmounted, ref} from "vue";
import { useRoute } from "vue-router";
import Chart from "../components/Chart.vue";
import {Vibrant} from "node-vibrant/browser";
import {colorStore} from '../store/colorStore.js';
import {getPastelColor} from "../functions/getPastelColor.js";
import {hexToRgba} from "../functions/hexToRgba.js";

const token = ref(null);
const route = useRoute();
const isAuth = !!localStorage.getItem("access_token");
const item_id = route.params.item_id;
const item = ref(null);
const ratings = ref(null);
const loading = ref(true);
const alreadyRated = ref(null);
let color = ref("");
let text_color = ref("");
let result_text_color = ref("");
let result_color = ref("");
let rate_result_color = ref({});
let rate_result_text_color = ref({});

const rate = ref({
    idea: 1,
    quality: 1,
    emotion: 1,
    structure: 1,
    meaning: 1,
    re_experience: 1,
    impression: 1,
    description: "",
});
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
        (Number(rate.value.idea) || 1) * weight.idea +
        (Number(rate.value.quality) || 1) * weight.quality +
        (Number(rate.value.emotion) || 1) * weight.emotion +
        (Number(rate.value.structure) || 1) * weight.structure +
        (Number(rate.value.meaning) || 1) * weight.meaning +
        (Number(rate.value.re_experience) || 1) * weight.re_experience +
        (Number(rate.value.impression) || 1) * weight.impression
    ).toFixed(2);

    switch (true) {
        case res <= 5:
            result_ico.value = "dirt";
            result_color.value = "#36281B";
            result_text_color.value = "#AC815A";
            break;
        case res <= 10:
            result_ico.value = "bronze";
            result_color.value = "#8D5E38";
            result_text_color.value = "#422C19";
            break;
        case res <= 15:
            result_ico.value = "silver";
            result_color.value = "#DBE4F3";
            result_text_color.value = "#656C77";
            break;
        case res <= 19:
            result_ico.value = "gold";
            result_color.value = "#E6D370";
            result_text_color.value = "#736A39";
            break;
        case res <= 22:
            result_ico.value = "platinum";
            result_color.value = "#4E6889";
            result_text_color.value = "#BAD9FF";
            break;
        case res <= 25:
            result_ico.value = "diamond";
            result_color.value = "#E0ECEC";
            result_text_color.value = "#6C9191";
            break;
    }

    return res;
});

async function fetchItem() {
    try {
        const response = await axios.post("/graphql", {
            query: `
                query{
                    getItem (id: "${route.params.item_id}") {
                        id
                        title
                        description
                        icon
                        avg_result
                        avg_attributes{
                         idea
                         quality
                         emotion
                         structure
                         meaning
                         re_experience
                         impression
                        }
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
            case item.value.icon === "dirt":
                color.value = "#36281B";
                text_color.value = "#AC815A";
                break;
            case item.value.icon === "bronze":
                color.value = "#8D5E38";
                text_color.value = "#422C19";
                break;
            case item.value.icon === "silver":
                color.value = "#DBE4F3";
                text_color.value = "#656C77";
                break;
            case item.value.icon === "gold":
                color.value = "#E6D370";
                text_color.value = "#736A39";
                break;
            case item.value.icon === "platinum":
                color.value = "#4E6889";
                text_color.value = "#BAD9FF";
                break;
            case item.value.icon === "diamond":
                color.value = "#E0ECEC";
                text_color.value = "#6C9191";
                break;
        }
    } catch (e) {
        console.error("Fetching error: ", e);
        item.value = {};
    }
}

async function getRatings() {
    try {
        const response = await axios.post("/graphql", {
            query: `
                query getRatings($item_id: ID!){
                     getRatings(item_id: $item_id) {
                        id,
                        description,
                        idea,
                        quality,
                        emotion,
                        structure,
                        meaning,
                        re_experience,
                        impression,
                        result,
                        user {
                            id
                            username
                        }
                     }
                }
            `,
            variables: {
                item_id,
            },
        });

        ratings.value = response.data.data.getRatings;

        for (let rating of ratings.value) {
            const res = rating.result;
            switch (true) {
                case res <= 5:
                    rate_result_color.value[rating.id] = "#36281B";
                    rate_result_text_color.value[rating.id] = "#AC815A";
                    break;
                case res <= 10:
                    rate_result_color.value[rating.id] = "#8D5E38";
                    rate_result_text_color.value[rating.id] = "#422C19";
                    break;
                case res <= 15:
                    rate_result_color.value[rating.id] = "#DBE4F3";
                    rate_result_text_color.value[rating.id] = "#656C77";
                    break;
                case res <= 19:
                    rate_result_color.value[rating.id] = "#E6D370";
                    rate_result_text_color.value[rating.id] = "#736A39";
                    break;
                case res <= 22:
                    rate_result_color.value[rating.id] = "#4E6889";
                    rate_result_text_color.value[rating.id] = "#BAD9FF";
                    break;
                case res <= 25:
                    rate_result_color.value[rating.id] = "#E0ECEC";
                    rate_result_text_color.value[rating.id] = "#6C9191";
                    break;
            }
        }
    } catch (e) {
        console.error(e);
    }
}

async function getAlreadyRated() {
    token.value = localStorage.getItem("access_token");
    const response = await axios.post(
        "/graphql",
        {
            query: `
                query getAlreadyRated($item_id: ID!) {
                    getAlreadyRated(item_id: $item_id)
                }
            `,
            variables: {
                item_id,
            },
        },
        {
            headers: {
                Authorization: `Bearer ${token.value}`,
            },
        }
    );
    alreadyRated.value = response.data.data.getAlreadyRated;
}

onMounted(async () => {
    try{
        loading.value = true;
        await fetchItem();
        await getRatings();
        await getAlreadyRated();
        Vibrant.from(item.value.photo.url).getPalette().then(palette => {
            colorStore.value.bgColor = palette.Muted?.hex || "#000";
            colorStore.value.accentColor = palette.Vibrant?.hex || "#fff";
            colorStore.value.darkColor = palette.DarkMuted?.hex || "#222";
            colorStore.value.lightColor = palette.LightMuted?.hex || "#fff";
            colorStore.value.blockColor = getPastelColor(palette.LightVibrant?.hex || "#333", 1, 0.7);

            document.body.style.backgroundColor = hexToRgba(colorStore.value.bgColor, 0.75);

        })
    } catch (e) {
        console.error("Error loading data:", e);
    } finally {
        loading.value = false;
    }
});

onUnmounted(async() => {
    colorStore.value.bgColor = '#FFFBFB';
    colorStore.value.accentColor = '#A3D842';
    colorStore.value.darkColor = '#A8362C';
    colorStore.value.blockColor = '#FAF5F4';
    colorStore.value.lightColor = '#99a1af';

    document.body.style.backgroundColor = "#FFFBFB";
});

async function addRating() {
    try {
        token.value = localStorage.getItem("access_token");
        const response = await axios.post(
            "/graphql",
            {
                query: `
                          mutation AddRating(
                            $item_id: ID!,
                            $description: String,
                            $idea: Int!,
                            $quality: Int!,
                            $emotion: Int!,
                            $structure: Int!,
                            $meaning: Int!,
                            $re_experience: Int!,
                            $impression: Int!,
                            $result: Float!
                          ) {
                            addRating(
                              item_id: $item_id,
                              description: $description,
                              idea: $idea,
                              quality: $quality,
                              emotion: $emotion,
                              structure: $structure,
                              meaning: $meaning,
                              re_experience: $re_experience,
                              impression: $impression,
                              result: $result
                            ) {
                              id
                              user {
                                id
                              }
                            }
                          }
                        `,
                variables: {
                    item_id,
                    description: rate.value.description,
                    idea: parseInt(rate.value.idea),
                    quality: parseInt(rate.value.quality),
                    emotion: parseInt(rate.value.emotion),
                    structure: parseInt(rate.value.structure),
                    meaning: parseInt(rate.value.meaning),
                    re_experience: parseInt(rate.value.re_experience),
                    impression: parseInt(rate.value.impression),
                    result: parseFloat(result.value),
                },
            },
            {
                headers: {
                    Authorization: `Bearer ${token.value}`,
                },
            }
        );
        alreadyRated.value = response.data.data.addRating.user.id;
        await fetchItem();
        await getRatings();
        await getAlreadyRated();
    } catch (e) {
        console.error("add rating error: ", e);
    }
}
</script>

<style scoped>
    input[type="range"]::-webkit-slider-thumb {
        background: var(--thumb-color);
    }
</style>
