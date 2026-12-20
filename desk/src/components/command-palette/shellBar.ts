//// Neoffice — added file (no upstream equivalent): this page's side of nora's door to the desk's answering bar (nora_shell_bar.js).
//// The shell's search field opens that bar (`NeoCockpit.openSearchBar`, which asks nora for it), and the palette answers when it
//// does not open: a customer has no bar, a load failed, or the cockpit bundle is older. The group « In Helpdesk » is offered to
//// the door once it is on the page, whoever loaded it.
interface ShellBar {
  register: (provider: unknown) => void;
}

declare global {
  interface Window {
    nora?: { shell_bar?: ShellBar };
    NeoCockpit?: { openSearchBar?: () => Promise<boolean> };
  }
}

const READY_EVENT = "nora-shell-bar-ready";

/** `callback(bar)` runs once the door is on the page (now, or when it says it is ready). */
export function whenShellBar(callback: (bar: ShellBar) => void): void {
  const bar = window.nora?.shell_bar;
  if (bar) return callback(bar);
  document.addEventListener(
    READY_EVENT,
    () => {
      const ready = window.nora?.shell_bar;
      if (ready) callback(ready);
    },
    { once: true }
  );
}

/** The bar first; `fallback` (the app's own palette) when it does not open. */
export function openSearchBar(fallback: () => void): void {
  const open = window.NeoCockpit?.openSearchBar;
  if (!open) return fallback();
  open().then((opened) => {
    if (!opened) fallback();
  }, fallback);
}
