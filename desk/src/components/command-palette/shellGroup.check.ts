//// Neoffice — added file (no upstream equivalent)
/**
 * Self-check for the agent portal's group « In Helpdesk » of the desk's answering bar (shellGroup.ts). Run with:
 *   node_modules/.bin/tsx src/components/command-palette/shellGroup.check.ts
 * (the same way as the palette's other checks; no test framework needed).
 *
 * What the field found before the bar (the palette's server hits, its two rows under the hits) the group still finds, and
 * a person who is no agent gets no row and no read.
 */
import assert from "node:assert/strict";
import { helpdeskGroup } from "./shellGroup";
import type { SearchItem } from "./paletteTypes";

const translate = (text: string, args?: string[]) =>
  (args ?? []).reduce((out, value, at) => out.replace(`{${at}}`, value), text);

interface Setup {
  available?: boolean;
  items?: SearchItem[];
  refused?: boolean;
  /** the tickets that exist (their names), for the jump by number */
  tickets?: string[];
  /** the read of the ticket by its name is refused */
  existsRefused?: boolean;
}

function setup({ available = true, items = [], refused = false, tickets = ["0195", "234"], existsRefused = false }: Setup = {}) {
  const calls: string[] = [];
  const existsCalls: string[] = [];
  const opened: unknown[] = [];
  const group = helpdeskGroup({
    available: () => available,
    hits: async (query) => {
      calls.push(query);
      if (refused) throw new Error("PermissionError");
      return items;
    },
    ticketExists: async (ticketId) => {
      existsCalls.push(ticketId);
      if (existsRefused) throw new Error("PermissionError");
      return tickets.includes(ticketId);
    },
    open: (to) => opened.push(to),
    label: () => "In Helpdesk",
    translate,
  });
  return { group, calls, existsCalls, opened };
}

const ticket: SearchItem = {
  doctype: "HD Ticket",
  name: "0195",
  title: "Commande de <mark>fleurs</mark> livrée incomplète",
  status: "Open",
  priority: "Low",
};
const reply: SearchItem = {
  doctype: "Communication",
  name: "COM-1",
  content: "Les <mark>fleurs</mark> sont arrivées",
  status: "Open",
  reference_name: "0193",
};

async function main() {
  // --- the group is the agent portal's, and says so --------------------------------------------------------------
  {
    const { group } = setup();
    assert.equal(group.id, "helpdesk");
    assert.equal(group.label, "In Helpdesk");
    assert.equal(group.here(), true);
    assert.deepEqual(group.rest(), { starters: [] });
  }
  {
    const { group } = setup({ available: false });
    assert.equal(group.here(), false, "the customer portal has no group");
  }

  // --- « fleurs » finds the ticket the palette finds, then the palette's two rows ----------------------------------
  {
    const { group, calls, opened } = setup({ items: [ticket, reply] });
    const rows = await group.search("  fleurs ");
    assert.deepEqual(calls, ["fleurs"], "one read, the text trimmed");
    assert.deepEqual(
      rows.map((row) => row.title),
      [
        "Commande de fleurs livrée incomplète",
        "Les fleurs sont arrivées",
        'Search for "fleurs"',
        'Create ticket "fleurs"',
      ],
      "the server's tags are gone; the hits come first, the two rows after them"
    );
    assert.equal(rows[0].sub, "Open · #0195");
    assert.equal(rows[0].doctype, "HD Ticket");
    assert.equal(rows[1].sub, "Open · #0193", "a message of a ticket says which ticket");
    assert.equal(rows[2].sub, "(advanced search)");
    assert.equal(new Set(rows.map((row) => row.id)).size, rows.length, "ids are unique");

    rows[0].run();
    rows[1].run();
    rows[2].run();
    rows[3].run();
    assert.deepEqual(opened, [
      { name: "TicketAgent", params: { ticketId: "0195" } },
      {
        name: "TicketAgent",
        params: { ticketId: "0193" },
        hash: "#activity",
        query: { highlight: "communication-COM-1" },
      },
      { name: "SearchAgent", query: { q: "fleurs" } },
      { name: "TicketAgentNew", query: { subject: "fleurs" } },
    ]);
  }

  // --- « #0195 » is someone reaching for a ticket, not naming a new one --------------------------------------------
  {
    const { group } = setup({ items: [ticket] });
    const rows = await group.search("#0195");
    assert.deepEqual(
      rows.map((row) => row.id).filter((id) => id.startsWith("create")),
      []
    );
    assert.equal(rows.at(-1)?.title, 'Search for "#0195"');
  }

  // --- a ticket number jumps straight to the ticket, first, as the palette's field did ("#234", or the number alone) ---
  {
    const { group, opened } = setup({ items: [ticket] });
    const rows = await group.search("0195");
    assert.equal(rows[0].title, "Go to ticket #0195", "the jump comes before the hits");
    assert.equal(rows[0].kind, "command");
    assert.deepEqual(
      rows.map((row) => row.id),
      [rows[0].id, "hit:HD Ticket:0195", "search", "create"],
      "then the hits and the two rows"
    );
    rows[0].run();
    assert.deepEqual(opened, [{ name: "TicketAgent", params: { ticketId: "0195" } }]);

    const hashed = await setup({ items: [] }).group.search("#234");
    assert.equal(hashed[0].title, "Go to ticket #234", "a hash is dropped from the number");
    assert.deepEqual(
      hashed.map((row) => row.id).filter((id) => id === "create"),
      [],
      "and still no « create » for « #… »"
    );

    const named = await setup({ items: [ticket] }).group.search("fleurs 2");
    assert.ok(!named.some((row) => row.title.startsWith("Go to ticket")), "a word is not a ticket number");

    const word = setup({ items: [ticket] });
    await word.group.search("fleurs 2");
    assert.deepEqual(word.existsCalls, [], "a word asks nothing about a ticket");
  }

  // --- a number that names no ticket leads nowhere: no jump row, so no « ticket not found » page (the tester, 20.12) ----
  {
    const absent = setup({ items: [], tickets: ["0195"] });
    const rows = await absent.group.search("99999");
    assert.deepEqual(absent.existsCalls, ["99999"], "one read of the ticket by its name");
    assert.ok(!rows.some((row) => row.id === "jump"), "no jump to a ticket that does not exist");
    assert.deepEqual(
      rows.map((row) => row.id),
      ["search", "create"],
      "the palette's two rows stay"
    );

    // a refused read says nothing either: no jump row, no error
    const refusedRead = setup({ items: [], existsRefused: true });
    const stillRows = await refusedRead.group.search("0195");
    assert.ok(!stillRows.some((row) => row.id === "jump"), "a refused read offers no jump");
    assert.deepEqual(
      stillRows.map((row) => row.id),
      ["search", "create"]
    );
  }

  // --- the door shows eight rows at most: five hits and the two rows fit -------------------------------------------
  {
    const many = Array.from({ length: 6 }, (_, at) => ({ ...ticket, name: `T${at}` }));
    const { group } = setup({ items: many });
    const rows = await group.search("fleurs");
    assert.equal(rows.length, 7, "five tickets, then the two rows");
    assert.ok(rows.length <= 8);
  }

  // --- a person who is no agent: no row, and no read at all ---------------------------------------------------------
  {
    const { group, calls } = setup({ available: false, items: [ticket] });
    assert.deepEqual(await group.search("fleurs"), []);
    assert.deepEqual(calls, [], "nothing is asked of the server");
  }

  // --- too short a text asks nothing --------------------------------------------------------------------------------
  {
    const { group, calls } = setup({ items: [ticket] });
    assert.deepEqual(await group.search("f"), []);
    assert.deepEqual(await group.search("   "), []);
    assert.deepEqual(calls, []);
  }

  // --- a search the server refuses or cannot do tells nobody, and the two rows stay ---------------------------------
  {
    const { group } = setup({ refused: true });
    const rows = await group.search("fleurs");
    assert.deepEqual(
      rows.map((row) => row.title),
      ['Search for "fleurs"', 'Create ticket "fleurs"']
    );
  }

  console.log("shellGroup.check.ts: ok");
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
