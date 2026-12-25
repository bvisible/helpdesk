import { createApp, h } from "vue";
import {
  Badge,
  Button,
  Dialog,
  ErrorMessage,
  FormControl,
  frappeRequest,
  FrappeUI,
  setConfig,
  TextInput,
  toast,
  Tooltip,
} from "frappe-ui";
import { createPinia } from "pinia";
import App from "./App.vue";
import { spritePlugin } from "frappe-ui/experimental";
import { createDialog } from "./components/dialogs";
import "./index.css";
import { router } from "./router";
import { telemetryPlugin } from "@framework/ui";
//// Neoffice — translationsReady added: the app mounts once the catalogue is there (see below).
import { translationPlugin, translationsReady } from "./translation";
//// Neoffice — the dates of the app in the reader's language (see dateLocale.ts).
import { setDateLocale } from "./dateLocale";
import CircleAlert from "~icons/lucide/circle-alert";
import { initSocket } from "./socket";

const globalComponents = {
  Badge,
  Button,
  Dialog,
  ErrorMessage,
  FormControl,
  Tooltip,
  TextInput,
};

// Attached to the fetcher, not set as the global `serverMessagesHandler`: the
// global one also governs `call()`, which beta.63 started routing a response's
// `_server_messages` through. Resources keep toasting, `call()` stays silent.
setConfig("resourceFetcher", (options) =>
  frappeRequest({ ...options, onServerMessages: showServerMessages })
);

function showServerMessages(msgs) {
  msgs.forEach((msg) => {
    msg = JSON.parse(msg);
    // `alert` is frappe's own flag for throwaway desk chatter ("Document
    // renamed from X to Y"), which our own toasts already cover. No helpdesk
    // msgprint sets it.
    if (!msg || msg.alert) return;
    if (msg.message == "Feedback email has been sent to the customer.") {
      toast.success(msg.message);
      return;
    }
    toast(msg.message, {
      icon: () => h(CircleAlert, { class: "text-ink-blue-5" }),
    });
  });
}
setConfig("fallbackErrorHandler", (error) => {
  const msg = error.exc_type
    ? (error.messages || error.message || []).join(", ")
    : error.message;
  toast.error(msg);
});

//// Neoffice — the served index.html hardcodes `<html lang="en">` (it is a build
//// artefact, so it cannot carry the reader's language), which leaves a French desk
//// announcing itself as English to screen readers, to the browser's translate
//// prompt and to anything reading the document language. Corrected here, as early
//// as the app can run.
const bootLang = window.lang || window.frappe?.boot?.lang;
if (bootLang) {
  document.documentElement.lang = bootLang;
}
//// Neoffice — before anything renders a date.
setDateLocale(bootLang);

const pinia = createPinia();
const app = createApp(App);

app.use(FrappeUI);
app.use(spritePlugin);
app.use(pinia);
app.use(translationPlugin);
app.use(telemetryPlugin, { app_name: "helpdesk" });

for (const c in globalComponents) {
  app.component(c, globalComponents[c]);
}

app.config.globalProperties.$dialog = createDialog;

let socket;
if (import.meta.env.DEV) {
  frappeRequest({
    url: "/api/method/helpdesk.www.helpdesk.index.get_context_for_dev",
  }).then((values) => {
    for (let key in values) {
      window[key] = values[key];
    }
    if (window.dir) document.documentElement.dir = window.dir;
    if (window.lang) document.documentElement.lang = window.lang;
    //// Neoffice — on a dev server the language only comes with this answer.
    setDateLocale(window.lang);
    socket = initSocket();
    app.config.globalProperties.$socket = socket;
    // The router decides the first page as it is installed, so it waits for the boot values.
    app.use(router);
    //// Neoffice — mounted once the catalogue is there (bounded wait, translation.ts):
    //// the first screen used to render before it and keep its English.
    translationsReady.then(() => app.mount("#app"));
  });
} else {
  app.use(router);
  socket = initSocket();
  app.config.globalProperties.$socket = socket;
  //// Neoffice — mounted once the catalogue is there (bounded wait, translation.ts):
  //// the first screen used to render before it and keep its English.
  translationsReady.then(() => app.mount("#app"));
}
