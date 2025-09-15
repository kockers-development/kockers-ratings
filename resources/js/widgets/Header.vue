<template>
    <header class="container flex justify-between pt-4 pb-4 items-center">
        <router-link to="/">
            <img src="../../img/logo.svg" alt="logo" class="w-11 h-11">
        </router-link>
        <nav class="flex gap-3 items-center">
            <div class="bg-white rounded-[200px] px-10 py-4">
                <router-link to="">поиск</router-link>
                <router-link to="">категории</router-link>
                <router-link to="">топ по оценкам</router-link>
                <router-link to="">избранное</router-link>
            </div>
            <router-link to="/registration" class="size-14 bg-gray-300 rounded-full"></router-link>
        </nav>
    </header>
</template>

<script>
    export default {
        name: "Header"
    }
</script>
