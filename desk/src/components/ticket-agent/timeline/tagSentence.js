//// Neoffice — added file (no upstream equivalent). A row of tags is stored in English ("added tags a, b & removed tag c",
//// tags.py) and reaches the feed behind the name of its author: "Jane Doe added tags a, b & removed tag c". Upstream shows
//// it as it is. Alone in a file without an import, so that the server test runs it as the screen does.

/** The sentence with its verbs in the reader's words. A verb comes first, after the author, or after " & ": the name of a
 * tag may hold any word, so nothing else is touched. `verbs` maps each English verb to the one to show. */
export function tagSentence(text, author, verbs) {
  const start = author && text.startsWith(`${author} `) ? author.length + 1 : 0;
  return (
    text.slice(0, start) +
    text
      .slice(start)
      .replace(
        /(^| & )((?:added|removed) tags?)(?= )/g,
        (_match, lead, verb) => lead + (verbs[verb] || verb)
      )
  );
}
