//// Neoffice — added file (no upstream equivalent): what a server search hit says about itself — its ticket, its line and where it
//// opens — moved out of searchCommands.ts unchanged, so the palette and the group « In Helpdesk » of the desk's answering bar
//// (shellGroup.ts) read a hit the same way, from one copy. No component, no router: a plain check runs it.
import type { RouteLocationRaw } from "vue-router";
import type { SearchItem } from "./paletteTypes";

/** "Open · #0484" — enough to tell apart tickets sharing a subject. */
export function searchSubtitle(item: SearchItem): string {
  const ticketId = ticketIdOf(item);
  return [item.status, ticketId && `#${ticketId}`].filter(Boolean).join(" · ");
}

export function ticketIdOf(item: SearchItem): string {
  if (item.doctype === "HD Ticket") return item.name;
  return item.reference_ticket || item.reference_name || "";
}

export function routeForSearchItem(item: SearchItem): RouteLocationRaw {
  const ticketId = ticketIdOf(item);
  if (item.doctype === "HD Ticket") {
    return { name: "TicketAgent", params: { ticketId } };
  }
  const prefix = item.doctype === "Comment" ? "comment" : "communication";
  return {
    name: "TicketAgent",
    params: { ticketId },
    hash: "#activity",
    query: { highlight: `${prefix}-${item.name}` },
  };
}
