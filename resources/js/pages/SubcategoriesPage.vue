<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E]">Subcategories</h1>
    <div class="flex justify-between items-center container">
        <div>
            <router-link to="/" class="text-[#A8362C]">← main page</router-link>
            <span class="text-[#A8362C]">/</span>
            <router-link to="/categories" class="text-[#A8362C]">categories</router-link>
        </div>
        <router-link v-if="isAuth" :to="`/categories/${$route.params.category_id}/create`" class="bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full">Create subcategory</router-link>
    </div>
    <div class="flex flex-col pt-5">
        <router-link class="first:border-y-1 border-b-1 border-[#A8362C] text-[#A8362C] px-[11rem] py-10 text-xl flex font-bold items-center justify-between" v-for="subcategory in subcategories" :to="`/categories/${$route.params.category_id}/${subcategory.id}`" :key="subcategory.id">
            {{subcategory.name}}
            <img src="../../img/nextBlockArrow.svg" class="rotate-[-90deg] size-15" alt="nextBlockArrow">
        </router-link>
    </div>
</template>

<script>

export default {
    name: 'CategoriesPage',
    data() {
        return {
            subcategories: [],
            isAuth: localStorage.getItem('access_token') ? true : false,
        }
    },
    async mounted(){
        try {
            const response = await axios.post('/graphql', {
                query: `
                        query {
                            getSubcategory(category_id: "${this.$route.params.category_id}") {
                                id
                                name
                            }
                        }
                    `
            });
            this.subcategories = response.data.data.getSubcategory;
        } catch (e) {
            console.error('Fetch error: ', e);
            this.subcategories = []
        }
    }
}
</script>
