//// Neoffice — added file (no upstream equivalent)
// dayjs writes "5 minutes ago" and "Fri, Dec 25" until a locale is chosen, and neither Helpdesk nor the framework's
// ui package chooses one: a French agent read English on every row of a ticket. Set once, on the build of dayjs that
// frappe-ui formats with (`dayjs/esm`), it holds for every date of the app and of the ui package.
// To remove the day upstream sets the locale itself.
import { dayjs } from "frappe-ui";
import "dayjs/esm/locale/de";
import "dayjs/esm/locale/fr";
import "dayjs/esm/locale/it";
import { shortDates } from "./shortDates.js";

const LOCALES = ["de", "fr", "it"];

export function setDateLocale(language?: string) {
  const locale = (language ?? "").split("-")[0].toLowerCase();
  if (!LOCALES.includes(locale)) return;
  dayjs.locale(locale);
  // The week still starts on Sunday, as it does without a locale: no column of a calendar moves. (The letters above the
  // columns are read off the days since our patch of frappe-ui, desk/patches; upstream writes S M T W T F S in any case.)
  dayjs.updateLocale(locale, { weekStart: 0 });
}

// "26 déc. 04:43" for a French reader, "Dec 26, 4:43 am" for an English one.
export function readersShortDates() {
  return shortDates(dayjs.Ls[dayjs.locale()]?.formats);
}
