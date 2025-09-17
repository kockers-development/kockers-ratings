<template>
    <header class="container flex justify-between pt-4 pb-4 items-center">
        <div class="flex items-end gap-5">
            <router-link to="/">
                <img src="../../img/logo.svg" alt="logo" class="w-11 h-11">
            </router-link>
            <div class="text-[#A8362C] border-2 border-[#A8362C] rounded-full px-2 font-bold">Beta v.0.1</div>
        </div>
        <nav class="flex gap-3 items-center">
            <div class="bg-red-500 rounded-[200px] px-2 py-4">
                <router-link to="/search" class="px-5 py-3 bg-gray-400 rounded-full">поиск</router-link>
                <router-link to="/categories"  class="px-5 py-3 bg-gray-400 rounded-full">категории</router-link>
                <router-link to="/favorites"  class="px-5 py-3 bg-gray-400 rounded-full">избранное</router-link>
            </div>
<!--            <div v-if="role" class="bg-red-500 rounded-[200px] px-2 py-4">-->
<!--                <router-link to="" class="px-5 py-3 bg-gray-400 rounded-full">админ панель</router-link>-->
<!--            </div>-->
            <router-link v-if="isAuth" to="/profile" class="size-14 bg-gray-300 rounded-full"></router-link>
            <router-link v-else to="/login" class="size-14 bg-gray-300 rounded-full"></router-link>
        </nav>
    </header>
</template>

<script>
    export default {
        name: "Header",
        data() {
            return {
                isAuth: !!localStorage.getItem('access_token')
            }
        },
        mounted() {
            window.updateAuthStatus = (status) => {
                this.isAuth = status;
            }
        }
    }
</script>
