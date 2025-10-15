<template>
    <div class="container pt-2">
        <router-link
            :to="`/categories/${route.params.category_id}/${route.params.subcategory_id}`"
            class="text-[#4E140E]">
            ← Back
        </router-link>
    </div>
    <h1 class="container text-3xl pb-6 pt-2 text-[#4E140E] max-sm:text-2xl">Create object</h1>
    <form autocomplete="on" class="container flex flex-col w-60 pt-10" @submit.prevent="createItem">
        <div class="flex gap-20 max-sm:flex-col max-sm:gap-4">
            <div class="w-60 flex flex-col justify-center gap-5">
                <div class="flex flex-col gap-2">
                    <label class="text-[#4E140E] ml-4">Object title:</label>
                    <input required class="border-1 border-[#4E140E] rounded-full w-full h-10 pl-4" type="text" v-model="item.title" placeholder="title" />
                </div>
                <div class="flex flex-col gap-2">
                    <label class="text-[#4E140E] ml-4">Object description:</label>
                    <textarea required class="border-1 pt-2 border-[#4E140E] rounded-full w-full h-10 pl-4 resize-none"
                              v-model="item.description"
                              placeholder="description"
                    ></textarea>
                </div>
                <div class="flex flex-col gap-2">
                    <label class="text-[#4E140E] ml-4">Photo:</label>
                    <input required type="file" accept="image/*" @change="onFileChange" />
                </div>
            </div>
            <div class="w-60 h-70 max-sm:flex max-sm:flex-col max-sm:gap-2 max-sm:items-center max-sm:mb-10" v-if="preview">
                <p class="text-[#4E140E] ml-4">Preview:</p>
                <img :src="preview" alt="preview" class="max-w-40 h-70 rounded-full max-sm:w-60" />
            </div>
        </div>
        <button type="submit" class="cursor-pointer bg-[#A3D842] px-4 py-2 text-[#A8362C] font-medium rounded-full nav-animation mt-5">Create</button>
        <div v-if="error" class="bg-[#D84C42] border-2 border-[#A8362C] text-[#A8362C] font-bold text-xs px-6 text-center rounded-full py-3">{{error}}</div>
    </form>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";

const item = ref({});
const file = ref(null);
const preview = ref(null);
const route = useRoute();
const router = useRouter();
const error = ref("");

const category_id = route.params.category_id;
const subcategory_id = route.params.subcategory_id;

function onFileChange(e) {
    const f = e.target.files[0];
    if (!f) return;
    file.value = f;

    const reader = new FileReader();
    reader.onload = (event) => {
        const img = new Image();
        img.onload = () => {
            const maxSize = 400;
            let w = img.width;
            let h = img.height;
            if (w > maxSize) w = maxSize;
            if (h > maxSize) h = 700;
            const canvas = document.createElement("canvas");
            canvas.width = w;
            canvas.height = h;
            const ctx = canvas.getContext("2d");
            ctx.drawImage(img, 0, 0, w, h);
            preview.value = canvas.toDataURL("image/jpeg", 0.8);
        };
        img.src = event.target.result;
    };
    reader.readAsDataURL(f);
}

async function createItem() {
    try {
        const token = localStorage.getItem("access_token");
        const query = `
            mutation($title: String!, $description: String!, $subcategory_id: ID!, $photo: Upload) {
                addItems(
                    title: $title,
                    description: $description,
                    subcategory_id: $subcategory_id,
                    photo: $photo
                ) {
                    id
                    title
                    photo {
                        url
                        thumbnail_url
                    }
                }
            }
        `;

        const formData = new FormData();
        formData.append(
            "operations",
            JSON.stringify({
                query,
                variables: {
                    title: item.value.title,
                    description: item.value.description,
                    subcategory_id: subcategory_id,
                    photo: null,
                },
            })
        );
        formData.append("map", JSON.stringify({ 0: ["variables.photo"] }));
        formData.append("0", file.value);

        const response = await axios.post("/graphql", formData, {
            headers: {
                Authorization: `Bearer ${token}`,
                "Content-Type": "multipart/form-data",
            },
        });

        if (response.data.errors && response.data.errors.length > 0) {
            error.value = response.data.errors
                .map(err => err?.extensions?.debugMessage || err.message)
                .join(', ');
        } else {
            await router.push(`/categories/${category_id}/${subcategory_id}`);
        }
    } catch (e) {
        console.error("Create Error: ", e.message);
    }
}
</script>
