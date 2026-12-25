<!-- //// Neoffice — added file (no upstream equivalent). The window model of Neoffice (design system §6.18) in the helpdesk: an
     //// eyebrow above a Forum title, 32 px of air, one ink action named by its verb with its key; « side » is the creation
     //// drawer, docked at the right, with the card that says what will be created. Leaving after typing asks first. -->
<template>
  <DialogRoot :open="true" @update:open="(open) => !open && leave()">
    <DialogPortal>
      <DialogOverlay class="nww-veil" />
      <DialogContent
        ref="box"
        class="nww"
        :class="side ? 'nww--side' : 'nww--centre'"
        :aria-describedby="undefined"
        @open-auto-focus="focusFirst"
        @keydown.enter="onEnter"
        @focusin="(e: FocusEvent) => (inText = isText(e.target))"
      >
        <div class="nww-form">
          <header class="nww-head">
            <p class="nww-eyebrow">{{ eyebrow }}</p>
            <DialogTitle class="nww-title">{{ title }}</DialogTitle>
          </header>
          <div class="nww-body"><slot /></div>
        </div>
        <button
          type="button"
          class="nww-close"
          :title="__('Close (Esc)')"
          :aria-label="__('Close (Esc)')"
          @click="leave"
        >
          <LucideX class="size-4" />
        </button>
        <component :is="side ? 'aside' : 'div'" class="nww-rail">
          <div v-if="side" class="nww-card">
            <p class="nww-eyebrow">{{ cardTitle }}</p>
            <slot name="card" />
          </div>
          <footer class="nww-foot">
            <template v-if="leaving">
              <p class="nww-said">{{ __("What was typed is not kept.") }}</p>
              <Button
                size="lg"
                variant="outline"
                :label="__('Leave anyway')"
                @click="$emit('close')"
              />
              <Button
                size="lg"
                variant="solid"
                :label="__('Stay')"
                @click="leaving = false"
              />
            </template>
            <template v-else>
              <p v-if="said" class="nww-said">{{ said }}</p>
              <slot name="links" />
              <Button
                size="lg"
                variant="outline"
                :label="secondary || __('Cancel')"
                :disabled="busy"
                @click="secondary ? $emit('secondary') : leave()"
              />
              <Button
                size="lg"
                variant="solid"
                class="nww-primary"
                :label="primary"
                :loading="busy"
                :disabled="disabled"
                @click="$emit('primary')"
              >
                <template #suffix
                  ><span class="nww-key">{{ key }}</span></template
                >
              </Button>
            </template>
          </footer>
        </component>
      </DialogContent>
    </DialogPortal>
  </DialogRoot>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { Button } from "frappe-ui";
import {
  DialogContent,
  DialogOverlay,
  DialogPortal,
  DialogRoot,
  DialogTitle,
} from "reka-ui";
import { computed, ref } from "vue";
import LucideX from "~icons/lucide/x";

const props = withDefaults(
  defineProps<{
    eyebrow: string;
    title: string;
    primary: string;
    // another answer than « Cancel », when the window asks a question
    secondary?: string;
    cardTitle?: string;
    side?: boolean;
    disabled?: boolean;
    busy?: boolean;
    // something was typed: leaving asks first
    dirty?: boolean;
    // what is missing, said beside the buttons
    said?: string;
  }>(),
  { side: false, disabled: false, busy: false, dirty: false }
);
const emit = defineEmits<{ close: []; primary: []; secondary: [] }>();

const leaving = ref(false);
// in a text of several lines ↵ goes to the next line: the button says the key that sends it from there
// read here: the helper that says it has another name and another place on each version
const isMac = /mac|iphone|ipad/i.test(navigator.platform);
const inText = ref(false);
const isText = (at: EventTarget | null) =>
  (at as HTMLElement | null)?.tagName === "TEXTAREA";
const key = computed(() => (!inText.value ? "↵" : isMac ? "⌘↵" : "Ctrl ↵"));
const box = ref<InstanceType<typeof DialogContent> | null>(null);

function leave() {
  if (props.busy) return;
  if (props.dirty && !leaving.value) {
    leaving.value = true;
    return;
  }
  emit("close");
}

// the first field to fill, or the ink button of a question; never the cross, which ↵ would press
function focusFirst(event: Event) {
  const root = box.value?.$el as HTMLElement | undefined;
  const at = (css: string) => root?.querySelector<HTMLElement>(css);
  const first =
    at("[data-first] input, input[data-first], textarea[data-first]") ||
    at(".nww-primary");
  if (!first) return;
  event.preventDefault();
  first.focus();
  (first as HTMLInputElement).select?.();
}

// ↵ is the key of the ink button; in a text of several lines and on another button it keeps its own meaning
function onEnter(event: KeyboardEvent) {
  const at = event.target as HTMLElement;
  const command = event.metaKey || event.ctrlKey;
  if (event.isComposing || event.defaultPrevented) return;
  if (!command && at.closest("textarea, button, a, [role=combobox]")) return;
  event.preventDefault();
  event.stopPropagation();
  if (!props.disabled && !props.busy && !leaving.value) emit("primary");
}
</script>

<style>
/* the title font: the side menu's sheet carries it on the desk, and not in this app */
@font-face {
  font-family: "Forum";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/assets/frappe/fonts/forum/Forum-Regular.woff2") format("woff2");
}
</style>

<style scoped>
/* dialog-check: ok hand-made-veil this page is a Vue app: the desk's own window does not exist here, and this file is the one copy of it */
.nww-veil {
  position: fixed;
  inset: 0;
  z-index: 40;
  background: rgb(20 20 20 / 0.32);
}
.nww {
  position: fixed;
  z-index: 41;
  display: flex;
  color: var(--ink-gray-9);
  background: var(--surface-base);
  border: 1px solid var(--outline-gray-2);
  outline: none;
}
.nww--centre {
  top: 50%;
  left: 50%;
  flex-direction: column;
  width: min(560px, calc(100vw - 32px));
  max-height: calc(100vh - 64px);
  transform: translate(-50%, -50%);
  border-radius: 20px;
}
.nww--side {
  inset-block: 0;
  inset-inline-end: 0;
  width: clamp(860px, 67vw, 960px);
  max-width: 100vw;
  border-width: 0 0 0 1px;
  border-start-start-radius: 20px;
  border-end-start-radius: 20px;
}
.nww-form {
  flex: 1 1 auto;
  min-width: 0;
  min-height: 0;
  overflow-y: auto;
  padding: 32px;
}
.nww--centre .nww-form {
  padding-bottom: 0;
}
.nww-head {
  padding-inline-end: 44px;
}
.nww-eyebrow {
  margin: 0 0 6px;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.4;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--ink-gray-6);
}
.nww-title {
  margin: 0;
  font-family: Forum, Georgia, serif;
  font-size: 26px;
  font-weight: 400;
  line-height: 1.15;
}
.nww-body {
  display: flex;
  flex-direction: column;
  gap: 18px;
  margin-top: 20px;
}
.nww-body :deep(textarea) {
  font-size: 15px;
  line-height: 1.5;
}
.nww-close {
  position: absolute;
  top: 24px;
  inset-inline-end: 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  color: var(--ink-gray-6);
}
.nww-close:hover,
.nww-close:focus-visible {
  color: var(--ink-gray-9);
  background: var(--surface-gray-2);
}
.nww-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}
.nww--centre .nww-rail {
  flex: 0 0 auto;
  padding: 24px 32px 32px;
}
.nww-said {
  flex: 1 1 auto;
  margin: 0;
  font-size: 13px;
  line-height: 1.4;
  color: var(--ink-gray-6);
}
.nww-key {
  font-size: 11px;
  opacity: 0.7;
}
.nww--side .nww-rail {
  display: flex;
  flex: 0 0 320px;
  flex-direction: column;
  gap: 14px;
  min-height: 0;
  margin: 12px 12px 12px 0;
  padding: 18px;
  background: var(--surface-gray-1);
  border: 1px solid var(--outline-gray-2);
  border-radius: 16px;
}
.nww--side .nww-close {
  top: 20px;
}
.nww-card {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
}
.nww--side .nww-foot {
  flex-direction: column-reverse;
  align-items: stretch;
}
.nww--side .nww-foot .nww-said {
  order: 1;
  text-align: center;
}
@media (max-width: 767.98px) {
  .nww--side {
    flex-direction: column;
    inset: 0;
    width: 100%;
    border: 0;
    border-radius: 0;
  }
  .nww-form {
    padding: 20px;
  }
  .nww--side .nww-rail {
    flex: 0 0 auto;
    margin: 0;
    border-width: 1px 0 0;
    border-radius: 0;
  }
  .nww-card {
    display: none;
  }
  .nww--centre .nww-rail {
    padding: 20px;
  }
}
@media (hover: none) {
  .nww-key {
    display: none;
  }
}
</style>
