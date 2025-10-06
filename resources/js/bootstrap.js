import axios from "axios";
import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";

window.axios = axios;

// Глобальные заголовки для GraphQL
axios.defaults.headers.common["Accept"] = "application/json";
axios.defaults.headers.post["Content-Type"] = "application/json";

axios.interceptors.request.use((config) => {
    try {
        const url = typeof config.url === "string" ? config.url : "";
        if (url === "/graphql") {
            config.url = "/api/graphql";
        }
    } catch (_) {}
    return config;
});

const app = createApp(App);
app.use(router).mount("#app");
