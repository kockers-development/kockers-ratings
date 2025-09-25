<template>
    <form @submit.prevent="createSubcategory">
        <label>Subcategory name: </label>
        <input v-model="subcategory.name" type="text" />
        <button type="submit" class="cursor-pointer">Create</button>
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

async function createSubcategory() {
    try {
        const query = `
            mutation ($name: String!, $category_id: ID!) {
                addSubcategory(name: $name, category_id: $category_id) {
                    id
                }
            }
        `;

        await axios.post(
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

        await router.push(`/categories/${category_id}`);
    } catch (e) {
        console.error("Create error", e.response?.data ?? e.message);
    }
}
</script>
