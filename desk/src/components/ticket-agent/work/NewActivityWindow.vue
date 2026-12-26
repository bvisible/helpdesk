<!-- //// Neoffice — added file (no upstream equivalent): « New activity » of a ticket. Remote work opens at once; at the workshop
     //// or at the customer's, the appointment is chosen in the activities' own window, already filled. -->
<template>
  <WorkWindow
    side
    :eyebrow="__('Ticket #{0}', work.ticket)"
    :title="__('New activity')"
    :card-title="__('What will be created')"
    :primary="
      place === 'remote'
        ? __('Create the activity')
        : __('Choose the appointment')
    "
    :disabled="!ready"
    :busy="busy"
    :dirty="touched"
    :said="said"
    @close="closeWindow"
    @primary="create"
  >
    <div v-if="work.customer">
      <FormControl
        type="text"
        size="lg"
        variant="outline"
        :label="__('Customer')"
        :model-value="work.customer_name || work.customer"
        readonly
      />
    </div>
    <div v-else data-first>
      <FormControl
        v-model="search"
        type="text"
        size="lg"
        variant="outline"
        autocomplete="off"
        :label="__('Customer')"
        :placeholder="__('Search for a customer')"
      />
      <p v-if="wroteIt" class="naw-muted">
        {{ __("Written by {0}", wroteIt) }}
      </p>
      <p v-if="customer && whySuggested(chosenCustomer)" class="naw-muted">
        {{ whySuggested(chosenCustomer) }}
      </p>
      <div v-if="!customer || searching" class="naw-found">
        <button
          v-for="found in customers"
          :key="found.name"
          type="button"
          class="naw-line"
          @click="choose(found)"
        >
          {{ found.customer_name }}
          <small v-if="whySuggested(found)">{{ whySuggested(found) }}</small>
        </button>
        <p v-if="!customers.length" class="naw-muted">
          {{
            sought
              ? __("No customer by this name.")
              : __(
                  "This person is at no customer yet. Search for the customer by name."
                )
          }}
        </p>
      </div>
      <KeepSender v-if="mayKeep" v-model="person" :sender="work.sender" />
    </div>

    <FormControl
      v-model="title"
      type="text"
      size="lg"
      variant="outline"
      maxlength="140"
      :label="__('To do')"
      :data-first="work.customer ? '' : undefined"
      @input="touched = true"
    />

    <WorkChoice
      v-model="place"
      :label="__('Where')"
      :options="[
        { value: 'remote', label: __('Remote') },
        { value: 'workshop', label: __('At the workshop') },
        { value: 'customer', label: __('At the customer\'s') },
      ]"
      @update:model-value="touched = true"
    />

    <div v-if="asks">
      <p id="naw-project" class="naw-label">{{ __("Project") }}</p>
      <RadioGroupRoot
        :model-value="project ?? undefined"
        aria-labelledby="naw-project"
        class="naw-projects"
        @update:model-value="pick"
      >
        <RadioGroupItem
          v-for="row in shown"
          :key="row.name"
          :value="row.name"
          class="naw-project"
        >
          <span class="naw-dot" />
          <span class="naw-words">
            <b>{{ __("The same project: « {0} »", row.title) }}</b>
            <small>{{ since(row) }}</small>
          </span>
        </RadioGroupItem>
        <RadioGroupItem :value="NEW" class="naw-project">
          <span class="naw-dot" />
          <span class="naw-words"
            ><b>{{ __("A new project") }}</b></span
          >
        </RadioGroupItem>
      </RadioGroupRoot>
      <Button
        v-if="projects.length > shown.length"
        class="mt-2"
        variant="ghost"
        :label="__('See the {0} open projects', projects.length)"
        @click="all = true"
      />
    </div>

    <template #card>
      <dl class="naw-sum">
        <div>
          <dt>{{ __("Activity") }}</dt>
          <dd>{{ whereSaid }}</dd>
        </div>
        <div>
          <dt>{{ __("Project") }}</dt>
          <dd>{{ projectSaid }}</dd>
        </div>
        <div>
          <dt>{{ __("Hours") }}</dt>
          <dd>{{ hoursSaid }}</dd>
        </div>
      </dl>
    </template>
    <template v-if="work.customer" #links>
      <Button
        variant="ghost"
        :label="__('Link to an open activity')"
        @click="openWindow('link', workWindow.then)"
      />
    </template>
  </WorkWindow>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { watchDebounced } from "@vueuse/core";
import { Button, FormControl, toast } from "frappe-ui";
import { RadioGroupItem, RadioGroupRoot } from "reka-ui";
import { computed, ref, watch } from "vue";
import { phoneNumbersAreAcceptable } from "../../frappe-ui/PhoneControl/phoneGuard";
import KeepSender from "./KeepSender.vue";
import WorkChoice from "./WorkChoice.vue";
import WorkWindow from "./WorkWindow.vue";
import {
  ask,
  closeWindow,
  customersFor,
  dayText,
  goToTheDoor,
  hasTheSender,
  hoursText,
  keepWork,
  lookAt,
  openWindow,
  whySuggested,
  workWindow,
  type OpenProject,
  type SenderContact,
  type SuggestedCustomer,
  type WorkState,
} from "./ticketWork";

const props = defineProps<{ work: WorkState }>();
const NEW = "new";
const FIRST = 3;

const title = ref(props.work.subject || "");
const place = ref<string>("remote");
const project = ref<string | null>(null);
const all = ref(false);
const touched = ref(false);
const busy = ref(false);

// ---- a ticket whose customer the helpdesk does not know
const search = ref("");
const searching = ref(false);
const customer = ref<string | null>(null);
const customers = ref(props.work.suggested_customers);
const sought = ref(""); // the words these customers answer
const looked = ref<WorkState | null>(null);
const facts = computed(() => looked.value || props.work);

watchDebounced(
  search,
  async (words) => {
    if (customer.value && words === chosenName.value) return;
    searching.value = true;
    customer.value = looked.value = project.value = null;
    const found = words.trim()
      ? await customersFor(words)
      : props.work.suggested_customers;
    if (words !== search.value) return;
    customers.value = found;
    sought.value = words.trim();
  },
  { debounce: 250 }
);
const chosenName = ref("");
const chosenCustomer = ref<SuggestedCustomer | null>(null);
const wroteIt = computed(() => {
  const { name, email } = props.work.sender || {};
  return [...new Set([name, email].filter(Boolean))].join(" · ");
});
async function choose(found: SuggestedCustomer, byHand = true) {
  if (byHand) touched.value = true;
  searching.value = false;
  looked.value = project.value = null;
  customer.value = found.name;
  chosenCustomer.value = found;
  search.value = chosenName.value = found.customer_name;
  const answer = await lookAt(props.work.ticket, found.name);
  // another one was chosen, or searched for, while the instance answered
  if (customer.value !== found.name) return;
  if (answer) looked.value = answer;
  else {
    customer.value = null;
    searching.value = true;
  }
}
// the one customer the sender's address leads to; another is searched for in the same field
const sure = props.work.suggested_customers.find((one) => one.sure);
if (!props.work.customer && sure) choose(sure, false);
// whoever wrote it may be added to the contacts of the customer chosen, unless they are one of them
const person = ref<SenderContact | null>(null);
const mayKeep = computed(
  () =>
    !!props.work.may_add_contact &&
    !!customer.value &&
    !hasTheSender(props.work, customer.value)
);
const added = computed(() => (mayKeep.value ? person.value : null));
watch(person, () => (touched.value = true), { deep: true });
// his open projects and his prepaid hours are on their way: nothing is created before they are on the screen
const looking = computed(() => !!customer.value && !looked.value);

// ---- the project: asked about only when the customer has one open
const projects = computed(() => facts.value.open_projects);
const shown = computed(() =>
  all.value ? projects.value : projects.value.slice(0, FIRST)
);
const repair = computed(() => place.value === "workshop" && props.work.repairs);
const asks = computed(() => projects.value.length > 0 && !repair.value);
const chosen = computed(() =>
  asks.value
    ? projects.value.find((row) => row.name === project.value)
    : undefined
);
function pick(value: unknown) {
  touched.value = true;
  project.value = String(value);
}
function since(row: OpenProject) {
  return [
    row.since && __("open since {0}", dayText(row.since)),
    row.ticket && __("ticket #{0}", row.ticket),
  ]
    .filter(Boolean)
    .join(" · ");
}

// ---- what will be created
const whereSaid = computed(
  () =>
    ({
      remote: __("remote, no appointment"),
      workshop: __("at the workshop, appointment to choose"),
      customer: __("at the customer's, appointment to choose"),
    }[place.value])
);
const projectSaid = computed(() => {
  if (repair.value) return __("chosen with the appointment");
  if (chosen.value) return chosen.value.title;
  return !asks.value || project.value === NEW ? __("new") : __("to choose");
});
const hoursSaid = computed(() =>
  facts.value.pack
    ? __("Hour pack, {0} left", hoursText(facts.value.pack.left))
    : __("to invoice")
);
const known = computed(() => !!(props.work.customer || customer.value));
const said = computed(() => {
  if (!props.work.may_create) return props.work.why_not || "";
  if (looking.value) return "";
  if (!known.value) return __("Choose the customer");
  if (added.value && !added.value.name.trim())
    return __("Give the person's name");
  if (added.value && !(added.value.email.trim() || added.value.phone.trim()))
    return __("Give an e-mail address or a phone number");
  if (!title.value.trim()) return __("Say what is to be done");
  if (asks.value && !project.value) return __("Choose the project");
  return "";
});
const ready = computed(
  () => props.work.may_create && known.value && !looking.value && !said.value
);

async function create() {
  if (busy.value || !phoneNumbersAreAcceptable()) return;
  busy.value = true;
  const made = await ask<{
    activity: string | null;
    door: { url: string } | null;
    state: WorkState;
  }>("new_activity", {
    ticket: props.work.ticket,
    title: title.value.trim(),
    place: place.value,
    customer: customer.value,
    project: chosen.value?.name || null,
    // an instance whose activities are older than this window does not know the word
    ...(added.value ? { person: added.value } : {}),
  });
  busy.value = false;
  if (!made) return;
  if (made.door) return goToTheDoor(made.door);
  keepWork(made.state);
  toast.success(__("Activity created."));
  if (workWindow.then) return openWindow(workWindow.then);
  closeWindow();
}
</script>

<style scoped>
.naw-label {
  margin: 0 0 6px;
  font-size: 13px;
  color: var(--ink-gray-6);
}
.naw-muted {
  margin: 8px 0 0;
  font-size: 13px;
  color: var(--ink-gray-6);
}
.naw-found {
  display: flex;
  flex-direction: column;
  margin-top: 6px;
}
.naw-line {
  padding: 8px 12px;
  font-size: 14px;
  text-align: start;
  border-radius: 8px;
}
.naw-line small {
  display: block;
  font-size: 13px;
  color: var(--ink-gray-6);
}
.naw-line:hover,
.naw-line:focus-visible {
  background: var(--surface-gray-2);
}
.naw-projects {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.naw-project {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 12px;
  text-align: start;
  background: var(--surface-base);
  border: 1px solid var(--outline-gray-3);
  border-radius: 10px;
}
.naw-project:hover {
  background: var(--surface-gray-1);
}
.naw-project[data-state="checked"] {
  border-color: var(--ink-gray-9);
  box-shadow: inset 0 0 0 1px var(--ink-gray-9);
}
.naw-project:focus-visible {
  outline: 2px solid var(--outline-blue-5);
  outline-offset: 2px;
}
.naw-dot {
  flex: 0 0 16px;
  height: 16px;
  margin-top: 2px;
  border: 1px solid var(--outline-gray-5);
  border-radius: 999px;
}
.naw-project[data-state="checked"] .naw-dot {
  border: 5px solid var(--ink-gray-9);
}
.naw-words {
  min-width: 0;
  line-height: 1.4;
}
.naw-words b {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--ink-gray-9);
}
.naw-words small {
  font-size: 13px;
  color: var(--ink-gray-6);
}
.naw-sum {
  margin: 14px 0 0;
}
.naw-sum div {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 0;
  font-size: 13px;
  border-bottom: 1px solid var(--outline-gray-2);
}
.naw-sum dt {
  color: var(--ink-gray-6);
}
.naw-sum dd {
  margin: 0;
  font-weight: 500;
  text-align: end;
  color: var(--ink-gray-9);
}
</style>
