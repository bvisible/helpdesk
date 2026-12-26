<!-- //// Neoffice — added file (no upstream equivalent). Under the customer chosen for a ticket that had none: whoever wrote it can
     //// be added to that customer's contacts, with an address and a number. Never by itself: the box is empty until it is ticked. -->
<template>
  <div class="nks">
    <Checkbox
      size="md"
      :label="__('Add this person to the customer\'s contacts')"
      :model-value="!!person"
      @update:model-value="(ticked) => (person = ticked ? { ...typed } : null)"
    />
    <div v-if="person" class="nks-fields">
      <FormControl
        v-model="person.name"
        class="nks-name"
        type="text"
        size="lg"
        variant="outline"
        autocomplete="off"
        maxlength="140"
        :label="__('Name')"
      />
      <FormControl
        v-model="person.email"
        type="email"
        size="lg"
        variant="outline"
        autocomplete="off"
        maxlength="140"
        :label="__('Email')"
      />
      <PhoneField
        v-model="person.phone"
        size="lg"
        variant="outline"
        :label="__('Phone')"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { __ } from "@/translation";
import { Checkbox, FormControl } from "frappe-ui";
import { reactive, watch } from "vue";
import PhoneField from "../../frappe-ui/PhoneControl/NeoPhoneField.vue";
import type { Sender, SenderContact } from "./ticketWork";

const props = defineProps<{ sender?: Sender }>();
// null: nobody is added
const person = defineModel<SenderContact | null>({ required: true });

// what the ticket says of them, then what was typed: unticked and ticked again, it is still there
const typed = reactive<SenderContact>({
  name: props.sender?.name || "",
  email: props.sender?.email || "",
  phone: props.sender?.phone || "",
});
watch(person, (now) => now && Object.assign(typed, now), { deep: true });
</script>

<style scoped>
.nks {
  margin-top: 12px;
}
.nks-fields {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px 16px;
  margin-top: 12px;
}
.nks-name {
  grid-column: 1 / -1;
}
@media (max-width: 640px) {
  .nks-fields {
    grid-template-columns: 1fr;
  }
}
</style>
