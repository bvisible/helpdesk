import TicketPriority from "@/components/TicketPriority.vue";
import { router } from "@/router";
import { GROUP, stripTags, type Command, type SearchItem } from "./paletteTypes";
//// Neoffice — a hit's line and where it opens now live in searchItems.ts (moved unchanged): the group « In Helpdesk » of the
//// desk's answering bar reads a hit the same way, from one copy.
import { routeForSearchItem, searchSubtitle } from "./searchItems";

/** Server full-text hits; `rank` keeps the server's relevance order. */
export function searchCommands(items: SearchItem[]): Command[] {
  return items.map((item, index) => ({
    id: `search-${item.doctype}-${item.name}`,
    title: stripTags(item.title || item.content || item.name),
    // The index's own highlighting — it knows which words matched.
    marked: item.title || item.content || item.name,
    subtitle: searchSubtitle(item),
    icon: TicketPriority,
    iconProps: { priority: item.priority, iconOnly: true },
    group: GROUP.results,
    rank: 950 - index,
    perform: () => router.push(routeForSearchItem(item)),
  }));
}

//// Neoffice — `searchSubtitle`, `ticketIdOf` and `routeForSearchItem` were here; they moved unchanged to searchItems.ts (read by shellGroup.ts too).
