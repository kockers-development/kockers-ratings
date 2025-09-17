<template>
    <button @click="logout" class="cursor-pointer" type="submit">logout</button>
</template>
<script>
    export default {
        name: 'Profile',
        data() {
            return {
                token: localStorage.getItem('access_token'),
            }
        },
        methods: {
            async logout () {
                try {
                    await axios.post('/graphql', {
                        query: `
                            mutation: {
                                logout
                            }
                        `
                    }, {
                        headers: {
                            "Authorization": `Bearer ${this.token}`
                        }
                    });
                    localStorage.clear();

                    if (window.updateAuthStatus) {
                        window.updateAuthStatus(false);
                    }

                    this.$router.push('/');
                } catch (e) {
                    console.error('Logout Error: ', e);
                }
            }
        }
    }
</script>
