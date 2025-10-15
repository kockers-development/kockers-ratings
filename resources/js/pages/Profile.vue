<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Profile</h1>
    <div class="container">
        <button @click="logout" class="cursor-pointer bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full nav-animation max-sm:text-[0.9rem]" type="submit">Logout</button>
    </div>
</template>

<script setup>
import {useRouter} from "vue-router";

const token = localStorage.getItem('access_token')
const router = useRouter();
async function logout () {
    try {
        await axios.post('/graphql', {
            query: `
                            mutation: {
                                logout
                            }
                        `
        }, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });
        localStorage.clear();

        if (window.updateAuthStatus) {
            window.updateAuthStatus(false);
        }

        await router.push('/');
    } catch (e) {
        console.error('Logout Error: ', e);
    }
}
</script>
