<template>
    <Header/>
    <router-view></router-view>
</template>

<script>
import {onMounted, onUnmounted} from "vue";
import Header from "@/widgets/Header.vue";

    export default {
        name: 'App',
        components: {Header},
        setup() {
            let interval = null;

            const refreshToken = async () => {
                try {
                    const token = localStorage.getItem("access_token");

                    if (!token) {
                        return;
                    }

                    const response = await axios.post('/graphql', {
                        query: `
                        mutation {
                            refreshToken {
                                token
                            }
                        }
                    `
                    }, {
                        headers: {
                            'Authorization': `Bearer ${token}`
                        }
                    });
                    const newToken = response.data.data.refreshToken.token;
                    localStorage.setItem("access_token", newToken);
                } catch (e) {
                    console.error("Ошибка: ", e.message);
                }
            };
            onMounted(() => {
                refreshToken();
                const expires = 60*60*23*1000;
                interval = setInterval(refreshToken, expires);
            });
            onUnmounted(() => {
                clearInterval(interval);
            });
        }

    };
</script>
