//// Neoffice — added file (no upstream equivalent): the agent portal's group « In Helpdesk » of the desk's own answering bar, which
//// nora's door (nora_shell_bar.js) brings to this page. The shell's search field opens that bar; this group gives it what the
//// palette's field found — the tickets (and the messages of a ticket) the server's search finds, and the palette's two rows under
//// them — so the field loses nothing. It holds no component and no router: the sidebar hands it the read and the way to open.
import type { RouteLocationRaw } from "vue-router";
import { stripTags, type SearchItem } from "./paletteTypes";
import { routeForSearchItem, searchSubtitle } from "./searchItems";

const MIN_QUERY_LENGTH = 2;
// The door shows eight rows at most: the jump to a ticket number, five hits and the palette's two rows under them all fit.
const TICKETS_SHOWN = 5;

export interface BarRow {
  id: string;
  kind: "record" | "command";
  title: string;
  sub?: string;
  doctype?: string;
  run: () => void;
}

export interface HelpdeskGroupDeps {
  /** The agent portal: where the palette is offered. A customer, or an employee who is no agent, has no group. */
  available: () => boolean;
  /** The server's search of tickets, titles only (`helpdesk.api.search.search`), a refusal rejects. */
  hits: (query: string) => Promise<SearchItem[]>;
  /** Whether a ticket of that name exists (read as the agent), so that « Go to ticket » never leads to a page that says « not found ». */
  ticketExists: (ticketId: string) => Promise<boolean>;
  open: (to: RouteLocationRaw) => void;
  /** The group's name, written as a literal `__("…")` where it is passed, so the extractor of the catalogue sees it. */
  label: () => string;
  translate: (text: string, args?: string[]) => string;
}

export function ticketRow(item: SearchItem, open: HelpdeskGroupDeps["open"]): BarRow {
  return {
    id: `hit:${item.doctype}:${item.name}`,
    kind: "record",
    title: stripTags(item.title || item.content || item.name),
    sub: searchSubtitle(item),
    doctype: "HD Ticket",
    run: () => open(routeForSearchItem(item)),
  };
}

/** « #234 », or the number alone: someone reaching for a ticket. Null for any other words. */
export function ticketNumber(query: string): string | null {
  return query.match(/^#?(\d+)$/)?.[1] ?? null;
}

/** The palette's first row for a ticket number, as `ticketJumpCommand` (commands.ts): only offered for a ticket that exists. */
export function jumpRow(ticketId: string, { open, translate }: HelpdeskGroupDeps): BarRow {
  return {
    id: "jump",
    kind: "command",
    title: translate("Go to ticket #{0}", [ticketId]),
    run: () => open({ name: "TicketAgent", params: { ticketId } }),
  };
}

/** The palette's rows under the hits: the advanced search, and (not for « #123 », which names a ticket) a new ticket. */
export function fallbackRows(query: string, { open, translate }: HelpdeskGroupDeps): BarRow[] {
  const rows: BarRow[] = [
    {
      id: "search",
      kind: "command",
      title: translate('Search for "{0}"', [query]),
      sub: translate("(advanced search)"),
      run: () => open({ name: "SearchAgent", query: { q: query } }),
    },
  ];
  if (!query.startsWith("#")) {
    rows.push({
      id: "create",
      kind: "command",
      title: translate('Create ticket "{0}"', [query]),
      run: () => open({ name: "TicketAgentNew", query: { subject: query } }),
    });
  }
  return rows;
}

export function helpdeskGroup(deps: HelpdeskGroupDeps) {
  return {
    id: "helpdesk",
    get label() {
      return deps.label();
    },
    here: () => deps.available(),
    rest: () => ({ starters: [] as { id: string; label: string; prompt: string }[] }),
    async search(text: string): Promise<BarRow[]> {
      const query = String(text ?? "").trim();
      if (!deps.available() || query.length < MIN_QUERY_LENGTH) return [];
      // A refusal or a missing index tells nobody: the palette's two rows stay, as they did in the field.
      // A number is also looked up as a ticket, in the same breath: the jump is offered only for a ticket that exists.
      const ticketId = ticketNumber(query);
      const [items, exists] = await Promise.all([
        deps.hits(query).catch(() => [] as SearchItem[]),
        ticketId ? deps.ticketExists(ticketId).catch(() => false) : Promise.resolve(false),
      ]);
      return [
        ...(ticketId && exists ? [jumpRow(ticketId, deps)] : []),
        ...items.slice(0, TICKETS_SHOWN).map((item) => ticketRow(item, deps.open)),
        ...fallbackRows(query, deps),
      ];
    },
  };
}
