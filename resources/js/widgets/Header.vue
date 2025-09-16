<template>
    <header class="container flex justify-between pt-4 pb-4 items-center">
        <router-link to="/">
            <img src="../../img/logo.svg" alt="logo" class="w-11 h-11">
        </router-link>
        <nav class="flex gap-3 items-center">
            <div class="bg-red-500 rounded-[200px] px-2 py-4">
                <router-link to="" class="px-5 py-3 bg-gray-400 rounded-full">поиск</router-link>
                <router-link to=""  class="px-5 py-3 bg-gray-400 rounded-full">категории</router-link>
                <router-link to=""  class="px-5 py-3 bg-gray-400 rounded-full">избранное</router-link>
            </div>
            <div v-if="role" class="bg-red-500 rounded-[200px] px-2 py-4">
                <router-link to="" class="px-5 py-3 bg-gray-400 rounded-full">админ панель</router-link>
            </div>
            <router-link v-if="!token" to="/login" class="size-14 bg-gray-300 rounded-full"></router-link>
            <router-link v-else to="/profile" class="size-14 bg-gray-300 rounded-full"></router-link>
        </nav>
    </header>
</template>

<script>
    export default {
        name: "Header",
        data() {
            return {
                token: localStorage.getItem('access_token'),
                role: localStorage.getItem('role') == 'admin' ? true : false,
            }
        }
    }
</script>
