import axios from "axios";
import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";

window.axios = axios;

const app = createApp(App);
app.use(router).mount("#app");
