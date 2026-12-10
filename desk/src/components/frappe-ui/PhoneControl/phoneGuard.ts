//// Neoffice — added file (no upstream equivalent). The windows that save a phone number (NewContactDialog, NewCustomerDialog,
//// EditContactDialog) ask here, once, whether every phone field on the page holds a number the design system's phone field accepts.
//// Upstream's PhoneControl accepted any text; the theme's field refuses a number that is not one (one red line under the field), and a
//// window must not save what the field refuses. Each mounted PhoneControl registers itself; a window calls
//// phoneNumbersAreAcceptable() at the top of its save and stops when it answers false. The first refused field takes the focus.

export interface PhoneFieldHandle {
  // Judges the number as the person left it and says it out loud under the field; true when it may be saved.
  check: () => boolean;
  focus: () => void;
}

const fields = new Set<PhoneFieldHandle>();

export function registerPhoneField(field: PhoneFieldHandle): () => void {
  fields.add(field);
  return () => {
    fields.delete(field);
  };
}

export function phoneNumbersAreAcceptable(): boolean {
  let firstRefused: PhoneFieldHandle | null = null;
  // Every field is judged (each says its own refusal), not only the first that fails.
  for (const field of fields) {
    if (!field.check() && !firstRefused) firstRefused = field;
  }
  firstRefused?.focus();
  return firstRefused === null;
}
