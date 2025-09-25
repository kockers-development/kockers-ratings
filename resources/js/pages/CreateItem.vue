<template>
    <form @submit.prevent="createItem">
        <label>Object title:</label>
        <input type="text" v-model="item.title" placeholder="title" />
        <label>Object description:</label>
        <textarea
            v-model="item.description"
            placeholder="description"
        ></textarea>
        <label>Photo:</label>
        <input type="file" accept="image/*" @change="onFileChange" />

        <div v-if="preview">
            <p>Preview (client thumbnail):</p>
            <img :src="preview" alt="preview" class="max-w-[400px]" />
        </div>
        <button type="submit" class="cursor-pointer">Create</button>
    </form>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";

const item = ref({});
const file = ref(null);
const preview = ref(null);
const token = localStorage.getItem("access_token");
const route = useRoute();
const router = useRouter();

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

        await axios.post("/graphql", formData, {
            headers: {
                Authorization: `Bearer ${token}`,
                "Content-Type": "multipart/form-data",
            },
        });

        await router.push(`/categories/${category_id}/${subcategory_id}`);
    } catch (e) {
        console.error("Create Error: ", e.message);
    }
}
</script>
