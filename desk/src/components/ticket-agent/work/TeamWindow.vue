<!-- //// Neoffice — added file (no upstream equivalent): « Write to the team ». The customer called back: whoever is on the
     //// activity reads it there, and is told. The customer never sees it. -->
<template>
  <WorkWindow
    :eyebrow="current?.title || __('Ticket #{0}', work.ticket)"
    :title="__('Write to the team')"
    :primary="__('Send')"
    :disabled="!text.trim()"
    :busy="busy"
    :dirty="!!text.trim()"
    :said="__('The customer does not see it.')"
    @close="closeWindow"
    @primary="send"
  >
    <FormControl
      v-model="text"
      data-first
      type="textarea"
      size="lg"
      variant="outline"
      :rows="4"
      maxlength="2000"
      :label="
        current?.colleagues.length
          ? __('For {0}', current.colleagues.join(', '))
          : __('Message')
      "
      :placeholder="__('The customer called back: he is there from 14:00.')"
    />
  </WorkWindow>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { FormControl, toast } from "frappe-ui";
import { computed, ref } from "vue";
import WorkWindow from "./WorkWindow.vue";
import { ask, closeWindow, currentOf, type WorkState } from "./ticketWork";

const props = defineProps<{ work: WorkState }>();
const current = computed(() => currentOf(props.work));
const text = ref("");
const busy = ref(false);

async function send() {
  if (busy.value) return;
  busy.value = true;
  const sent = await ask<{ told: number }>("write_to_the_team", {
    ticket: props.work.ticket,
    text: text.value,
  });
  busy.value = false;
  if (!sent) return;
  toast.success(
    sent.told
      ? __("Written on the activity. People told: {0}.", sent.told)
      : __("Written on the activity.")
  );
  closeWindow();
}
</script>
