//// Neoffice — added file (no upstream equivalent). The rail of a ticket's Analytics tab writes "Dec 26, 4:43 am" in every
//// language, and dayjs has no token for a day without its year. No import here, so that the server test runs it as the
//// browser does.

const MONTH_FIRST = {
  day: "MMM D",
  dayAndYear: "MMM D, YYYY",
  time: "h:mm a",
  comma: ", ",
  aDay: /^(\w{3} \d{1,2})(?:, (\d{4}))?$/,
  aMoment: /^(.*?)(\w{3} \d{1,2})(?:, (\d{4}))?, (.+)$/,
};

/** How a short date is written in the order of a language, and how it is found back in a label ("due 28 Dec 18:00").
 * `formats` are the ones of the dayjs locale. Month first is English, word for word what upstream writes. */
export function shortDates(formats) {
  if (!formats?.LL?.startsWith("D")) return MONTH_FIRST;
  const dayAndYear = formats.LL.replace("MMMM", "MMM");
  return {
    day: dayAndYear.replace(/ YYYY$/, ""),
    dayAndYear,
    time: formats.LT,
    comma: " ",
    aDay: /^(\d{1,2}\.? \S+)(?: (\d{4}))?$/,
    aMoment: /^(.*?)(\d{1,2}\.? \S+)(?: (\d{4}))? (\d{2}:\d{2})$/,
  };
}
