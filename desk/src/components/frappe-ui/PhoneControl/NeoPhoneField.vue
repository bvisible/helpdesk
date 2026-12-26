<!--
  //// Neoffice — added file (no upstream equivalent). The phone field of Helpdesk's windows, in place of upstream's PhoneControl.vue.
  //// Upstream's draws a country selector of its own (a flag fetched from flagcdn.com, the world's countries in alphabetical order,
  //// India when the site names no country, no refusal of a bad number) and writes "+ISD-number". This one hands its input to the one
  //// phone field of the design system (readme §6.23: neoffice_theme phone_field.js, loaded on this page by phone_field_site.js, which
  //// the theme's home_screen_head.html includes): the flag that opens the list of countries, the site's country or Switzerland first,
  //// the number written as typed, a number that is not one refused in one line under the field, and what is stored never rewritten
  //// until the person edits it. The props and the v-model are upstream's PhoneControl, so the windows draw it as before; PhoneControl.vue
  //// itself is left as upstream has it (nothing imports it any more), so a merge of upstream never touches this field.
  //// The input carries data-neo-phone-skip: the theme's site script, which turns every other <input type="tel"> of the page into this
  //// field by itself, must not take this one twice. Without the theme the input stays a plain phone input that gives the text as typed.
-->
<template>
  <div :class="['space-y-1.5', $attrs.class as string]">
    <!-- The label and the sizes are those of frappe-ui's own fields (InputLabeling/FormLabel.vue, TextInput.vue), beside which it stands. -->
    <label
      v-if="label"
      :for="id"
      class="block w-fit text-sm leading-tighter text-ink-gray-6"
    >
      {{ label }}
      <span v-if="required" class="text-ink-red-6">*</span>
    </label>
    <div class="flex items-center gap-2">
      <!-- The library moves the input into a box of its own: this wrapper is what the template keeps hold of. -->
      <div ref="host" class="min-w-0 flex-1">
        <input
          :id="id"
          ref="input"
          type="tel"
          data-neo-phone-skip
          autocomplete="tel"
          :placeholder="placeholder"
          :required="required"
          :disabled="disabled"
          :readonly="!settled"
          @input="onPlainInput"
          @blur="onBlur"
        />
      </div>
      <slot name="suffix" />
    </div>
    <p
      v-if="refusal && revealed"
      role="alert"
      class="text-p-xs text-ink-red-6"
      data-test="phone-refusal"
    >
      {{ refusal }}
    </p>
    <p v-else-if="description" :class="descriptionClasses">
      {{ description }}
    </p>
  </div>
</template>

<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  shallowRef,
  useId,
  watch,
} from "vue";
import countries from "./countries.json";
import { registerPhoneField } from "./phoneGuard";

const props = withDefaults(
  defineProps<{
    label?: string;
    placeholder?: string;
    description?: string;
    disabled?: boolean;
    required?: boolean;
    autofocus?: boolean;
    // The name of the country the field starts in ("Switzerland"), as the site's default_country gives it.
    defaultCountry?: string;
    size?: "sm" | "md" | "lg";
    variant?: "subtle" | "outline";
  }>(),
  {
    placeholder: "",
    disabled: false,
    required: false,
    autofocus: false,
    size: "sm",
    variant: "subtle",
  }
);

defineOptions({ inheritAttrs: false });

// The number as the window holds it: "" for none, the field's own form ("+41 79 123 45 67") once the person has edited it, else
// whatever was stored (any form: "079 123 45 67", "+41-791234567").
const model = defineModel<string>({ default: "" });

const id = useId();
const host = ref<HTMLElement | null>(null);
const input = ref<HTMLInputElement | null>(null);
// The handle of the theme's field (attach() answers it); null until the field has taken the input over, or for good without the theme.
const handle = shallowRef<any>(null);
// The input is read-only until the theme's field has taken it over (or it is known it will not): a digit typed into the plain input
// while the library loads would be read by the library as what the page had stored.
const settled = ref(false);
const refusal = ref("");
const revealed = ref(false);

// What this component last gave to or took from its window: a value that comes back unchanged is not news.
let known = model.value ?? "";
let gone = false;
let unregister: (() => void) | null = null;

const codes: Record<string, { code: string; isd: string }> = countries;

// The ISO 2 code of the country the field starts in, from the name the window or the site gives; "" lets the theme choose.
function startCountry(): string {
  const name = props.defaultCountry || (window as any).default_country;
  return typeof name === "string" ? codes[name]?.code ?? "" : "";
}

const inputClass = computed(() => {
  const size = {
    sm: "h-7 rounded-4 text-base pe-2.5",
    md: "h-8 rounded-4 text-base pe-2.5",
    lg: "h-10 rounded-5 text-lg pe-3",
  }[props.size];
  const look = props.disabled
    ? props.variant === "outline"
      ? "border-outline-gray-2 bg-surface-gray-1 text-ink-gray-5"
      : "border-transparent bg-surface-gray-1 text-ink-gray-5"
    : {
        subtle:
          "border-[--surface-gray-2] bg-surface-gray-2 text-ink-gray-8 hover:border-outline-elevation-2 hover:bg-surface-gray-3 focus:border-outline-gray-4 focus:bg-surface-base focus:shadow-sm",
        outline:
          "border-outline-gray-2 bg-surface-base text-ink-gray-8 hover:border-outline-gray-3 hover:shadow-sm focus:border-outline-gray-4 focus:shadow-sm",
      }[props.variant];
  return [
    "w-full border transition-colors placeholder:text-ink-gray-4 focus:outline-none focus-visible:ring-2 focus-visible:ring-outline-gray-3",
    size,
    look,
  ].join(" ");
});

const descriptionClasses = computed(() => [
  props.size === "sm" ? "text-p-xs" : "text-p-base",
  "text-ink-gray-5",
]);

// A window (Dialog) clips what is drawn inside it: its panel hides or scrolls its overflow. The list of countries stays inside the
// panel (drawn outside it, a click on a country is an outside click and closes the whole window), so every ancestor that clips, up to
// the fixed layer that holds the window, lets it overflow for as long as the list is open and takes its own overflow back when the
// list closes. A field that is in no window (no fixed layer above it) is left alone.
let released: [HTMLElement, string][] = [];
function onListOpen() {
  onListClose();
  const clipping: HTMLElement[] = [];
  let layer: HTMLElement | null = null;
  for (
    let node = input.value?.parentElement ?? null;
    node && node !== document.body;
    node = node.parentElement
  ) {
    const style = getComputedStyle(node);
    if (style.position === "fixed") {
      layer = node;
      break;
    }
    if (
      [style.overflow, style.overflowX, style.overflowY].some(
        (value) => value && value !== "visible"
      )
    )
      clipping.push(node);
  }
  if (!layer) return;
  for (const node of clipping) {
    released.push([node, node.style.overflow]);
    node.style.overflow = "visible";
  }
}
function onListClose() {
  for (const [node, overflow] of released) node.style.overflow = overflow;
  released = [];
}

function judge(show: boolean) {
  const field = handle.value;
  // A number nobody touched is the stored one, never refused; an unanswered check (null: the validation data is not there yet) neither.
  refusal.value = field?.edited && field.valid() === false ? field.error() : "";
  const shown = Boolean(refusal.value) && show;
  revealed.value = shown;
  input.value?.classList.toggle("!border-outline-red-4", shown);
  input.value?.setAttribute("aria-invalid", shown ? "true" : "false");
}

function onEdit(field: any) {
  known = field.get();
  model.value = known;
  judge(false);
}

function onPlainInput() {
  if (handle.value || !input.value) return;
  known = input.value.value;
  model.value = known;
}

function onBlur() {
  if (!handle.value) return;
  handle.value.tidy();
  judge(true);
}

onMounted(async () => {
  const element = input.value;
  if (!element) return;
  element.className = inputClass.value;
  element.value = known;
  unregister = registerPhoneField({ check, focus });
  const site = (window as any).neoffice_phone_site;
  if (!site || typeof site.ready !== "function") {
    settled.value = true;
    return;
  }
  try {
    await site.ready();
    if (gone) return;
    // A window makes everything outside its panel inert: on a narrow screen the library draws its full-screen list on <body>, out of
    // reach of a click. Handed the panel, it draws that list inside it.
    const options: Record<string, unknown> = {};
    const country = startCountry();
    if (country) options.country = country;
    const panel = element.closest('[role="dialog"]');
    if (panel) options.fullscreen_parent = panel;
    // The library moves the input into a box of its own, and a node that moves loses the focus: a row that its window focused as it
    // was added (ContactInputRow) must keep it.
    const hadFocus = document.activeElement === element;
    const phone = (window as any).neoffice?.phone_field?.attach(
      element,
      options
    );
    if (!phone) {
      settled.value = true;
      return;
    }
    if (hadFocus) element.focus();
    handle.value = phone;
    phone.on(onEdit);
    element.addEventListener("open:countryselector", onListOpen);
    element.addEventListener("close:countryselector", onListClose);
    // The validation data comes after the field: a number written before it came is judged when it has.
    phone.ready?.then(() => !gone && judge(false));
  } catch (error) {
    console.error(
      "The phone field of the theme did not load, the input stays a plain one",
      error
    );
  }
  settled.value = true;
  if (props.autofocus) nextTick(() => focus());
});

onBeforeUnmount(() => {
  gone = true;
  unregister?.();
  onListClose();
  handle.value?.destroy();
  handle.value = null;
});

watch(
  () => model.value,
  (value) => {
    const next = value ?? "";
    if (next === known) return;
    known = next;
    if (handle.value) {
      // What a window shows is not the person's edit: the field shows it in its own form and keeps it as it was stored.
      handle.value.set(next);
      judge(false);
    } else if (input.value) {
      input.value.value = next;
    }
  }
);

// For a window that saves (phoneGuard.ts): true when the number may be saved. A number the person typed and the field refuses is said
// under the field.
function check(): boolean {
  if (props.disabled) return true;
  judge(true);
  return !refusal.value;
}

function focus() {
  input.value?.focus();
}

defineExpose({ check, focus });
</script>
