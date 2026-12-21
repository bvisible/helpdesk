<template>
  <!-- //// Neoffice — plain quotes instead of backticks: the .vue extractor only reads quoted msgids (this one reached fr.po only through the committed build); same msgid -->
  <!-- //// Neoffice — plain quotes instead of backticks (see above); same msgid -->
  <!-- 16 commented this whole block out; a comment cannot hold another one, so the markers sit above it. -->
  <!-- <div
    v-if="ticketsToNavigate.data?.length > 1"
    class="flex gap-1 rtl:flex-row-reverse"
  >
    <Tooltip
      :text="
        getPreviousTicket()
          ? __('Go to previous ticket (Shift + <)')
          : __('No previous ticket')
      "
      :disabled="disableLeftCondition"
    >
      <Button
        variant="ghost"
        :disabled="disableLeftCondition"
        @click="goToPreviousTicket()"
      >
        <template #icon>
          <LucideChevronLeft class="size-4" />
        </template>
      </Button>
    </Tooltip>
    <Tooltip
      :text="
        getNextTicket()
          ? __('Go to next ticket (Shift + >)')
          : __('No next ticket')
      "
      :disabled="disableRightCondition"
    >
      <Button
        variant="ghost"
        :disabled="disableRightCondition"
        @click="goToNextTicket()"
      >
        <template #icon>
          <LucideChevronRight class="size-4" />
        </template>
      </Button>
    </Tooltip>
  </div> -->
</template>

<script setup lang="ts">
import { useShortcut } from "@/composables/shortcuts";
import {
  ticketsToNavigate,
  useTicketNavigation,
} from "@/composables/useTicketNavigation";
import { computed, onMounted } from "vue";

const {
  currentTicketIndex,
  goToNextTicket,
  goToPreviousTicket,
  getNextTicket,
  getPreviousTicket,
} = useTicketNavigation();

const disableLeftCondition = computed(() => {
  if (ticketsToNavigate.loading || !ticketsToNavigate.data?.length) return true;

  return currentTicketIndex.value == 0;
});

const disableRightCondition = computed(() => {
  if (ticketsToNavigate.loading || !ticketsToNavigate.data?.length) return true;
  if (ticketsToNavigate.data.length <= 1) return true;
  return currentTicketIndex.value >= ticketsToNavigate.data.length - 1;
});

onMounted(() => {
  // Register shortcuts and store cleanup functions
  useShortcut({ key: ">", shift: true }, () => {
    if (!disableRightCondition.value) {
      goToNextTicket();
    }
  });

  useShortcut({ key: "<", shift: true }, () => {
    if (!disableLeftCondition.value) {
      goToPreviousTicket();
    }
  });
});
</script>
