import axios from 'axios';
import {createApp} from "vue";
import App from "./App.vue";
import router from './router';
window.axios = axios;

window.axios.defaults.headers.common['X-Requested-With'] = 'XMLHttpRequest';

const app = createApp(App);

const components = import.meta.glob("./components/**/*.vue", {eager: true});
for (const path in components) {
    const component = components[path].default;
    app.component(component.name, component);
}

const widgets = import.meta.glob("./widgets/**/*.vue", {eager: true});
for (const path in widgets) {
    const widget = widgets[path].default;
    app.component(widget.name, widget);
}
app.use(router).mount('#app');
