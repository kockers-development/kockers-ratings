<template>
    <form @submit.prevent="createSubcategory">
        <label>Subcategory name: </label>
        <input v-model="subcategory.name" type="text">
        <button type="submit" class="cursor-pointer">Create</button>
    </form>
</template>

<script>
export default {
    name: 'CreateSubcategory',
    data(){
        return {
            subcategory: {},
            token: localStorage.getItem('access_token'),
            category_id: this.$route.params.category_id,
        }
    },
    methods: {
        async createSubcategory () {
            try {
                await axios.post('/graphql', {
                    query: `
                            mutation {
                                addSubcategory(name: "${this.subcategory.name}", category_id: "${this.category_id}") {
                                    id
                                }
                            }
                        `
                }, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                this.$router.push(`/categories/${this.category_id}`);
            } catch (e) {
                console.error("Create error", e.message);
            }
        }
    }
}
</script>
