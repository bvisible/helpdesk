<!-- //// Neoffice — added file (no upstream equivalent): the windows of the ticket's work, once per ticket page, so that a status
     //// changed from the command palette or from another tab of the phone finds its question too. -->
<template>
  <template v-if="work">
    <NewActivityWindow v-if="workWindow.name === 'activity'" :work="work" />
    <LogTimeWindow v-else-if="workWindow.name === 'time'" :work="work" />
    <LinkActivityWindow v-else-if="workWindow.name === 'link'" :work="work" />
    <TeamWindow v-else-if="workWindow.name === 'team'" :work="work" />
    <ClosingWindow
      v-else-if="workWindow.name === 'closing' && workWindow.closing"
      :work="work"
      :status="workWindow.closing.status"
      :ask="workWindow.closing.ask"
    />
  </template>
</template>

<script setup lang="ts">
import { TicketSymbol } from "@/types";
import { computed, inject, onBeforeUnmount, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import ClosingWindow from "./ClosingWindow.vue";
import LinkActivityWindow from "./LinkActivityWindow.vue";
import LogTimeWindow from "./LogTimeWindow.vue";
import NewActivityWindow from "./NewActivityWindow.vue";
import TeamWindow from "./TeamWindow.vue";
import {
  closeWindow,
  loadWork,
  onScreen,
  tellTheCustomer,
  workOf,
  workWindow,
} from "./ticketWork";

const props = defineProps<{ ticketId: string }>();
const ticket = inject(TicketSymbol)!;
const route = useRoute();
const router = useRouter();
const work = computed(() => workOf(props.ticketId));

// a window belongs to the ticket it was opened on
watch(
  () => props.ticketId,
  (id, before) => {
    if (before) closeWindow();
    onScreen.value = String(id);
  },
  { immediate: true }
);

// read again whenever the ticket was written: an activity finished elsewhere writes in its ticket too
watch(
  () => [props.ticketId, ticket.value?.doc?.modified],
  ([id]) => loadWork(String(id)),
  { immediate: true }
);

// « Tell the customer », pressed on the activity itself: the ticket opens on the answer already written
watch(
  () => route.query.reply,
  (activity) => {
    if (typeof activity !== "string" || !activity) return;
    const { reply: _reply, ...query } = route.query;
    router.replace({ query });
    tellTheCustomer(props.ticketId, activity);
  },
  { immediate: true }
);

onBeforeUnmount(() => {
  closeWindow();
  if (onScreen.value === String(props.ticketId)) onScreen.value = null;
});
</script>
