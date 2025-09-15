<template>
    <router-view></router-view>
</template>

<script>
import {onMounted, onUnmounted} from "vue";

    export default {
        name: 'App',
        setup() {
            let interval = null;

            const refreshToken = async () => {
                try {
                    const token_type = "Bearer";
                    const token = localStorage.getItem("access_token");

                    if (!token_type || !token) {
                        return;
                    }

                    const response = await axios.post('/graphql', {
                        headers: {
                            'Authorization': `${token_type} ${token}`,
                        },
                        query: {
                            mutation: {
                                refreshToken: {
                                    token
                                }
                            }
                        },
                    });
                    const newToken = response.data.data.refreshToken.token;
                    localStorage.setItem("access_token", newToken);
                } catch (e) {
                    console.error("Ошибка: ", e.message);
                }
            };
            onMounted(() => {
                refreshToken();
                const expires = 60*60*24*1000;
                interval = setInterval(refreshToken, expires);
            });
            onUnmounted(() => {
                clearInterval(interval);
            });
        }

    };
</script>
