<template>
  <div class="flex w-[382px] flex-col border-s gap-4">
    <!-- Ticket ID -->
    <div class="flex items-center justify-between border-b px-5 py-3">
      <!-- //// Neoffice — wrapped in __(): upstream showed this string in English on every non-English site -->
      <span class="cursor-copy text-md-semibold">{{
        __("Ticket details")
      }}</span>
    </div>
    <!-- user info and sla info -->
    <div class="flex flex-col gap-4 pt-0 px-5 py-3 border-b">
      <!-- user info -->
      <div class="flex gap-2">
        <Avatar
          size="2xl"
          :image="ticket.data.contact.image"
          :label="ticket.data.contact.name"
        />
        <div class="flex items-center justify-between">
          <Tooltip :text="ticket.data.contact.name">
            <div class="w-[242px] truncate text-2xl-medium">
              {{ ticket.data.contact.name }}
            </div>
          </Tooltip>
          <div
            class="flex gap-1.5"
            v-if="
              !ticket.data.feedback_rating && ticket.data.status !== 'Closed'
            "
          >
            <Tooltip :text="ticket.data.contact.email_id">
              <Button class="h-7 w-7" @click="emit('open')">
                <template #icon>
                  <EmailIcon class="h-4 w-4" />
                </template>
              </Button>
            </Tooltip>
          </div>
        </div>
      </div>

      <!-- Ticket Info -->
      <div
        class="flex items-center text-base leading-5"
        v-for="field in ticketBasicInfo"
      >
        <span class="w-[126px] text-sm text-ink-gray-5">{{
          __(field.label)
        }}</span>
        <span
          class="text-base text-ink-gray-8 flex-1"
          :class="!field.value && 'text-ink-gray-4'"
        >
          {{ field.value || "—" }}
        </span>
      </div>

      <!-- sla info -->
      <div
        v-for="data in slaData"
        :key="data.title"
        class="flex items-center text-base"
      >
        <div class="w-[126px] text-ink-gray-5 text-sm">{{ data.title }}</div>
        <div
          class="break-words text-base text-ink-gray-8 flex items-center gap-2"
        >
          <Tooltip :text="dateFormat(data.value, dateTooltipFormat)">
            <span class="truncate text-base" :class="data.textColor">
              {{ __(data.label) }}
            </span>
          </Tooltip>
          <!-- SLA explanation icon -->
          <!-- //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site) -->
          <Tooltip
            v-if="
              dayjsLocal(data.value).diff(dayjsLocal(), 'day', true) > 4 &&
              data.name === 'Resolution'
            "
            :text="
              __(
                'This date is calculated based on configured SLAs, working hours, and holidays.'
              )
            "
          >
            <lucide-circle-question-mark
              class="h-4 w-4 text-ink-gray-6 cursor-pointer"
            />
          </Tooltip>
        </div>
      </div>
    </div>
    <!-- feedback component -->
    <TicketFeedback
      v-if="ticket.data.feedback_rating"
      class="border-b text-base text-ink-gray-5"
      :ticket="ticket.data"
    />
    <div class="flex flex-col gap-4 pt-0 px-5 py-3 overflow-y-scroll">
      <div
        class="flex items-center text-base leading-5"
        v-for="field in ticketAdditionalInfo"
        :key="field.fieldname"
      >
        <span class="w-[126px] text-sm text-ink-gray-5">{{
          __(field.label)
        }}</span>
        <Tooltip :disabled="!storedStamp(field)" :text="storedStamp(field)">
          <span class="text-base text-ink-gray-8 flex-1">{{
            field.value
          }}</span>
        </Tooltip>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  slaLabel,
  slaTextColor,
  useSLA,
  type SLAMetric,
} from "@/composables/useSLA";
import { ITicket } from "@/pages/ticket/symbols";
import { Field } from "@/types";
import { dateFormat, dateTooltipFormat } from "@/utils";
import { Avatar, dayjs, dayjsLocal, Tooltip } from "frappe-ui";
import { computed, inject } from "vue";
//// Neoffice — added: __() import for the wraps below
import { __ } from "@/translation";
//// Neoffice — added: statusLabel() for the status value below
import { useTicketStatusStore } from "@/stores/ticketStatus";

const emit = defineEmits(["open"]);

const ticket = inject(ITicket);
//// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
const { statusLabel } = useTicketStatusStore();

interface SLARow {
  title: string;
  //// Neoffice — added: untranslated identity of the row, compared in the template (title is the translated label)
  name: string;
  metric: SLAMetric;
  value: string;
}

const { firstResponse, resolution } = useSLA(
  computed(() => ({ doc: ticket.data }))
);

const slaData = computed(() =>
  [
    //// Neoffice — wrapped in __(): upstream showed this string in English on every non-English site (label only, `name` is the identity the template compares)
    {
      title: __("First Response"),
      name: "First Response",
      metric: firstResponse.value,
      value: ticket.data.first_responded_on || ticket.data.response_by,
    },
    {
      //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
      title: __("Resolution"),
      name: "Resolution",
      metric: resolution.value,
      value: ticket.data.resolution_date || ticket.data.resolution_by,
    },
  ]
    .filter((row): row is SLARow => Boolean(row.metric))
    .map((row) => ({
      title: row.title,
      //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
      name: row.name,
      value: row.value,
      label: slaLabel(row.metric),
      textColor: slaTextColor(row.metric),
    }))
);

//// Neoffice — wrapped in __(): upstream showed this string in English on every non-English site
//// (the template calls __(field.label) again, which is harmless). The status goes through
//// statusLabel(): the default statuses have their own qualified msgid (stores/ticketStatus.ts).
const ticketBasicInfo = computed(() => [
  {
    label: __("Ticket ID"),
    value: ticket.data.name,
  },
  {
    //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
    label: __("Status"),
    value: statusLabel(ticket.data.status),
    bold: true,
  },
]);

function storedStamp(field) {
  if (field.fieldtype === "Date")
    //// Neoffice — "ll" is upstream's "MMM D, YYYY" in English, and the order of the language elsewhere
    return dayjs(field.raw).format("ddd, ll");
  if (field.fieldtype === "Datetime")
    return dayjs(field.raw).format(dateTooltipFormat);
  return "";
}

const ticketAdditionalInfo = computed(() => {
  //// Neoffice — wrapped in __(): upstream showed this string in English on every non-English site
  const fields = [
    {
      fieldname: "subject",
      //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
      label: __("Subject"),
      value: ticket.data.subject,
    },
    {
      fieldname: "team",
      //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
      label: __("Team"),
      value: ticket.data.agent_group,
    },
    {
      fieldname: "priority",
      //// Neoffice — i18n of the v1.31.0 merge: __() wrap or label/value split (upstream shows this string in English on every non-English site)
      label: __("Priority"),
      value: ticket.data.priority,
    },
  ];
  const custom_fields = ticket.data.template.fields
    .filter(
      (field: Field) =>
        ["subject", "team", "priority"].indexOf(field.fieldname) === -1 &&
        ticket.data[field.fieldname] != null &&
        ticket.data[field.fieldname] !== ""
    )
    .map((field: Field) => {
      const option = {
        fieldname: field.fieldname,
        fieldtype: field.fieldtype,
        label: field.label,
        value: ticket.data[field.fieldname],
        raw: ticket.data[field.fieldname],
      };
      if (field.fieldtype === "Date") {
        option.value = dayjs(option.value).format(
          window.date_format.toUpperCase()
        );
      }
      if (field.fieldtype === "Datetime") {
        // window.time_format
        option.value = dayjs(option.value).format(
          `${window.date_format.toUpperCase()} ${window.time_format}`
        );
      }
      return option;
    });

  // return only fields with values for customers
  return [...fields, ...custom_fields].filter(
    (field) => field.value != null && field.value !== ""
  );
});
</script>

<style scoped></style>
