//// Neoffice — added file (no upstream equivalent). The work behind a ticket: the activity it opened or joined, its hours, and
//// the windows that change them. The rules and the rights are neoffice_activity's (ticket_work.py); this side only shows them.
//// Where that app is not installed, `state` does not answer and nothing at all is drawn.
import { reloadTicket, reloadTicketFeed } from "@/composables/useTicket";
import { useTicketStatusStore } from "@/stores/ticketStatus";
import { __ } from "@/translation";
import { call, toast } from "frappe-ui";
import { reactive, ref } from "vue";

const M = "neoffice_activity.ticket_work.";
// what a window of the desk is opened with, read once by the page it opens on (to_handle.js)
const DOOR = "neo_ticket_door";

export type Place = "remote" | "workshop" | "customer";
export type Payer = "Pack" | "Invoice";

export interface Activity {
  name: string;
  status: "Planned" | "In Progress" | "Completed" | "Invoiced" | "Cancelled";
  status_label: string;
  born_here: boolean;
  left_open: boolean;
  can_open: boolean;
  url: string | null;
  title: string | null;
  place: Place | null;
  place_label: string | null;
  date: string | null;
  start: string | null;
  ended: string | null;
  // whose work it is, when the ticket has become another customer's since
  other_customer: string | null;
  people: string[];
  // the same, without whoever reads: who a word to the team goes to
  colleagues: string[];
  hours: number | null;
  project: string | null;
  project_title: string | null;
}

export interface Pack {
  left: number;
  purchased: number;
  low: boolean;
  paid_by: Payer;
  may_change: boolean;
}

export interface OpenProject {
  name: string;
  title: string;
  since: string | null;
  ticket: string | null;
  ticket_subject: string | null;
}

export interface SuggestedCustomer {
  name: string;
  customer_name: string;
  // why the instance thinks of them; absent for one that was searched
  reason?: "contact" | "email" | "phone" | "name" | "domain";
  // the sender's address leads to them alone
  sure?: boolean;
}

export interface Sender {
  name: string | null;
  email: string | null;
  // the number of their message, while the ticket has no customer
  phone?: string | null;
}

// whoever wrote the ticket, as a contact of the customer chosen for it
export type SenderContact = Record<"name" | "email" | "phone", string>;

export interface WorkState {
  ticket: string;
  subject: string;
  customer: string | null;
  customer_name: string | null;
  // who wrote the ticket, and whose it may be, the surest first
  sender?: Sender;
  suggested_customers: SuggestedCustomer[];
  // the ticket has no customer yet, and this agent may add a contact to the one that is chosen
  may_add_contact?: boolean;
  activities: Activity[];
  current: string | null;
  // its hours have nowhere to go yet: « Note time » opens an activity first
  asks_for_activity: boolean;
  may_create: boolean;
  why_not: string | null;
  may_log: boolean;
  why_not_log: string | null;
  open_projects: OpenProject[];
  // what comes in for a repair has its own project, chosen with its appointment
  repairs: boolean;
  pack: Pack | null;
}

export interface Question {
  activity: string;
  title: string;
  what: "clock" | "appointment" | "tasks";
  who?: string[];
  when?: string;
  count?: number;
}

type WindowName = "activity" | "time" | "link" | "team" | "closing";

const works = reactive<Record<string, WorkState>>({});
export const workWindow = reactive<{
  name: WindowName | null;
  // « Note time » pressed on a ticket without an activity: the activity first, then the time
  then: WindowName | null;
  closing: { status: string; ask: Question[] } | null;
}>({ name: null, then: null, closing: null });

// the ticket whose page is on the screen, said by its windows (WorkWindows.vue)
export const onScreen = ref<string | null>(null);

// the answer « Tell the customer » wrote, for the reply box to take once
export const draftedReply = ref<{ ticket: string; html: string } | null>(null);

export const workOf = (ticket: string): WorkState | undefined => works[ticket];

export const currentOf = (work: WorkState | undefined): Activity | undefined =>
  work?.activities.find((a) => a.name === work.current) || work?.activities[0];

export const isOver = (activity: Activity | undefined): boolean =>
  !!activity && !["Planned", "In Progress"].includes(activity.status);

export async function loadWork(ticket: string): Promise<void> {
  try {
    const answer = await call<WorkState | null>(
      M + "state",
      { ticket },
      // a site without the activities, or somebody who is no agent: no block, and nothing to say about it
      { onError: () => {} }
    );
    if (answer) works[ticket] = answer;
  } catch {
    delete works[ticket];
  }
}

/** The projects and the prepaid hours of a customer being chosen for a ticket that has none. Nothing is kept. */
export const lookAt = (ticket: string, customer: string) =>
  ask<WorkState>("state", { ticket, customer });

export const customersFor = (query: string) =>
  call<SuggestedCustomer[]>(
    "neoffice_activity.desktop_support.desktop_support_customers",
    { query }
  ).catch(() => []);

/** The sender is among this customer's contacts already, or their address is noted there. */
export const hasTheSender = (work: WorkState, customer: string) =>
  work.suggested_customers.some(
    ({ name, reason }) =>
      name === customer && (reason === "contact" || reason === "email")
  );

export function whySuggested(found: SuggestedCustomer | null): string {
  const why = {
    contact: __("The customer of the ticket's contact"),
    email: __("This customer has the sender's address"),
    phone: __("This customer has the number of the message"),
    name: __("This customer has somebody of that name"),
    domain: __("An address of the same company"),
  };
  return (found?.reason && why[found.reason]) || "";
}

/** Tickets closed from their list: nobody is asked there, so what stays open is said once they are closed. */
export async function tellLeftOpen(tickets: string[]): Promise<void> {
  const open = await call<{ ticket: string; title: string }[]>(
    M + "left_open",
    { tickets: JSON.stringify(tickets) }
  ).catch(() => []);
  if (!open?.length) return;
  const shown = open.slice(0, 3).map((a) => `#${a.ticket} ${a.title}`);
  if (open.length > shown.length) shown.push(`+${open.length - shown.length}`);
  toast.warning(__("Activities still open: {0}", shown.join(", ")));
}

/** What a window wrote changed the ticket too: its customer, its status, a line of its thread. */
export function keepWork(work: WorkState): void {
  works[work.ticket] = work;
  reloadTicket(work.ticket);
  reloadTicketFeed(work.ticket);
}

/** A call of the windows: what the server refuses is said in its own words, and the window stays as it was filled in. */
export async function ask<T>(
  method: string,
  args: Record<string, unknown>
): Promise<T | null> {
  try {
    return await call<T>(M + method, args);
  } catch (error: any) {
    toast.error(plain(error?.messages?.join(" ") || error?.message));
    return null;
  }
}

function plain(html: string | undefined): string {
  const doc = new DOMParser().parseFromString(html || "", "text/html");
  return doc.body.textContent || __("Something went wrong. Please try again.");
}

export function openWindow(name: WindowName, then: WindowName | null = null) {
  workWindow.then = then;
  workWindow.name = name;
}

export function closeWindow() {
  workWindow.name = workWindow.then = workWindow.closing = null;
}

/** An appointment is chosen in the activities' own window: people, equipment and clashes are there. What it is opened with
 * goes by the tab's own memory, never in the address: it holds the customer's name and what he wrote. */
export function goToTheDoor(door: { url: string }) {
  sessionStorage.setItem(DOOR, JSON.stringify(door));
  window.location.assign(door.url);
}

/** A ticket goes into a closed state: what would end with it is asked about first, when there is something to ask. The
 * answer takes a moment, and the page may show another ticket by then: `write` writes the ticket it was made for, and a
 * question never opens over another one. */
export async function askBeforeClosing(
  ticket: string,
  status: string,
  from: string | undefined,
  write: () => void
): Promise<void> {
  const { getStatus } = useTicketStatusStore();
  const closes = (name?: string) =>
    !!name && getStatus(name)?.category === "Resolved";
  const work = works[ticket];
  if (!work?.activities.length || !closes(status) || closes(from)) {
    return write();
  }
  const answer = await call<{ ask: Question[] }>(M + "closing", {
    ticket,
  }).catch(() => null);
  if (!answer?.ask.length) return write();
  if (onScreen.value !== ticket) {
    toast.info(
      __("Ticket #{0} is not closed: its activity is not finished.", ticket)
    );
    return;
  }
  workWindow.closing = { status, ask: answer.ask };
  openWindow("closing");
}

/** The answer written from where the activity stands goes into the reply box: read again and sent by somebody. */
export async function tellTheCustomer(ticket: string, activity: string) {
  const answer = await ask<{ text: string }>("reply_draft", {
    ticket,
    activity,
  });
  if (!answer) return;
  const holder = document.createElement("div");
  for (const line of answer.text.split("\n").filter((said) => said.trim())) {
    const p = document.createElement("p");
    p.textContent = line;
    holder.append(p);
  }
  draftedReply.value = { ticket, html: holder.innerHTML };
}

// ---- words

const language = () => document.documentElement.lang || navigator.language;

export function hoursText(hours: number | null | undefined): string {
  const minutes = Math.round((hours || 0) * 60);
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  if (!h) return `${m} min`;
  return m ? `${h} h ${String(m).padStart(2, "0")}` : `${h} h`;
}

/** « today 14:00 », « tomorrow », « Mon 28 Dec »: `day` is YYYY-MM-DD, `time` HH:MM. */
export function dayText(day: string | null, time?: string | null): string {
  if (!day) return "";
  const [year, month, date] = day.slice(0, 10).split("-").map(Number);
  const at = new Date(year, month - 1, date);
  const now = new Date();
  const away = Math.round(
    (at.getTime() -
      new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()) /
      86400000
  );
  const said =
    Math.abs(away) <= 1
      ? new Intl.RelativeTimeFormat(language(), { numeric: "auto" }).format(
          away,
          "day"
        )
      : new Intl.DateTimeFormat(language(), {
          weekday: "short",
          day: "numeric",
          month: "short",
          ...(year === now.getFullYear() ? {} : { year: "numeric" }),
        }).format(at);
  return time ? `${said} ${time}` : said;
}

export const isoDay = (at = new Date()): string =>
  [at.getFullYear(), at.getMonth() + 1, at.getDate()]
    .map((n) => String(n).padStart(2, "0"))
    .join("-");
