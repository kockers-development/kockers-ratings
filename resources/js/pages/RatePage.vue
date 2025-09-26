<template>
    <div
        v-if="loading"
        class="container text-3xl pb-6 pt-2 text-[#4E140E] max-w-[30%]"
    >
        loading...
    </div>

    <div v-else-if="item" class="space-y-8">
        <!-- Первая секция -->
        <div class="container grid grid-cols-3 gap-8 pt-10">
            <img
                :src="item.photo.url"
                :alt="item.title"
                class="w-[80%] h-[30vw] bg-gray-300 rounded-full object-cover"
            />
            <div class="space-y-4">
                <h1 class="text-3xl text-[#4E140E] max-w-[90%] font-medium">
                    {{ item.title }}
                </h1>
                <p class="text-[#4E140E]">
                    {{ item.description }}
                </p>
                <div class="space-y-4 bg-gray-100 px-10 rounded-full mt-10">
                    <div class="flex items-center justify-between space-x-4">
                        <img
                            :src="`/img/${item.icon}.gif`"
                            :alt="item.icon"
                            class="size-35"
                        />
                        <div
                            class="px-6 py-3 rounded-full"
                            :style="`background: ${color}`"
                        >
                            <p
                                class="flex flex-col items-center text-white font-medium text-shadow-xs"
                            >
                                Average result
                                <span>{{ item.avg_result }}</span>
                            </p>
                        </div>
                    </div>
                </div>
            </div>

            <div class="w-[80%] ml-auto bg-black h-[30vw]"></div>
        </div>

        <div class="container">
            <h3
                class="text-center text-3xl text-[#4E140E] font-medium mb-10 mt-15"
            >
                Rate
            </h3>

            <form
                @submit.prevent="addRating"
                v-if="isAuth"
                class="w-full grid grid-cols-3 gap-8"
            >
                <!-- Левая колонка формы -->
                <div class="space-y-4">
                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Idea</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.idea"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Quality</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.quality"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Emotion</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.emotion"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Structure</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.structure"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>
                </div>

                <!-- Средняя колонка формы -->
                <div class="space-y-4">
                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Meaning</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.meaning"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Re-experience</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 5"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.re_experience"
                            type="range"
                            min="1"
                            max="5"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Impression</label
                        >
                        <div class="flex justify-between items-center mb-1">
                            <span
                                class="text-gray-400 text-xs"
                                v-for="n in 10"
                                :key="n"
                                >{{ n }}</span
                            >
                        </div>
                        <input
                            v-model="rate.impression"
                            type="range"
                            min="1"
                            max="10"
                            class="w-full"
                        />
                    </div>

                    <div>
                        <label class="font-medium text-[#4E140E] block mb-2"
                            >Review</label
                        >
                        <textarea
                            v-model="rate.description"
                            class="w-full resize-none border-2 border-[#FFD8D4] px-4 py-2 rounded-full"
                            placeholder="Write your review..."
                        ></textarea>
                    </div>
                </div>

                <!-- Правая колонка формы -->
                <div
                    class="flex flex-col items-center justify-center space-y-4"
                >
                    <div class="flex flex-col items-center justify-center">
                        <img
                            :src="`/img/${result_ico}.gif`"
                            :alt="result_ico"
                            class="size-50 mx-auto"
                        />
                        <p
                            class="px-4 text-center py-2 rounded-full mt-2 w-20"
                            :style="`background: ${result_color}`"
                        >
                            <span
                                class="text-white font-medium text-shadow-xs"
                                >{{ result }}</span
                            >
                        </p>
                    </div>
                    <button
                        type="submit"
                        class="cursor-pointer bg-[#A3D842] px-6 py-2 text-[#A8362C] font-medium w-50 rounded-full mt-10"
                    >
                        Rate
                    </button>
                </div>
            </form>
        </div>

        <div class="container mt-12 mb-10">
            <h3
                class="text-center text-3xl text-[#4E140E] font-medium mb-8 mt-15"
            >
                Last Review
            </h3>
            <p class="text-center text-gray-500">Nothing yet...</p>
        </div>
    </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";

const token = ref(null);
const route = useRoute();
const isAuth = !!localStorage.getItem("access_token");
const item_id = route.params.item_id;
const item = ref(null);
const loading = ref(true);
let color = ref("");
let result_color = ref("");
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
            break;
        case res <= 10:
            result_ico.value = "bronze";
            result_color.value = "#8D5E38";
            break;
        case res <= 15:
            result_ico.value = "silver";
            result_color.value = "#DBE4F3";
            break;
        case res <= 19:
            result_ico.value = "gold";
            result_color.value = "#E6D370";
            break;
        case res <= 22:
            result_ico.value = "platinum";
            result_color.value = "#4E6889";
            break;
        case res <= 25:
            result_ico.value = "diamond";
            result_color.value = "#E0ECEC";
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
            case item.value.icon === "dirt":
                color.value = "#36281B";
                break;
            case item.value.icon === "bronze":
                color.value = "#8D5E38";
                break;
            case item.value.icon === "silver":
                color.value = "#DBE4F3";
                break;
            case item.value.icon === "gold":
                color.value = "#E6D370";
                break;
            case item.value.icon === "platinum":
                color.value = "#4E6889";
                break;
            case item.value.icon === "diamond":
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
        console.log(item_id);
        console.log(token.value);
        console.log(response.data.data.addRating);
    } catch (e) {
        console.error("add rating error: ", e);
    }
}
</script>
