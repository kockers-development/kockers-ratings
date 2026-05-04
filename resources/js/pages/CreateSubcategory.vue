<template>
    <div class="container pt-2">
        <router-link class="text-[#4E140E]" :to="`/categories/${route.params.category_id}`">← Back</router-link>
    </div>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Create subcategory</h1>
    <form autocomplete="on" class="container flex flex-col w-60 gap-5 pt-10" @submit.prevent="createSubcategory">
        <label class="text-[#4E140E] ml-4">Subcategory name: </label>
        <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4 inputs-animation" placeholder="Subcategory name" v-model="subcategory.name" type="text" />
        <button type="submit" class="cursor-pointer bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full nav-animation">Create</button>
        <div v-if="error" class="bg-[#D84C42] border-2 border-[#A8362C] text-[#A8362C] font-bold text-xs px-6 text-center rounded-full py-3">{{error}}</div>
    </form>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";

const subcategory = ref({ name: "" });
const token = localStorage.getItem("access_token");
const route = useRoute();
const router = useRouter();
const category_id = route.params.category_id;
const error = ref("");

async function createSubcategory() {
    try {
        const query = `
            mutation ($name: String!, $category_id: ID!) {
                addSubcategory(name: $name, category_id: $category_id) {
                    id
                }
            }
        `;

        const response = await axios.post(
            "/graphql",
            {
                query,
                variables: {
                    name: subcategory.value.name,
                    category_id,
                },
            },
            {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            }
        );

        if (response.data.errors && response.data.errors.length > 0) {
            error.value = response.data.errors
                .map(err => err?.extensions?.debugMessage || err.message)
                .join(', ');
        } else {
            await router.push(`/categories/${category_id}`);
        }
    } catch (e) {
        console.error("Create error", e.response?.data ?? e.message);
    }
}
</script>
