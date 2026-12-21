// TODO: drop after #3846/#3847 merge; import from shared directly.
//// Neoffice — upstream's translation.ts is a re-export of the shared catalogue; the two signals below sit on it.
import { ref, watch } from "vue";
import { __, translations } from "@helpdesk/shared/translation";

export { __, translationPlugin } from "@helpdesk/shared/translation";

//// Neoffice — bumped every time the catalogue lands. Upstream's `translations` is a ref now, so a
//// label computed with __() re-runs by itself; this signal stays for NeoCockpitHDSidebar.vue (its
//// menu was computed before the catalogue arrived and stayed in English on a French site).
export const translationsVersion = ref(0);

//// Neoffice — resolves once the catalogue is in, or after TRANSLATIONS_GRACE_MS (a slow or broken
//// catalogue must never keep the app from starting). main.js mounts the app after it, so a fresh
//// browser no longer paints its first screen in English before the catalogue (4.3 MB) lands.
const TRANSLATIONS_GRACE_MS = 3000;
export const translationsReady: Promise<void> = new Promise((resolve) => {
  setTimeout(resolve, TRANSLATIONS_GRACE_MS);
  //// Neoffice — the shared catalogue was assigned: it is in.
  watch(
    translations,
    () => {
      //// Neoffice — bump the signal, let the app mount.
      translationsVersion.value++;
      resolve();
    },
    //// Neoffice — sync: the signal is bumped before anything else reads it.
    { flush: "sync" }
  );
});

// `translationPlugin` puts `__` on every component instance; type it for templates.
declare module "@vue/runtime-core" {
  interface ComponentCustomProperties {
    __: typeof __;
  }
}
