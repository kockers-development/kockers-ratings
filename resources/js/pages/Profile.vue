<template>
    <button @click="logout" class="cursor-pointer" type="submit">logout</button>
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
