//// Neoffice — added file (no upstream equivalent): an hour and a duration as people type them.

/** Minutes since midnight of « 10:15 », « 10h15 », « 1015 », « 9 »; null when it is no hour. */
export function readClock(text: string): number | null {
  const words = text.trim().toLowerCase().replace(/\s/g, "");
  const parts =
    words.match(/^(\d{1,2})[:h.](\d{0,2})$/) ||
    words.match(/^(\d{1,2})(\d{2})$/) ||
    words.match(/^(\d{1,2})$/);
  if (!parts) return null;
  const hour = Number(parts[1]);
  const minute = Number(parts[2] || 0);
  return hour < 24 && minute < 60 ? hour * 60 + minute : null;
}

/** Minutes of « 1 h 45 », « 1:45 », « 1.75 », « 1,5 h », « 45 min », « 90 »: a whole number above 12 is minutes. */
export function readLength(text: string): number | null {
  const words = text.trim().toLowerCase().replace(/\s/g, "").replace(",", ".");
  let parts = words.match(/^(\d{1,2})[:h](\d{1,2})(?:min|m)?$/);
  if (parts) return Number(parts[1]) * 60 + Number(parts[2]);
  parts = words.match(/^(\d+)(?:min|m)$/);
  if (parts) return Number(parts[1]);
  parts = words.match(/^(\d+(?:\.\d+)?)(h?)$/);
  if (!parts) return null;
  const said = Number(parts[1]);
  if (!parts[2] && Number.isInteger(said) && said > 12) return said;
  return Math.round(said * 60);
}

export const clockText = (minutes: number): string =>
  `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(
    minutes % 60
  ).padStart(2, "0")}`;
