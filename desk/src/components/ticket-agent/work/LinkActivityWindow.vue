<!-- //// Neoffice — added file (no upstream equivalent): the ticket joins an activity that was already open at the customer's. -->
<template>
  <WorkWindow
    :eyebrow="__('Ticket #{0}', work.ticket)"
    :title="__('Link to an open activity')"
    :primary="__('Link the activity')"
    :disabled="!chosen"
    :busy="busy"
    @close="closeWindow"
    @primary="join"
  >
    <FormControl
      v-model="query"
      data-first
      type="text"
      size="lg"
      variant="outline"
      autocomplete="off"
      :label="work.customer_name || __('Customer')"
      :placeholder="__('Search in the open activities')"
    />
    <p v-if="rows && !rows.length" class="law-muted">
      {{ __("No open activity for this customer.") }}
    </p>
    <RadioGroupRoot
      v-else-if="rows"
      :model-value="chosen ?? undefined"
      class="law-list"
      :aria-label="__('The open activities of this customer')"
      @update:model-value="(v) => (chosen = String(v))"
    >
      <RadioGroupItem
        v-for="row in rows"
        :key="row.name"
        :value="row.name"
        class="law-row"
      >
        <span class="law-words">
          <b>{{ row.title }}</b>
          <small>{{ row.project_title }}</small>
        </span>
        <small>{{ dayText(row.date, row.start) || row.status_label }}</small>
      </RadioGroupItem>
    </RadioGroupRoot>
  </WorkWindow>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { watchDebounced } from "@vueuse/core";
import { FormControl, toast } from "frappe-ui";
import { RadioGroupItem, RadioGroupRoot } from "reka-ui";
import { ref } from "vue";
import WorkWindow from "./WorkWindow.vue";
import {
  ask,
  closeWindow,
  dayText,
  keepWork,
  openWindow,
  workWindow,
  type WorkState,
} from "./ticketWork";

interface Row {
  name: string;
  title: string;
  status_label: string;
  date: string | null;
  start: string | null;
  project_title: string;
}

const props = defineProps<{ work: WorkState }>();
const query = ref("");
const rows = ref<Row[] | null>(null);
const chosen = ref<string | null>(null);
const busy = ref(false);

watchDebounced(
  query,
  async (words) => {
    const found = await ask<Row[]>("open_activities", {
      ticket: props.work.ticket,
      query: words.trim() || null,
    });
    // an answer that comes late never replaces the one of what is typed now
    if (words !== query.value) return;
    rows.value = found || [];
    if (!rows.value.some((row) => row.name === chosen.value)) {
      chosen.value = null;
    }
  },
  { debounce: 200, immediate: true }
);

async function join() {
  if (busy.value || !chosen.value) return;
  busy.value = true;
  const state = await ask<WorkState>("link", {
    ticket: props.work.ticket,
    activity: chosen.value,
  });
  busy.value = false;
  if (!state) return;
  keepWork(state);
  toast.success(__("The ticket is linked to the activity."));
  if (workWindow.then) return openWindow(workWindow.then);
  closeWindow();
}
</script>

<style scoped>
.law-muted {
  margin: 0;
  font-size: 14px;
  color: var(--ink-gray-6);
}
.law-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 320px;
  overflow-y: auto;
}
.law-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 12px;
  text-align: start;
  background: var(--surface-base);
  border: 1px solid var(--outline-gray-2);
  border-radius: 10px;
}
.law-row:hover {
  background: var(--surface-gray-1);
}
.law-row[data-state="checked"] {
  border-color: var(--ink-gray-9);
  box-shadow: inset 0 0 0 1px var(--ink-gray-9);
}
.law-row:focus-visible {
  outline: 2px solid var(--outline-blue-5);
  outline-offset: -2px;
}
.law-words {
  min-width: 0;
}
.law-words b {
  display: block;
  overflow: hidden;
  font-size: 14px;
  font-weight: 500;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--ink-gray-9);
}
.law-row small {
  flex: none;
  font-size: 13px;
  color: var(--ink-gray-6);
}
</style>
