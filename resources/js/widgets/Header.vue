<template>
    <header class="container flex justify-between pt-4 pb-4 items-center">
        <div class="flex items-end gap-5">
            <router-link to="/">
                <img src="../../img/logo.svg" alt="logo" class="size-14">
            </router-link>
            <div class="text-[#A8362C] border-2 border-[#A8362C] rounded-full px-2 font-bold">Closed_beta v.0.1.0</div>
        </div>
        <nav class="flex gap-3 items-center">
            <div class="flex items-center rounded-full px-2 py-2">
                <router-link to="/search" class="px-8 py-3 rounded-full nav-animation" :class="{'bg-[#A3D842]' : route.path.startsWith('/search')}">
                    <svg class="size-6" xmlns="http://www.w3.org/2000/svg" width="124" height="120" viewBox="0 0 124 120" fill="none">
                        <path fill-rule="evenodd" clip-rule="evenodd" d="M11 49.5012C11.0002 29.7034 24.9859 12.6628 44.4034 8.80115C63.8214 4.93953 83.2631 15.3325 90.8379 33.6239C98.4133 51.9155 92.0119 73.0106 75.5495 84.008C59.0871 95.0054 37.1481 92.8423 23.1506 78.8411C15.3705 71.0591 10.9999 60.5051 11 49.5012Z" stroke="#A8362C" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M94 91L112 109" stroke="#A8362C" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </router-link>
                <router-link to="/categories"  class="px-8 py-3 rounded-full nav-animation" :class="{'bg-[#A3D842]' : route.path.startsWith('/categories')}">
                    <svg class="size-6" xmlns="http://www.w3.org/2000/svg" width="127" height="127" viewBox="0 0 127 127" fill="none">
                        <path d="M89.9583 52.9167H100.542C111.125 52.9167 116.417 47.625 116.417 37.0417V26.4584C116.417 15.875 111.125 10.5834 100.542 10.5834H89.9583C79.3749 10.5834 74.0833 15.875 74.0833 26.4584V37.0417C74.0833 47.625 79.3749 52.9167 89.9583 52.9167Z" stroke="#A8362C" stroke-width="10" stroke-miterlimit="10" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M26.4583 116.417H37.0416C47.6249 116.417 52.9166 111.125 52.9166 100.542V89.9584C52.9166 79.375 47.6249 74.0834 37.0416 74.0834H26.4583C15.8749 74.0834 10.5833 79.375 10.5833 89.9584V100.542C10.5833 111.125 15.8749 116.417 26.4583 116.417Z" stroke="#A8362C" stroke-width="10" stroke-miterlimit="10" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M31.7499 52.9167C43.44 52.9167 52.9166 43.4401 52.9166 31.75C52.9166 20.06 43.44 10.5834 31.7499 10.5834C20.0599 10.5834 10.5833 20.06 10.5833 31.75C10.5833 43.4401 20.0599 52.9167 31.7499 52.9167Z" stroke="#A8362C" stroke-width="10" stroke-miterlimit="10" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M95.2499 116.417C106.94 116.417 116.417 106.94 116.417 95.25C116.417 83.5602 106.94 74.0834 95.2499 74.0834C83.5601 74.0834 74.0833 83.5602 74.0833 95.25C74.0833 106.94 83.5601 116.417 95.2499 116.417Z" stroke="#A8362C" stroke-width="10" stroke-miterlimit="10" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </router-link>
                <router-link to="/favorites"  class="px-8 py-3 rounded-full nav-animation" :class="{'bg-[#A3D842]' : route.path.startsWith('/favorites')}">
                    <svg class="size-6" xmlns="http://www.w3.org/2000/svg" width="124" height="108" viewBox="0 0 124 108" fill="none">
                        <g clip-path="url(#clip0_34_2)">
                            <path d="M62 17.1175L58.8833 20.1188C59.6988 20.9665 60.824 21.4454 62 21.4454C63.176 21.4454 64.3012 20.9665 65.1167 20.1188L62 17.1175ZM33.1663 80.1335C31.3217 78.6147 28.5957 78.8795 27.0776 80.7249C25.5595 82.5704 25.8242 85.2981 27.6688 86.8169L33.1663 80.1335ZM6.29799 62.7676C7.44427 64.8646 10.0727 65.635 12.1686 64.4878C14.2646 63.3406 15.0344 60.711 13.8881 58.6139L6.29799 62.7676ZM8.65116 38.102C8.65116 25.6903 15.6607 15.2819 25.2289 10.9059C34.5243 6.65466 47.0142 7.7805 58.8833 20.1188L65.1167 14.1163C51.0332 -0.523669 34.6859 -2.93651 21.6323 3.03353C8.85135 8.87886 0 22.4518 0 38.102H8.65116ZM41.7991 97.901C44.7533 100.231 47.9248 102.716 51.1388 104.595C54.3518 106.473 58.0182 108 62 108V99.3442C60.2144 99.3442 58.1133 98.6477 55.5036 97.1214C52.8949 95.5962 50.1887 93.4963 47.1549 91.1033L41.7991 97.901ZM82.201 97.901C90.4289 91.4108 100.946 83.9749 109.197 74.6797C117.595 65.2177 124 53.4833 124 38.102H115.349C115.349 50.7822 110.163 60.5557 102.728 68.9323C95.1449 77.4755 85.5865 84.2086 76.8454 91.1033L82.201 97.901ZM124 38.102C124 22.4518 115.149 8.87886 102.367 3.03353C89.314 -2.93651 72.9668 -0.523669 58.8833 14.1163L65.1167 20.1188C76.9855 7.7805 89.4755 6.65466 98.7709 10.9059C108.339 15.2819 115.349 25.6903 115.349 38.102H124ZM76.8454 91.1033C73.8111 93.4963 71.1051 95.5962 68.4964 97.1214C65.8867 98.6477 63.7856 99.3442 62 99.3442V108C65.9818 108 69.6482 106.473 72.8612 104.595C76.0754 102.716 79.2464 100.231 82.201 97.901L76.8454 91.1033ZM47.1549 91.1033C42.5645 87.4828 37.8995 84.0309 33.1663 80.1335L27.6688 86.8169C32.4573 90.7599 37.5156 94.5223 41.7991 97.901L47.1549 91.1033ZM13.8881 58.6139C10.6513 52.6928 8.65116 45.9857 8.65116 38.102H0C0 47.5512 2.42204 55.6767 6.29799 62.7676L13.8881 58.6139Z" fill="#A8362C"/>
                        </g>
                        <defs>
                            <clipPath id="clip0_34_2">
                                <rect width="124" height="108" fill="white"/>
                            </clipPath>
                        </defs>
                    </svg>
                </router-link>
            </div>
            <router-link v-if="isAuth" to="/profile" class="size-15 rounded-full">
                <img class="size-15 rounded-full" src="../../img/default-profile.png" alt="default-avatar">
            </router-link>
            <router-link v-else to="/login" class="size-15  rounded-full">
                <img class="size-15 rounded-full" src="../../img/default-profile.png" alt="default-avatar">
            </router-link>
        </nav>
    </header>
</template>

<script setup>
import {onBeforeUnmount, onMounted, ref} from "vue";
import {useRoute} from "vue-router";

const route = useRoute();

const isAuth = ref(!!localStorage.getItem('access_token'));
onMounted( async () => {
    window.updateAuthStatus = (status) => {
        isAuth.value = status;
    }
});


</script>
