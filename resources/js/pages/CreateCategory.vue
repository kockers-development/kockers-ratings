<template>
    <form @submit.prevent="createCategory">
        <label>Category name: </label>
        <input v-model="category.name" type="text" />
        <button type="submit" class="cursor-pointer">Create</button>
    </form>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";

const category = ref({ name: "" });
const token = localStorage.getItem("access_token");
const router = useRouter();

const createCategory = async () => {
    try {
        await axios.post(
            "/graphql",
            {
                query: `
                mutation {
                    addCategory(name: "${category.value.name}") {
                        id
                    }
                }
            `,
            },
            {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            }
        );

        await router.push("/categories");
    } catch (e) {
        console.error("Create error", e.message);
    }
};
</script>
