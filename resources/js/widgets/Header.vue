<template>
    <header class="container flex justify-between pt-4 pb-4 items-center">
        <img src="../../img/logo.svg" alt="logo" class="w-11 h-11">
        <nav class="flex gap-3 items-center">
            <div class="bg-white rounded-[200px] px-4 py-2">
                <router-link to="">а</router-link>
                <router-link to="">ю</router-link>
                <router-link to="">б</router-link>
                <router-link to="">ц</router-link>
            </div>
            <router-link to="">Личный кабинет</router-link>
        </nav>
    </header>
</template>

<script>
    export default {
        name: "Header"
    }
</script>
