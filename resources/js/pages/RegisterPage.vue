<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Registration</h1>
    <form class="container flex flex-col w-60 gap-5 pt-10" @submit.prevent="registerUser">
        <div>
            <label class="text-[#4E140E] ml-4">Username:</label>
            <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4 inputs-animation" type="text" v-model="user.username" placeholder="Username">
        </div>
        <div>
            <label class="text-[#4E140E] ml-4">Email:</label>
            <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4 inputs-animation" type="email" v-model="user.email" placeholder="Email">
        </div>
        <div>
            <label class="text-[#4E140E] ml-4">Password:</label>
            <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4 inputs-animation" type="password" v-model="user.password" placeholder="Password">
        </div>
        <div>
            <label class="text-[#4E140E] ml-4">Confirm password:</label>
            <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4 inputs-animation" type="password" v-model="confirmPassword" placeholder="Confirm password">
        </div>
        <div class="flex items-center justify-center gap-3">
            <input required ref="checked" type="checkbox" v-model="accepted">
            <label class="text-gray-400">I agree with the privacy policy</label>
        </div>
        <button :disabled="!accepted" type="submit" :class="[`bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full`, !accepted ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer nav-animation' ]">Register</button>
        <div v-if="error" class="text-[#D84C42] border-2 border-[#D84C42] bg-[#A8362C] font-bold text-xs px-6 text-center rounded-full py-3">{{error}}</div>
    </form>
</template>

<script setup>
import {ref} from "vue";
import {useRouter} from "vue-router";


const router = useRouter();
const user = ref({username: "", email: "", password: ""});
const confirmPassword = ref("");
const accepted = ref(false);
const error = ref("");

async function registerUser () {
    error.value = null;

    if (user.value.password !== confirmPassword.value) {
        error.value = "Пароли не совпадают!";
        return;
    }

    if (!accepted.value) {
        error.value = "Вы должны согласиться с политикой конфиденциальности.";
        return;
    }

    try {
        const response = await axios.post('/graphql', {
            query: `
                        mutation {
                            registration(username: "${user.value.username}", email: "${user.value.email}", password: "${user.value.password}") {
                                username
                            }
                        }
                    `
        });
        if (response.data.errors && response.data.errors.length > 0) {
            error.value = response.data.errors
                .map(err => err?.extensions?.debugMessage || err.message)
                .join(', ');
        } else {
            await router.push('/login');
        }
    } catch (e) {
        console.error("Ошибка: " + (e.response?.data?.error || e.message))
    }
}
</script>
