<!-- //// Neoffice — added file (no upstream equivalent): one answer among a few, side by side; the chosen one in ink. -->
<template>
  <div>
    <p :id="id" class="nwc-label">{{ label }}</p>
    <RadioGroupRoot
      :model-value="modelValue ?? undefined"
      :aria-labelledby="id"
      class="nwc"
      orientation="horizontal"
      @update:model-value="(v) => $emit('update:modelValue', String(v))"
    >
      <RadioGroupItem
        v-for="option in options"
        :key="option.value"
        :value="option.value"
        class="nwc-item"
      >
        {{ option.label }}
      </RadioGroupItem>
    </RadioGroupRoot>
  </div>
</template>

<script setup lang="ts">
import { RadioGroupItem, RadioGroupRoot } from "reka-ui";
import { useId } from "vue";

defineProps<{
  label: string;
  options: { value: string; label: string }[];
  modelValue: string | null;
}>();
defineEmits<{ "update:modelValue": [value: string] }>();
const id = useId();
</script>

<style scoped>
.nwc-label {
  margin: 0 0 6px;
  font-size: 13px;
  color: var(--ink-gray-6);
}
.nwc {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.nwc-item {
  flex: 1 1 0;
  min-height: 38px;
  padding: 6px 14px;
  font-size: 14px;
  white-space: nowrap;
  color: var(--ink-gray-9);
  background: var(--surface-base);
  border: 1px solid var(--outline-gray-3);
  border-radius: 10px;
}
.nwc-item:hover {
  background: var(--surface-gray-2);
}
.nwc-item[data-state="checked"] {
  color: var(--ink-base);
  background: var(--ink-gray-9);
  border-color: var(--ink-gray-9);
}
.nwc-item:focus-visible {
  outline: 2px solid var(--outline-blue-5);
  outline-offset: 2px;
}
</style>
