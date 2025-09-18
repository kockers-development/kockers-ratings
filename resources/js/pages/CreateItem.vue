<template>
    <form @submit.prevent="createItem">
        <label>Object title:</label>
        <input type="text" v-model="item.title">
        <label>Object description:</label>
        <textarea v-model="item.description"></textarea>
        <button type="submit" class="cursor-pointer">Create</button>
    </form>
</template>

<script>
export default {
    name: 'CreateItem',
    data(){
        return {
            item: {},
            token: localStorage.getItem('access_token'),
            category_id: this.$route.params.category_id,
            subcategory_id: this.$route.params.subcategory_id,
        }
    },
    methods: {
        async createItem () {
            try {
                await axios.post('/graphql', {
                    query: `
                    mutation {
                        addItems(title: "${this.item.title}", description: "${this.item.description}", subcategory_id: "${this.subcategory_id}") {
                            id
                        }
                    }
                `
                }, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                this.$router.push(`/categories/${this.category_id}/${this.subcategory_id}`);
            } catch (e) {
                console.error("Create Error: ", e.message)
            }
        }
    }
}
</script>
