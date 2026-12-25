<!-- //// Neoffice — added file (no upstream equivalent): « Note time » on a ticket. The hour goes to the ticket's activity, and
     //// whoever pays it is said here: the customer's prepaid pack, an invoice, or nobody. -->
<template>
  <WorkWindow
    :eyebrow="current?.title || __('Ticket #{0}', work.ticket)"
    :title="__('Note time')"
    :primary="
      minutes > 0
        ? __('Note {0}', hoursText(minutes / 60))
        : __('Note the time')
    "
    :disabled="!ready"
    :busy="busy"
    :dirty="touched"
    :said="said"
    @close="closeWindow"
    @primary="write"
  >
    <div class="nlt-row">
      <FormControl
        v-model="day"
        type="date"
        format="DD.MM.YYYY"
        size="lg"
        variant="outline"
        :label="__('Day')"
        :max="isoDay()"
        @input="touched = true"
      />
      <FormControl
        data-first
        :model-value="texts.from"
        type="text"
        size="lg"
        variant="outline"
        inputmode="numeric"
        :label="__('Starts at')"
        @update:model-value="(v: string) => typed('from', v)"
        @blur="tidy"
      />
      <FormControl
        :model-value="texts.to"
        type="text"
        size="lg"
        variant="outline"
        inputmode="numeric"
        :label="__('Ends at')"
        @update:model-value="(v: string) => typed('to', v)"
        @blur="tidy"
      />
      <FormControl
        :model-value="texts.length"
        type="text"
        size="lg"
        variant="outline"
        :label="__('Duration')"
        @update:model-value="(v: string) => typed('length', v)"
        @blur="tidy"
      />
    </div>
    <FormControl
      v-model="note"
      type="textarea"
      size="lg"
      variant="outline"
      :rows="3"
      :label="__('What was done for this ticket')"
      @input="touched = true"
    />
    <WorkChoice
      v-model="paid"
      :label="__('Payment of the hours')"
      :options="payers"
      @update:model-value="touched = true"
    />
  </WorkWindow>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { FormControl, toast } from "frappe-ui";
import { computed, reactive, ref } from "vue";
import WorkChoice from "./WorkChoice.vue";
import WorkWindow from "./WorkWindow.vue";
import {
  ask,
  closeWindow,
  currentOf,
  hoursText,
  isoDay,
  keepWork,
  type WorkState,
} from "./ticketWork";
import { clockText, readClock, readLength } from "./clock";

const props = defineProps<{ work: WorkState }>();
const OFFERED = "offered";

const current = computed(() => currentOf(props.work));
const pack = computed(() => props.work.pack);
const busy = ref(false);
const touched = ref(false);
const note = ref("");
const day = ref(isoDay());
// one slice, whatever the number of times « Note » is sent
const reference = crypto.randomUUID();

// The three texts are what is typed; the hours are read from them at each key, so that ↵ never sends an older figure.
const now = new Date();
const end = Math.floor((now.getHours() * 60 + now.getMinutes()) / 5) * 5;
const texts = reactive({
  from: clockText(Math.max(0, end - 30)),
  to: clockText(end),
  length: hoursText(Math.min(end, 30) / 60),
});
const from = computed(() => readClock(texts.from));
const to = computed(() => readClock(texts.to));
const minutes = computed(() => (to.value ?? 0) - (from.value ?? 0));

function typed(what: keyof typeof texts, text: string) {
  touched.value = true;
  texts[what] = text;
  if (from.value === null) return;
  if (what === "length") {
    const length = readLength(text);
    // the end moves, the start stays: until midnight at most
    if (length) {
      texts.to = clockText(Math.min(from.value + length, 24 * 60 - 1));
    }
  } else if (to.value !== null) {
    texts.length = minutes.value > 0 ? hoursText(minutes.value / 60) : "";
  }
}

/** The field is left: what was typed takes the house's writing. */
function tidy() {
  if (from.value !== null) texts.from = clockText(from.value);
  if (to.value !== null) texts.to = clockText(to.value);
  if (from.value !== null && to.value !== null) {
    texts.length = minutes.value > 0 ? hoursText(minutes.value / 60) : "";
  }
}

const paid = ref<string>(pack.value?.paid_by || "Invoice");
const payers = computed(() => {
  const offered = { value: OFFERED, label: __("Given free") };
  const invoice = { value: "Invoice", label: __("Invoice") };
  if (!pack.value) return [invoice, offered];
  const prepaid = {
    value: "Pack",
    label: __("Hour pack · {0} left", hoursText(pack.value.left)),
  };
  if (pack.value.may_change) return [prepaid, invoice, offered];
  return [pack.value.paid_by === "Pack" ? prepaid : invoice, offered];
});

const future = computed(
  () =>
    day.value > isoDay() ||
    (day.value === isoDay() &&
      (to.value ?? 0) >
        new Date().getHours() * 60 + new Date().getMinutes() + 5)
);
const unread = computed(
  () =>
    from.value === null || to.value === null || !readLength(texts.length || "1")
);
const said = computed(() => {
  if (!props.work.may_log) return props.work.why_not_log || "";
  if (unread.value) return __("Write the time like this: 10:15.");
  if (minutes.value <= 0) return __("The end is before the start.");
  if (future.value) return __("This time has not happened yet.");
  const over = pack.value && minutes.value / 60 - pack.value.left;
  if (paid.value === "Pack" && over && over > 0.004) {
    return __("Beyond the pack: {0}, to invoice.", hoursText(over));
  }
  return "";
});
const ready = computed(
  () =>
    props.work.may_log &&
    !!day.value &&
    !unread.value &&
    minutes.value > 0 &&
    !future.value
);

async function write() {
  if (busy.value) return;
  busy.value = true;
  const written = await ask<{ state: WorkState }>("log_time", {
    ticket: props.work.ticket,
    from_time: `${day.value} ${clockText(from.value!)}:00`,
    to_time: `${day.value} ${clockText(to.value!)}:00`,
    client_ref: reference,
    note: note.value.trim() || null,
    billable: paid.value === OFFERED ? 0 : null,
    paid_by:
      pack.value?.may_change && paid.value !== OFFERED ? paid.value : null,
  });
  busy.value = false;
  if (!written) return;
  keepWork(written.state);
  toast.success(__("{0} noted.", hoursText(minutes.value / 60)));
  closeWindow();
}
</script>

<style scoped>
.nlt-row {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) repeat(3, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 480px) {
  .nlt-row {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
