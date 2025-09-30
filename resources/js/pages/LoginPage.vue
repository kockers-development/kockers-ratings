<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E]">Login</h1>
    <form class="container flex flex-col w-60 gap-5 pt-10" @submit.prevent="loginUser">
        <div>
            <label class="text-[#4E140E] ml-4">Email:</label>
            <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4"  type="email" v-model="user.email" placeholder="Email">
        </div>
        <div class="mb-5">
            <label class="text-[#4E140E] ml-4">Password:</label>
            <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4" type="password" v-model="user.password" placeholder="Password">
            <router-link class="text-xs ml-4 text-gray-400" to="/registration">If you don`t have account. Register!</router-link>
        </div>

        <button type="submit" class="cursor-pointer bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full nav-animation">Login</button>
        <div v-if="error" class="bg-[#D84C42] border-2 border-[#A8362C] text-[#A8362C] font-bold text-xs px-6 text-center rounded-full py-3">{{error}}</div>
    </form>
</template>

<script setup>
import {ref} from "vue";
import {useRouter} from "vue-router";

const user = ref({email: "", password: ""});
const router = useRouter();
const error = ref("");

async function loginUser () {
    try {
        const response = await axios.post('/graphql', {
            query: `
                        mutation {
                            login(email: "${user.value.email}", password: "${user.value.password}"){
                                user {
                                    id
                                    username
                                    email
                                }
                                token
                            }
                        }
                    `
        });

        if (response.data.errors && response.data.errors.length > 0) {
            error.value = response.data.errors
                .map(err => err?.extensions?.debugMessage || err.message)
                .join(', ');
            return;
        }

        const loginData = response.data.data.login;
        localStorage.setItem('id', loginData.user.id);
        localStorage.setItem('username', loginData.user.username);
        localStorage.setItem('email', loginData.user.email);
        localStorage.setItem('access_token', loginData.token);
        if (window.updateAuthStatus) {
            window.updateAuthStatus(true);
        }
        await router.push('/');

    } catch (e) {
        console.error("Ошибка: " + (e.response?.data?.error || e.message))
    }
}
</script>

