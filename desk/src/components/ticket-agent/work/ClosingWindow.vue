<!-- //// Neoffice — added file (no upstream equivalent): the one question asked when a ticket is closed while its activity still
     //// has a clock running, an appointment to come or a task open. Nothing of the kind: the ticket closes without a word. -->
<template>
  <WorkWindow
    :eyebrow="__('Ticket #{0}', work.ticket)"
    :title="__('End the activity too?')"
    :primary="__('End everything')"
    :secondary="__('Keep the activity open')"
    :busy="busy"
    @close="closeWindow"
    @primary="answer(1)"
    @secondary="answer(0)"
  >
    <ul class="ncl-list">
      <li v-for="(row, at) in ask" :key="at">
        <b>{{ row.title }}</b>
        <span>{{ words(row) }}</span>
      </li>
    </ul>
  </WorkWindow>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { toast } from "frappe-ui";
import { ref } from "vue";
import WorkWindow from "./WorkWindow.vue";
import {
  ask as call,
  closeWindow,
  dayText,
  keepWork,
  type Question,
  type WorkState,
} from "./ticketWork";

const props = defineProps<{
  work: WorkState;
  status: string;
  ask: Question[];
}>();
const busy = ref(false);

function words(row: Question): string {
  if (row.what === "clock") {
    return __(
      "{0} is still counting time: the clock stops.",
      row.who?.join(", ")
    );
  }
  if (row.what === "appointment") {
    return __(
      "Its appointment, {0}, is given up.",
      dayText(row.when || null, row.when?.slice(11, 16))
    );
  }
  return row.count === 1
    ? __("One task is still open: it is cancelled.")
    : __("{0} tasks are still open: they are cancelled.", row.count);
}

async function answer(finish: 0 | 1) {
  if (busy.value) return;
  busy.value = true;
  const state = await call<WorkState>("close", {
    ticket: props.work.ticket,
    status: props.status,
    finish,
  });
  busy.value = false;
  if (!state) return;
  keepWork(state);
  toast.success(
    finish
      ? __("The ticket and its activity are closed.")
      : __("The ticket is closed, its activity stays open.")
  );
  closeWindow();
}
</script>

<style scoped>
.ncl-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.ncl-list li {
  font-size: 14px;
  line-height: 1.45;
  color: var(--ink-gray-7);
}
.ncl-list b {
  display: block;
  font-weight: 600;
  color: var(--ink-gray-9);
}
</style>
