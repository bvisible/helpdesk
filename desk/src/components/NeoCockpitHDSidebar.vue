<!-- //// Neoffice — added file (no upstream equivalent): the Helpdesk flavour of
     //// the shared chrome, and the switch that keeps upstream's Sidebar.vue
     //// reachable. It renders NeoCockpitBridge normally and falls back to
     //// upstream's <Sidebar /> the moment the cockpit bundle fails to load, so a
     //// broken/absent neoffice_theme never leaves an agent without navigation.
     //// The context nav is derived from upstream's own agentPortalSidebarOptions
     //// / customerPortalSidebarOptions, so upstream's links stay the source of
     //// truth and a new upstream entry appears here for free. Recipe: ADR-015.
     //// Frappe 16: this SPA serves agents only (customers have the Studio portal at
     //// /help, which this chrome does not reach), so customerPortalSidebarOptions is gone. -->
<template>
  <Sidebar v-if="failed" />
  <!-- //// Neoffice — no `search-kbd` override here on purpose. It used to say
       //// "⌘K", a shortcut that does not exist: NeoCockpit binds ⌘G (its search
       //// effect tests `e.key === 'g'` and calls onSearch), so ⌘G is what opens
       //// the command palette, exactly as in the desk. The hardcoded label also
       //// stayed "⌘K" on Windows, where the default renders "Ctrl G". Without the
       //// override the library prints the key it actually listens to, on the right
       //// platform. -->
  <NeoCockpitBridge
    v-else
    :surface-app="surfaceApp"
    :context-nav="contextNav"
    :navigate="navigate"
    :on-search="openSearch"
    @failed="failed = true"
  />
  <HDCommandPalette v-if="!failed" />
  <!-- //// Neoffice — upstream mounts the settings window (SLA policies, teams, e-mail accounts, assignment
       //// rules…) in its own Sidebar.vue, which the cockpit replaces: with the cockpit loaded, the palette's
       //// « Paramètres » entries and every « manage » link set showSettingsModal and nothing opened (seen on
       //// osiris on 2026-11-13). The fallback Sidebar mounts its own, hence the same v-if as the palette. -->
  <SettingsModal v-if="!failed" v-model="showSettingsModal" />
  <!-- //// Neoffice — same reason: the palette's « Keyboard shortcuts » opened nothing, its window lives in Sidebar.vue. -->
  <ShortcutsModal v-if="!failed" v-model="showShortcutsModal" />
</template>

<script setup lang="ts">
/**
 * Helpdesk flavor of the shared Neoffice chrome (NeoCockpit). Maps the
 * fixed agent portal links into contextNav; the native Sidebar
 * stays as an automatic fallback. Pinned/public ticket views keep working
 * through the native fallback (they drive list state, not routes).
 * Recipe: neoffice ADR-015.
 */
import Sidebar from "@/components/layouts/Sidebar.vue";
import NeoCockpitBridge from "@/components/NeoCockpitBridge.vue";
//// Neoffice — upstream's palette is a self-contained component opened through
//// useCommandPalette().openPalette(), which the cockpit's search box calls (HDCommandPalette.vue
//// since v16.4.0, drawn with frappe-ui's own CommandPalette). Upstream mounts it in AppSidebar.vue.
import HDCommandPalette from "@/components/command-palette/HDCommandPalette.vue";
import { openPalette } from "@/components/command-palette/useCommandPalette";
//// Neoffice — the shell's search field is the desk's answering bar (20.12.2026, « one bar »), with the group « In Helpdesk » that
//// gives it what the palette's field found (shellGroup.ts); the palette stays on its own keys and answers when the bar does not open.
import { openSearchBar, whenShellBar } from "@/components/command-palette/shellBar";
import { helpdeskGroup } from "@/components/command-palette/shellGroup";
import type { SearchItem } from "@/components/command-palette/paletteTypes";
import { call } from "frappe-ui";
//// Neoffice — the settings window, mounted here while the cockpit replaces Sidebar.vue (see the template)
import SettingsModal from "@/components/Settings/SettingsModal.vue";
import { setActiveSettingsTab, showSettingsModal } from "@/components/Settings/settingsModal";
import ShortcutsModal from "@/components/modals/ShortcutsModal.vue";
import { useShortcut } from "@helpdesk/shared/shortcuts";

import { agentPortalSidebarOptions, showShortcutsModal } from "@/components/layouts/layoutSettings";
import { useAuthStore } from "@/stores/auth";
import { useRouter, useRoute } from "vue-router";
import { ref, computed, onMounted } from "vue";
import { __, translationsVersion } from "@/translation";

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();
const failed = ref(false);

// A computed, like contextNav below and for the same reason: set once in setup, the
// title stayed "Helpdesk" whenever the catalogue landed after the component was created.
const surfaceApp = computed(() => {
  void translationsVersion.value;
  return {
    name: "helpdesk",
    title: __("Helpdesk"),
    logo: "/assets/helpdesk/desk/favicon.svg",
  };
});

// fixed links carry icon COMPONENTS — map labels to lucide strings instead
//// Neoffice — keyed on the ROUTE name, not the label: the labels are translated
//// (layoutSettings wraps them in __()), so a French desk looked every icon up under
//// "Clients" / "Base de Connaissances" and fell back to the generic circle.
const ICONS: Record<string, string> = {
  // Home and Dashboard came with the upstream merge of 2026-09-24; unmapped, they
  // showed the generic circle.
  Home: "lucide-home",
  Dashboard: "lucide-layout-dashboard",
  TicketsAgent: "lucide-ticket",
  AgentKnowledgeBase: "lucide-book-open",
  CustomerList: "lucide-building",
  ContactList: "lucide-contact",
  CallLogs: "lucide-phone",
};

function navigate(r: string) {
  if (!r) return;
  if (r.startsWith("/app") || r.startsWith("http")) window.location.href = r;
  else router.push(r);
}

const contextNav = computed(() => {
  // The labels were translated once, when layoutSettings.ts was first imported, and
  // that usually happens before the catalogue arrives: the menu stayed in English on
  // a French site. Reading translationsVersion re-runs this computed once the
  // catalogue lands, and __() translates what was left in English. A label that was
  // already translated is not a msgid, so __() gives it back unchanged.
  void translationsVersion.value;
  //// Neoffice — the suspended emails are a view of the tickets (upstream's own sidebar maps them the same way).
  const currentName = route.name === "SuspendedEmails" ? "TicketsAgent" : (route.name as string);
  return [
    {
      items: agentPortalSidebarOptions.map((item: { label: string; to: string }) => ({
        label: __(item.label),
        icon: ICONS[item.to] || "lucide-circle",
        active:
          currentName === item.to ||
          String(currentName || "").startsWith(item.to),
        onClick: () => router.push({ name: item.to }),
      })),
    },
  ];
});

//// Neoffice — the settings' own key (⌘ ,), which the palette and the list of shortcuts announce: upstream listens for it in the
//// Sidebar.vue the cockpit replaces, so it did nothing. An agent only, as there; the fallback
//// Sidebar has its own.
onMounted(() => {
  useShortcut({ key: ",", meta: true }, () => {
    if (!failed.value && group.here()) showSettingsModal.value = !showSettingsModal.value;
  });
});

//// Neoffice — the bar first, the palette when it does not open (a customer has no bar, a failed load, an older cockpit bundle).
function openSearch() {
  openSearchBar(openPalette);
}

//// Neoffice — the group « In Helpdesk »: the tickets the server's search finds (what the palette's field showed), only in the agent
//// portal, offered to the door as soon as it is on the page.
//// Frappe 16 dropped isPaletteAvailable (the palette has no customer side any more): "agent portal" is read from the user's role.
const group = helpdeskGroup({
  available: () => Boolean(authStore.isAgent),
  hits: async (query) =>
    (await call("helpdesk.api.search.search", { query, title_only: true }))?.results ?? ([] as SearchItem[]),
  //// Neoffice — « Go to ticket #N » only for a ticket that exists (the agent reads it: a refusal is no ticket).
  ticketExists: async (ticketId) =>
    Boolean(
      (await call("frappe.client.get_value", { doctype: "HD Ticket", filters: { name: ticketId }, fieldname: "name" }))?.name
    ),
  open: (to) => router.push(to),
  label: () => __("In Helpdesk"),
  translate: __,
});

onMounted(() => whenShellBar((bar) => bar.register(group)));

//// Neoffice — back from the sign-in page of a mail provider: upstream's Sidebar.vue, which the cockpit replaces, opens
//// the settings on the mailboxes (the panel reads ?email_oauth itself). Without it the agent came back to a bare ticket list.
onMounted(() => {
  if (!route.query.email_oauth) return;
  setActiveSettingsTab("Email Accounts");
  showSettingsModal.value = true;
});
</script>
