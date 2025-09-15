<template>
    <Header/>
    <main class="container">
        <section class="relative">
            <img src="" alt="best-rate" class="w-[100%] h-90 bg-gray-600 rounded-full">
            <h1 class="absolute bottom-0 top-40 text-[18vw] w-[100%] leading-none font-black text-[#A8362C]">RATE ME.</h1>
            <router-link to="" class="absolute bottom-0 top-90 right-60 text-[#A8362C] font-bold w-[400px] h-[150px] flex items-center justify-center bg-[#A3D842] rounded-[100%] text-2xl">Rate →</router-link>
            <img src="../../img/nextBlockArrow.svg" alt="blockArrow" class="mt-70 mb-30 w-25 m-auto">
        </section>
        <section class="flex flex-col justify-center items-center gap-7">
            <h2 class="text-5xl font-bold w-[600px] text-center">LAST RATINGS, IT`S TIME TO RATE.</h2>
            <h3 class="text-2xl w-[600px] text-center">You can rate any object.</h3>
        </section>
        <section class="mt-10">
            <h3 class="text-xl">Most popular categories.</h3>
            <div class="flex justify-between items-center mt-5">
                <div class="w-[500px] h-30 bg-black rounded-full"></div>
                <div class="w-[500px] h-30 bg-black rounded-full"></div>
                <div class="w-[500px] h-30 bg-black rounded-full"></div>
            </div>
        </section>
        <section class="mt-10">
            <h3 class="text-xl">Films.</h3>
        </section>
    </main>
</template>

<script>
    export default {
        name: 'HomePage',
    }
</script>
