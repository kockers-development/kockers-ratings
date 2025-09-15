<template>
    <Header/>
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

<script>
export default {
    name: "RegisterPage",
    data() {
        return {
            user: {},
        }
    },
    methods: {
        async registerUser () {
            try {
                await axios.post('/graphql', {
                    query: `
                        mutation {
                            registration(username: "${this.user.username}", email: "${this.user.email}", password: "${this.user.password}"){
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
                this.$router.push('/');
            } catch (e) {
                console.error("Ошибка: " + (e.response?.data?.error || e.message))
            }
        }
    }
}
</script>
