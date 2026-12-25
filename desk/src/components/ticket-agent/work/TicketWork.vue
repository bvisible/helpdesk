<!-- //// Neoffice — added file (no upstream equivalent): the block « Activity » of a ticket, under its deadlines. Nothing is drawn
     //// where the activities are not installed. -->
<template>
  <section v-if="work" class="ntw" :aria-label="__('Activity')">
    <h3 class="text-base font-medium text-ink-gray-8">{{ __("Activity") }}</h3>
    <template v-if="current">
      <div class="ntw-head">
        <span class="ntw-title">{{
          current.title || __("An activity of another team")
        }}</span>
        <span class="ntw-pill" :data-tone="tone">{{
          current.status_label
        }}</span>
      </div>
      <p v-if="current.other_customer" class="ntw-line ntw-warn">
        {{ __("Activity of another customer: {0}", current.other_customer) }}
      </p>
      <p v-if="whereWhen" class="ntw-line">{{ whereWhen }}</p>
      <p v-if="hours" class="ntw-line">{{ hours }}</p>
      <p v-if="current.left_open" class="ntw-line ntw-warn">
        {{ __("Ticket closed, activity still open") }}
      </p>
    </template>
    <p v-else class="ntw-line">{{ __("No activity for this ticket.") }}</p>

    <div class="ntw-acts">
      <Button
        v-if="current && isOver(current)"
        variant="solid"
        :label="__('Tell the customer')"
        :loading="telling"
        @click="tell"
      />
      <Button
        v-else-if="!current"
        variant="outline"
        :label="__('New activity')"
        :disabled="!work.may_create"
        :tooltip="work.why_not || undefined"
        @click="openWindow('activity')"
      />
      <Button
        variant="outline"
        :label="__('Note time')"
        :disabled="
          !work.may_log || (work.asks_for_activity && !work.may_create)
        "
        :tooltip="
          work.why_not_log ||
          (work.asks_for_activity && work.why_not) ||
          undefined
        "
        @click="
          work.asks_for_activity
            ? openWindow('activity', 'time')
            : openWindow('time')
        "
      />
      <Button
        v-if="current && !isOver(current)"
        variant="outline"
        :label="__('Write to the team')"
        @click="openWindow('team')"
      />
    </div>
    <div class="ntw-links">
      <a v-if="current?.url" :href="current.url">{{
        __("Open the activity")
      }}</a>
      <button
        v-if="current && work.may_create"
        type="button"
        @click="openWindow('activity')"
      >
        {{ __("New activity") }}
      </button>
      <button
        v-if="!current && work.customer"
        type="button"
        @click="openWindow('link')"
      >
        {{ __("Link to an open activity") }}
      </button>
    </div>

    <ul v-if="others.length" class="ntw-others">
      <li v-for="row in others" :key="row.name">
        <component :is="row.url ? 'a' : 'span'" :href="row.url || undefined">{{
          row.title || __("An activity of another team")
        }}</component>
        <small>{{
          [row.status_label, row.hours ? hoursText(row.hours) : ""]
            .filter(Boolean)
            .join(" · ")
        }}</small>
      </li>
    </ul>
  </section>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { TicketSymbol } from "@/types";
import { Button } from "frappe-ui";
import { computed, inject, ref } from "vue";
import {
  currentOf,
  dayText,
  hoursText,
  isOver,
  openWindow,
  tellTheCustomer,
  workOf,
} from "./ticketWork";

const ticket = inject(TicketSymbol)!;
const work = computed(() => workOf(String(ticket.value?.doc?.name ?? "")));
const current = computed(() => currentOf(work.value));
const others = computed(
  () => work.value?.activities.filter((a) => a !== current.value) || []
);
const tone = computed(
  () =>
    ({
      "In Progress": "amber",
      Completed: "green",
      Invoiced: "green",
    }[current.value?.status as string] || "gray")
);

const whereWhen = computed(() => {
  const at = current.value;
  if (!at) return "";
  const when =
    at.ended && isOver(at)
      ? __("finished {0}", dayText(at.ended, at.ended.slice(11, 16)))
      : at.start
      ? dayText(at.date, at.start)
      : "";
  return [at.place_label, when, at.people.join(", ")]
    .filter(Boolean)
    .join(" · ");
});
const hours = computed(() => {
  const at = current.value;
  if (!at) return "";
  const pack = work.value?.pack;
  return [
    at.hours ? __("{0} noted", hoursText(at.hours)) : __("no time noted"),
    pack &&
      (pack.paid_by === "Pack"
        ? __("hour pack, {0} left", hoursText(pack.left))
        : __("to invoice")),
  ]
    .filter(Boolean)
    .join(" · ");
});

const telling = ref(false);
async function tell() {
  if (!work.value || !current.value) return;
  telling.value = true;
  await tellTheCustomer(work.value.ticket, current.value.name);
  telling.value = false;
}
</script>

<style scoped>
.ntw {
  padding: 14px 16px 16px;
}
.ntw-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  margin-top: 10px;
}
.ntw-title {
  min-width: 0;
  font-size: 14px;
  font-weight: 500;
  line-height: 1.4;
  color: var(--ink-gray-9);
  overflow-wrap: anywhere;
}
.ntw-pill {
  flex: none;
  padding: 2px 8px;
  font-size: 12px;
  font-weight: 500;
  border-radius: 999px;
  color: var(--ink-gray-7);
  background: var(--surface-gray-2);
}
.ntw-pill[data-tone="amber"] {
  color: var(--ink-amber-7);
  background: var(--surface-amber-2);
}
.ntw-pill[data-tone="green"] {
  color: var(--ink-green-7);
  background: var(--surface-green-2);
}
.ntw-line {
  margin: 4px 0 0;
  font-size: 13px;
  line-height: 1.4;
  color: var(--ink-gray-6);
}
.ntw-warn {
  color: var(--ink-amber-7);
}
.ntw-acts {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin-top: 10px;
}
.ntw-links {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 16px;
  margin-top: 10px;
}
.ntw-links:empty {
  display: none;
}
.ntw-links > * {
  font-size: 13px;
  font-weight: 500;
  color: var(--ink-blue-6);
}
.ntw-links > *:hover {
  text-decoration: underline;
}
.ntw-others {
  margin: 12px 0 0;
  padding: 0;
  list-style: none;
}
.ntw-others li {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 6px 0;
  font-size: 13px;
  border-top: 1px solid var(--outline-gray-1);
}
.ntw-others li > :first-child {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--ink-gray-8);
}
.ntw-others a:hover {
  text-decoration: underline;
}
.ntw-others small {
  flex: none;
  font-size: 13px;
  color: var(--ink-gray-6);
}
</style>
