import {
  CleanStyles,
  ComponentUtils,
  DismissSuggestionsOnOutsideClick,
  HandleExcelPaste,
  PreserveWhitespace,
} from "@helpdesk/shared/tiptap";
import {
  AlignCenter,
  AlignLeft,
  AlignRight,
  Blockquote,
  Bold,
  BulletList,
  FontColor,
  FontHighlight,
  HeadingGroup,
  HorizontalRule,
  InlineCode,
  InsertImage,
  InsertLink,
  InsertTable,
  InsertVideo,
  Italic,
  OrderedList,
  Paragraph,
  RichTextKit,
  Separator,
  Strike,
  //// Neoffice — renamed: it is exported below with its names translated
  commentToolbar as frappeUiCommentToolbar,
  type CommandMenuItem,
  type MentionSuggestionItem,
  type MenuItem,
} from "frappe-ui/editor";
import type { MaybeRefOrGetter } from "vue";
//// Neoffice — added: __() import for the wraps below
import { __ } from "@/translation";
//// Neoffice — frappe-ui names its buttons in English for every reader: named() gives their tooltips in the reader's words
import { readersToolbar } from "@framework/ui/components/Composer/toolbar/readersToolbar.js";

const named = (items: MenuItem[]): MenuItem[] => readersToolbar(items, __);

/** Helpdesk's additions on top of the kit, shared by every editor and composer. */
export const helpdeskExtensions = [
  ComponentUtils,
  HandleExcelPaste,
  CleanStyles,
  DismissSuggestionsOnOutsideClick,
  PreserveWhitespace,
];

/**
 * Build the extension list for a Helpdesk rich-text editor.
 *
 * Mentions are passed as a reactive getter so the `@` list stays in sync as
 * agents load (the v0 `:mentions` snapshot prop is what broke suggestions).
 */
export function buildEditorExtensions(
  options: {
    mentions?: MaybeRefOrGetter<MentionSuggestionItem[]>;
    extra?: unknown[];
  } = {}
) {
  const kit = RichTextKit.configure({
    heading: { levels: [2, 3, 4, 5, 6] },
    // rc.1 ships the table-of-contents node off; helpdesk editors had it.
    toc: {},
    ...(options.mentions ? { mention: { items: options.mentions } } : {}),
  });
  return [kit, ...helpdeskExtensions, ...(options.extra ?? [])];
}

/** Clear-formatting toolbar button (ports the v0 `ClearFormattingUtility`). */
export const ClearFormatting: CommandMenuItem = {
  //// Neoffice — wrapped in __(): upstream showed this string in English on every non-English site
  //// (a getter: this object is built at import time, before the catalogue has arrived).
  get label() {
    return __("Clear formatting");
  },
  icon: "lucide-brush-cleaning",
  action: (editor) =>
    editor.chain().focus().unsetAllMarks().clearNodes().cleanStyles().run(),
};

/** Code block button; frappe-ui ships the node but no toolbar item for it. */
export const InsertCodeBlock: CommandMenuItem = {
  //// Neoffice — wrapped in __(): upstream showed this string in English on every non-English site
  //// (a getter: this object is built at import time, before the catalogue has arrived).
  get label() {
    return __("Code block");
  },
  icon: "lucide-square-code",
  isActive: (editor) => editor.isActive("codeBlock"),
  action: (editor) => editor.chain().focus().toggleCodeBlock().run(),
};

/** Full toolbar mirroring the v0 `textEditorMenuButtons`. */
//// Neoffice — named(): the tooltips are in the reader's language
export const fullToolbar: MenuItem[] = named([
  HeadingGroup,
  Separator,
  Bold,
  Italic,
  Strike,
  FontColor,
  FontHighlight,
  Separator,
  AlignLeft,
  AlignCenter,
  AlignRight,
  Separator,
  BulletList,
  OrderedList,
  Blockquote,
  InlineCode,
  InsertCodeBlock,
  Separator,
  InsertLink,
  InsertImage,
  InsertVideo,
  InsertTable,
  HorizontalRule,
  Separator,
  ClearFormatting,
]); //// Neoffice — closes named()

/**
 * Curated toolbar for the new-ticket / base editor (ports the v0 `fixedMenu`).
 * Kept compact so the toolbar + Discard/Submit fit on one row.
 */
//// Neoffice — named(): the tooltips are in the reader's language
export const ticketToolbar: MenuItem[] = named([
  Paragraph,
  HeadingGroup,
  Separator,
  Bold,
  Italic,
  Separator,
  BulletList,
  OrderedList,
  Separator,
  InsertImage,
  InsertVideo,
  InsertLink,
  Blockquote,
  InlineCode,
  ClearFormatting,
]); //// Neoffice — closes named()

/** Compact bubble/inline toolbar for comment display + inline editing. */
//// Neoffice — upstream exports it as frappe-ui wrote it, in English
export const commentToolbar: MenuItem[] = named(frappeUiCommentToolbar);
