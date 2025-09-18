<template>
    <form @submit.prevent="createCategory">
        <label>Category name: </label>
        <input v-model="category.name" type="text">
        <button type="submit" class="cursor-pointer">Create</button>
    </form>
</template>

<script>
    export default {
        name: 'CreateCategory',
        data(){
            return {
                category: {},
                token: localStorage.getItem('access_token')
            }
        },
        methods: {
            async createCategory () {
                try {
                    await axios.post('/graphql', {
                        query: `
                            mutation {
                                addCategory(name: "${this.category.name}") {
                                    id
                                }
                            }
                        `
                    }, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    });

                    this.$router.push('/categories');
                } catch (e) {
                    console.error("Create error", e.message);
                }
            }
        }
    }
</script>
