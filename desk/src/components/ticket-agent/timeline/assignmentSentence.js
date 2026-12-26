//// Neoffice — added file (no upstream equivalent). A row that says who gave the ticket to whom is stored as a sentence, in the
//// words of whoever gave it ("Ann gave Bob this task: Assignment for HD Ticket 12"), and upstream shows it as it is stored: a
//// French agent read English. The stored row is not touched. No import here, so that the server test runs it as the screen does.

// The sentences as the code names them, which is what an English account stores: neoffice_theme/tasks/record.py, then frappe's
// own todo.py. {0} and {1} are people; what follows a colon is the title of the task.
const SENTENCES = {
  assigned: [
    "{0} gave {1} this task: {2}",
    "{0} takes care of: {1}",
    "{0} self assigned this task: {1}",
    "{0} assigned {1}: {2}",
  ],
  assignment_completed: [
    "{0} has done: {1}",
    "{0} called off: {1}",
    "{0} removed their assignment.",
    "Assignment of {0} removed by {1}",
  ],
};
// the title frappe gives a task that has none (assign_to.py)
const TITLE = "Assignment for {0} {1}";
const A_TITLE = /^Assignment for (.+) (\S+)$/;

/** The words that stand in the places of a sentence, or null when the text is another one. */
function read(sentence, text) {
  const pattern = sentence
    .split(/(\{\d\})/)
    .map((part, i, parts) => {
      if (!/^\{\d\}$/.test(part)) return part.replace(/[.]/g, "\\.");
      // no colon in a name, so that a title which quotes another sentence is not taken for one
      return parts[i - 1].endsWith(": ") ? "([\\s\\S]+)" : "([^:\\n]+?)";
    })
    .join("");
  return text.match(new RegExp(`^${pattern}$`))?.slice(1) ?? null;
}

/** The sentence in the reader's words, and the people it names, for the feed to show in bold. `translate` is the `__` of the
 * app. A sentence stored in another language than English is shown as it is stored, and names nobody. */
export function assignmentSentence(text, subtype, translate) {
  for (const sentence of SENTENCES[subtype] ?? []) {
    const words = read(sentence, text);
    if (!words) continue;
    const people = [...words];
    if (sentence.includes(": {")) {
      const named = people.pop().match(A_TITLE);
      if (named) words[people.length] = translate(TITLE, named.slice(1));
    }
    return { text: translate(sentence, words), people };
  }
  return { text, people: [] };
}
