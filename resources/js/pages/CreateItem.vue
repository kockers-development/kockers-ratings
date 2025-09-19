<template>
    <form @submit.prevent="createItem">
        <label>Object title:</label>
        <input type="text" v-model="item.title" placeholder="title">
        <label>Object description:</label>
        <textarea v-model="item.description" placeholder="description"></textarea>
        <label>Photo:</label>
        <input type="file" accept="image/*" @change="onFileChange">

        <div v-if="preview">
            <p>Preview (client thumbnail):</p>
            <img :src="preview" alt="preview" class="max-w-[400px]">
        </div>
        <button type="submit" class="cursor-pointer">Create</button>
    </form>
</template>

<script>
export default {
    name: 'CreateItem',
    data(){
        return {
            item: {},
            file: null,
            preview: null,
            token: localStorage.getItem('access_token'),
            category_id: this.$route.params.category_id,
            subcategory_id: this.$route.params.subcategory_id,
        }
    },
    methods: {
        onFileChange(e) {
          const f = e.target.files[0];
          if(!f) return;
          this.file = f;

          const reader = new FileReader();
          reader.onload = (event) => {
              const img = new Image();
              img.onload = () => {
                  const maxSize = 400;
                  let [w, h] = [img.width, img.height];
                  if (w > maxSize) w = maxSize;
                  if (h > maxSize) h = 700;
                  const canvas = document.createElement('canvas');
                  canvas.width = w;
                  canvas.height = h;
                  const ctx = canvas.getContext('2d');
                  ctx.drawImage(img, 0,0,w,h);
                  this.preview = canvas.toDataURL('image/jpeg', 0.8);
              };
              img.src = event.target.result;
          };
          reader.readAsDataURL(f);
        },
        async createItem () {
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
                formData.append("operations", JSON.stringify({
                    query,
                    variables: {
                        title: this.item.title,
                        description: this.item.description,
                        subcategory_id: this.subcategory_id,
                        photo: null
                    }
                }));
                formData.append("map", JSON.stringify({ "0": ["variables.photo"] }));
                formData.append("0", this.file);

                await axios.post('/graphql', formData, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`,
                        'Content-Type': 'multipart/form-data'
                    }
                });

                this.$router.push(`/categories/${this.category_id}/${this.subcategory_id}`);
            } catch (e) {
                console.error("Create Error: ", e.message)
            }
        }
    }
}
</script>
