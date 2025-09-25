<template>
    <h1>Registration</h1>
    <form @submit.prevent="registerUser">
        <label>Username:</label>
        <input type="text" v-model="user.username">
        <label>Email:</label>
        <input type="email" v-model="user.email">
        <label>Password:</label>
        <input type="password" v-model="user.password">
        <button type="submit" class="cursor-pointer">Register</button>
    </form>
</template>

<script setup>
import {ref} from "vue";
import {useRouter} from "vue-router";


const router = useRouter();
const user = ref({username: "", email: "", password: ""});

async function registerUser () {
    try {
        await axios.post('/graphql', {
            query: `
                        mutation {
                            registration(username: "${user.value.username}", email: "${user.value.email}", password: "${user.value.password}") {
                                username
                            }
                        }
                    `
        });
        await router.push('/login');
    } catch (e) {
        console.error("Ошибка: " + (e.response?.data?.error || e.message))
    }
}
</script>
