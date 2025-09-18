<template>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E]">Categories</h1>
    <div class="container flex justify-between items-center">
        <router-link to="/" class="text-[#A8362C]">← main page</router-link>
        <router-link v-if="isAuth" to="/categories/create" class="bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full">Create category</router-link>
    </div>
    <div class="flex flex-col pt-5">
        <router-link class="first:border-y-1 border-b-1 border-[#A8362C] text-[#A8362C] px-[11rem] py-10 text-xl flex font-bold items-center justify-between" v-for="category in categories" :to="`/categories/${category.id}`" :key="category.id">
            {{category.name}}
            <img src="../../img/nextBlockArrow.svg" class="rotate-[-90deg] size-15" alt="nextBlockArrow">
        </router-link>
    </div>
</template>

<script>
    export default {
        name: 'CategoriesPage',
        data() {
            return {
                categories: [],
                isAuth: localStorage.getItem('access_token') ? true : false,
            }
        },
        async mounted(){
            try {
                const response = await axios.post('/graphql', {
                    query: `
                        query {
                            getCategory {
                                id
                                name
                            }
                        }
                    `
                });
                this.categories = response.data.data.getCategory;
            } catch (e) {
                console.error('Fetch error: ', e);
                this.categories = []
            }
        }
    }
</script>
