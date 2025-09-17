<template>
    <h1>Login</h1>
    <form @submit.prevent="loginUser">
        <label>Email:</label>
        <input type="email" v-model="user.email">
        <label>Password:</label>
        <input type="password" v-model="user.password">
        <button type="submit" class="cursor-pointer">login</button>
    </form>
</template>

<script>
export default {
    name: "LoginPage",
    data() {
        return {
            user: {},
        }
    },
    methods: {
        async loginUser () {
            try {
                const response = await axios.post('/graphql', {
                    query: `
                        mutation {
                            login(email: "${this.user.email}", password: "${this.user.password}"){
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
                const loginData = response.data.data.login;
                localStorage.setItem('id', loginData.user.id);
                localStorage.setItem('username', loginData.user.username);
                localStorage.setItem('email', loginData.user.email);
                localStorage.setItem('access_token', loginData.token);
                if (window.updateAuthStatus) {
                    window.updateAuthStatus(true);
                }
                this.$router.push('/');
            } catch (e) {
                console.error("Ошибка: " + (e.response?.data?.error || e.message))
            }
        }
    }
}
</script>

