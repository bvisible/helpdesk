# Neoffice fork markers

Map of everything this fork changes relative to its upstream parent, so that the next
upstream merge can tell OUR intent from theirs. `grep -rn "////"` gives the complete
picture for every file that can carry a comment; this file carries what cannot
(JSON, binaries, build artifacts, submodule pointers, whitespace-only drift).

## helpdesk

**Fork**: `bvisible/helpdesk`, branch `version-15`
**Upstream**: `frappe/helpdesk`, branch **`version-15`** since 2026-11-13: the line upstream maintains for
frappe 15 (tags `v15.x`). `develop` needs frappe 17; `main` / `main-hotfix` (v1.x) still accept frappe 15
but nothing promises they will. `legacy` is the archived v0 line.

| Contract | Rule | Pattern | Why |
| --- | --- | --- | --- |
| `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.json` | present | `"role": "Desk User"` | 2026-11-08 and 11-13: an employee who is no agent opens a ticket (level 0) and reads it like a requester (level 7) |
| `helpdesk/helpdesk/doctype/hd_ticket/customer_edit_controller.py` | present | `if self\.flags\.ignore_permissions:` | 2026-11-13: a server-side insert keeps its requester (a website message made into a ticket by an employee) |
| `helpdesk/patches.txt` | present | `^helpdesk\.patches\.staff_read_the_protected_ticket_levels$` | 2026-11-13: Agent, Agent Manager, Admin and Desk User read the ticket's levels 7 and 8 where a custom set shadows the JSON |
| `desk/src/translation.ts` | present | `export const translationsReady` | 2026-12-11: the app mounts once the French catalogue is in (`main.js`); without it a fresh browser paints its first screen in English |
| `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.py` | present | `reply_to=sender_id` | 2026-12-11: the feedback mail leaves from the support mailbox the ticket came from; upstream sends with no sender and the customer's answer lands in an unpolled mailbox |
| `desk/src/components/NeoCockpitHDSidebar.vue` | present | `openSearchBar\(openPalette\)` | 2026-12-20: the shell's search field opens the desk's answering bar first (group « In Helpdesk », `command-palette/shellGroup.ts`: the tickets the server's search finds and the palette's two rows under them) and the palette answers when the bar does not open; a merge that brings back `openPalette()` alone takes the bar away from the field. ⌘K is still the palette's. The PO carries one entry of ours, « In Helpdesk » (`fr.po`, `main.pot`). |
| `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.py` | present | `_is_address_of_several_customers` | 2026-12-26: a contact is known by any of their addresses, and an address two customers share gives the ticket to neither; upstream takes the first contact whose main address it is |
| `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.py` | present | `flags\.nobody_to_ask` | 2026-12-27: a ticket made of what somebody wrote elsewhere (a message of the website, a conversation with the shop's assistant) is made with no customer when the contact has several, for the agent to choose; upstream refuses it, and the request was lost. Set by neoffice_theme `website_messages.py` and webshop `assistant/escalation.py` |
| `desk/src/components/ticket-agent/BulkEditModal.vue` | present | `tellLeftOpen` | 2026-12-25: tickets closed from their list, where nobody is asked: the activities that stay open are said (`neoffice_activity.ticket_work.left_open`) |
| `desk/src/components/ticket-agent/TicketDetailsTab.vue` | present | `<TicketWork />` | 2026-12-25: the activity behind the ticket, its hours and what is done from here (`ticket-agent/work/`, the rules are `neoffice_activity.ticket_work`) |
| `desk/src/pages/ticket/TicketAgent.vue` | present | `<WorkWindows :ticket-id` | 2026-12-25: the windows of that block; without them its buttons open nothing |
| `desk/src/pages/ticket/MobileTicketAgent.vue` | present | `<WorkWindows :ticket-id` | 2026-12-25: the same on a phone |
| `desk/src/components/ticket-agent/TicketHeader.vue` | present | `askBeforeClosing\(` | 2026-12-25: a ticket whose activity still runs (a clock, an appointment, tasks) asks before it closes, from the head… |
| `desk/src/components/command-palette/ticketCommands.ts` | present | `askBeforeClosing\(` | …and from the palette; a new way to write a ticket's status asks too |
| `desk/src/components/communication-area/CommunicationArea.vue` | present | `draftedReply` | 2026-12-25: « Tell the customer » opens the reply box on the drafted answer; whoever reads it sends it |

### Upstream merge of 2026-12-25 on `version-16` — `v16.4.0` (upstream `version-16`)

**Merged**: `upstream/version-16` at `251c77ee4` (tag `v16.4.0`), 159 commits on top of `937f42f45` (v16.3.0). 20
conflicted files. `version-16-hotfix` is one commit ahead (`6fd9ed58c`, the token of upstream's own release workflow). Our
`version-16` follows upstream's `version-16`; what only Frappe 16 has is decided here, the rest is carried from `version-15`.

What upstream changed that matters to us:

- **Breaking: `HD Ticket.via_customer_portal` (a check) is gone, `source` (« Email », « Portal ») replaces it** (`0a3225e7a`).
  Patch `set_ticket_source` fills it and rewrites the saved views, SLA and assignment conditions. A `frappe.get_doc` that still
  passes the old key is ignored without a word: the ticket is then an « Email » one, and its author gets an acknowledgement
  and a feedback mail. Our other apps write both keys (neoffice_theme, webshop), or read whichever field exists.
- The composer is a floating window (`components/communication-area/`): `CommunicationArea.vue`, `EmailEditor.vue` and
  `CommentTextEditor.vue` of the parent folder are deleted.
- Spam and suspended mail have a view of their own; a contact can be blocked from its page.
- WhatsApp through the `frappe/whatsapp` app. **We do not install that app**: our WhatsApp goes through the hub. Without it the
  code is inert (`is_whatsapp_installed()`), the build still compiles its screens from a pinned release of its source.
- The command palette is drawn with frappe-ui's own (`HDCommandPalette.vue`), the getting-started checklist is removed, the
  notices of the sidebar are a stack, and a Frappe Cloud trial has a card and a feedback form. The card needs
  `is_cloud_settings_enabled()` and upstream's `Sidebar.vue`: neither exists on our sites.
- Guest methods accept named HTTP methods only, and say so when they have no rate limit.

Decisions taken in this merge:

- **Nora's « Suggest a reply » is put back in the new composer** (next to « Saved replies »), with Nora's own glyph, served
  by the nora app. The draft goes above the signature, and never over what the agent typed without asking. Contract below.
- **Two hooks of upstream are not registered**, because Frappe keeps ONE method per hook, the last installed app's:
  `get_website_user_home_page` (it hid neoffice_theme's, and a customer without a desk was sent to `/login` in a loop) and the
  override of `frappe.core.doctype.communication.email.make` (it hid neoffice_theme's, which says why outgoing mail is switched
  off; upstream's only guards a WhatsApp ticket). Contracts below, test `test_the_sites_own_hooks_stay.py`.
- `NeoCockpitHDSidebar.vue`: `HDCommandPalette`, and what upstream's `Sidebar.vue` does on arrival from the sign-in page of a
  mail provider (`?email_oauth` opens the settings on the mailboxes).
- `AgentRoot.vue`: our switch-off of the getting-started checklist is gone, the checklist no longer exists.
- `hd_ticket.py`: `customer_not_allowed_fields` is upstream's (`source`); our automatic-sender rule is one more reason of
  upstream's `muted`. `api/dashboard.py`: the channel of a ticket is translated from the options of `source`.
- `hooks/user_invitation.py`: upstream looks a contact up by the user's e-mail; our creation of the missing contact stays.
- `overrides/test_email_account.py`: upstream's version, which covers what our copy covered.

| Contract | Rule | Pattern | Why |
| --- | --- | --- | --- |
| `desk/src/components/communication-area/CommunicationArea.vue` | present | `<NeoSuggestReplyDialog` | 2026-12-25: Nora's « Suggest a reply » lives in upstream's composer; a rewrite of the composer takes it away without a conflict |
| `helpdesk/hooks.py` | absent | `^get_website_user_home_page` | 2026-12-25: one method answers for the whole site, and it is neoffice_theme's (neoffice-maintenance#2122) |
| `helpdesk/hooks.py` | absent | `"frappe\.core\.doctype\.communication\.email\.make"` | 2026-12-25: one override wins, and it is neoffice_theme's; to put back the day the whatsapp app is installed |
| `desk/src/components/NeoCockpitHDSidebar.vue` | present | `route\.query\.email_oauth` | 2026-12-25: the return from a mail provider opens the mailboxes; upstream does it in the Sidebar.vue the cockpit replaces |
| `helpdesk/api/suspended_email.py` | present | `emails = get_helpdesk_inboxes\(\) and frappe\.get_all` | 2026-12-25: without an inbox, "Mark as spam" deleted a portal ticket and held its message nowhere; to drop once upstream refuses it itself (`helpdesk/tests/test_spam_needs_an_inbox.py`) |
| `helpdesk/hooks.py` | absent | `"source": r?"/helpdesk/my-tickets` | 2026-12-25: the customer's one support page is /my-requests (neoffice_theme); a redirect to upstream's /help portal is read before the theme's page |
| `helpdesk/utils.py` | present | `CUSTOMER_PORTAL_ROOT = "/helpdesk"` | 2026-12-25: the same decision for the links the ticket e-mails and the invitations carry |

### Upstream merge of 2026-12-25 — `v15.3.1` (upstream `version-15`)

**Merged**: `upstream/version-15` at `4d85375e4` (tag `v15.3.1`), 36 commits on top of `v15.3.0`. 3 conflicted files.
`version-15-hotfix` is one commit ahead (`af5e088e7`, the token of upstream's own release workflow): nothing to take.

What upstream changed that matters to us:

- A saved reply is rendered in a bare Jinja sandbox: the ticket's and the agent's fields only, no `frappe` object. A
  saved reply that called a method of the site now shows an error instead of its result.
- `show_outside_hours_banner` asks whether the caller may read the ticket; the export of tickets is a POST.
- An attachment of a reply keeps its own name; an encoded mail attached to a bounce is decoded before it is read.
- The assignment rule of a team is disabled while the team has no agent, and kept when its deletion is refused.
- The custom field `Tag-color` is not created where Frappe's own Tag has a `color` (Frappe 16).

Decisions taken in this merge:

- `TicketMergeModal.vue`: upstream's rewritten window; only the title of the dialog keeps our `__()`.
- `overrides/email_account.py`: both imports (`automatic_sender` is ours, `ENCODINGS` theirs).
- `main.pot`: merged entry by entry (`po_merge3.py`: 1 840 upstream, 359 ours only).
- `NeoCockpitHDSidebar.vue`: the shortcuts window is mounted, like the settings window: the palette's « Keyboard
  shortcuts » opened nothing, because that window lives in the `Sidebar.vue` the cockpit replaces.

### Upstream merge of 2026-12-11 — `v15.3.0` (upstream `version-15`)

**Merged**: `upstream/version-15` at `c7ea71d7e` (tag `v15.3.0`), 79 commits on top of `v15.1.0`. 15 conflicted
files. The front is rebuilt by `build-frontend` from the merged sources (the compiled files are not part of the
resolution).

What upstream changed that matters to us:

- v15.2.0: `split_ticket` asks the agent role only (the same rule as the other ticket actions); a new `hd_agent`
  cron resets expired availability every 5 minutes; `sanitize_welcome_ticket_description` (patch) cleans the
  description of the welcome ticket.
- A `shared/` workspace: the translation catalogue (a reactive ref now), the filter components, `Icon`,
  `ShortcutKey`, `ChangePasswordModal`, `device`, `shortcuts` and the invite helpers moved there, six of them under a
  new path (a renamed file takes our edits with it).

Decisions taken in this merge:

- **Absorbed by upstream, our marker dropped**: the `__()` wraps of `EmptyState.vue` (one msgid now),
  `TicketActivityPanel.vue` (tab labels), `useSLA.ts` (the SLA texts, array form), `Article.vue` (the publish toasts),
  `utils.ts` (`ConfirmDelete`, `getErrorMessage`, `handleInviteUserSuccess`, now in `shared/src/utils.ts`),
  `api/doc.py` (`_("ID")`), `ChangePasswordModal.vue` and `FilterTrigger.vue` (both moved to `shared/src`; ours
  is deleted), and the backport of upstream `ac9822c88` (a reply that names nobody goes to the customer).
- `desk/src/translation.ts`: upstream's catalogue is a reactive ref, so a label computed before the fetch re-runs
  by itself. Our `translationsVersion` (read by `NeoCockpitHDSidebar.vue`) and `translationsReady` (the app mounts
  once the catalogue is in, `main.js`) stay, built on that ref. Contract below.
- `TicketAgent.vue`: upstream's named socket handlers; our translated "User {0} updated {1} to {2}" toast goes
  into `onTicketUpdate`.
- `hd_ticket.py` (feedback mail): upstream's `in_reply_to` variable, our `sender` and `reply_to`. Contract below.
- `patches.txt`: our `staff_read_the_protected_ticket_levels`, then upstream's `sanitize_welcome_ticket_description`.
- `.gitignore`: our un-ignore of `helpdesk/public/desk` stays; upstream's `helpdesk/public/app_builds` is added.
- `.github/workflows/build-frontend.yml` also builds the help center (`studio/`, served at `/help`) and commits `helpdesk/public/app_builds`: upstream leaves it to `bench build` on each instance, which ours never run for this app. The page carries Frappe's own renderer: after a merge of Frappe 16 that touches `studio/` or `ui/`, run the workflow once on `version-16`.
- `main.pot`: merged entry by entry (`po_merge3.py`: 1 625 upstream, 542 ours only).

### Upstream merge of 2026-11-13 — `v15.1.0` (upstream `version-15`)

**Merged**: `upstream/version-15` at `a1858964f` (tag `v15.1.0`), 109 commits on top of `v1.31.0`
(`7d7e394e7`, the merge-base: upstream's `version-15` was cut from `main` after v1.31.0). It carries
v1.31.1, v1.32.0, v15.0.0 and v15.1.0. 11 conflicted files. From now on the fork merges `version-15`.

What upstream changed that matters to us:

- **v1.31.1, the security fix and a break** (`a0db575f2`, backport of #3544): the fields of `HD Ticket` move
  to permission levels 7 (what a customer may read: priority, SLA, due dates, team, contact…) and 8 (agents
  only: internal summary, mailbox, resolution details, feedback key…). A customer could set priority, SLA and
  due dates through the REST API; now a non-agent becomes the requester of what they insert, cannot fill a
  level they cannot write, and cannot change the ticket after raising it (except closing it, rating it, or the
  template fields ticked "Editable after creation"). `hide_from_customer` of a template field becomes
  `visible_to` (patch `backfill_template_field_visible_to`); ticket templates can no longer be renamed. Patch
  `harden_hd_ticket_field_permissions` writes the level rows into a shadowing Custom DocPerm set, but only for
  the roles that read the ticket when it runs, and level 8 only for System Manager, Agent, Agent Manager.
- v1.32.0: `refactor(banners)!` — the sidebar notices come from one API (`api/banners.py`; Frappe Cloud
  trial card, inactive on our sites: our frappe has no Cloud Settings).
- v15.1.0: a lunch break per workday in the SLA hours (the SLA clock stops during it).

Decisions taken in this merge:

- **Permission levels on our instances.** Our four permission patches now run BEFORE upstream's
  `harden_hd_ticket_field_permissions` in `patches.txt` (on an instance that has not run them yet, Agent and
  Desk User would not read the ticket when harden runs, and would get no level row). Then our patch
  `staff_read_the_protected_ticket_levels` gives, wherever the role reads the ticket at level 0 in the custom set:
  Agent and Agent Manager read+write at 7 and 8 (whoever holds the role works the tickets, maintenance#1954);
  `Admin` read at 7 and 8 (the customer's administrator reads everything that is not the platform,
  neoffice_theme `admin_role.py`); `Desk User` read at 7 only (the Helpdesk shows a non-agent only their own
  tickets, and level 8 holds the agents' internal fields). `hd_ticket.json` carries a level-7 read row for
  `Desk User` next to its level-0 row, for a site without a custom set.
- **A server-side insert keeps its requester** (`customer_edit_controller.py`, marked): upstream's
  `apply_ticket_insert_rules` returns early when the insert skips permissions. Without it, an employee who
  is no agent and turns a website message into a ticket (neoffice_theme `website_messages.to_ticket`) became
  its requester. The REST API and the portal's `new` never skip permissions: upstream's protection holds there.
- `api/doc.py`: upstream dropped the redis cache of `get_filterable_fields` (the list follows the caller's
  levels now); our split in two, which kept the cache language-free, is gone; the single function returns
  `translate_labels(res)`.
- `hd_ticket.py`: upstream's `instantly_send_email()` (automatic mails queued unless HD Settings says
  otherwise), our `sender` / `reply_to` kept on the feedback and acknowledgement mails.
- SLA workday files, `TicketCustomerSidebar.vue`, `TicketCustomerTemplateFields.vue`: upstream's code; our
  `__()` wraps kept where upstream still writes English (the day names of the workday picker among them).
- `main.pot`: upstream's, regenerated after the merge.
- Unchanged: our divergence on the customer group rule is in our ERPNext fork (#1748), not here; the
  on-demand `upstream-preview` run of this fork stays red on it by design.

### Upstream merge of 2026-10-24 — `v1.31.0` (upstream `main`, the v15-compatible line)

**Merged**: tag `v1.31.0` (2026-10-14, `frappe >=15.123.1,<17.0.0`), through the pseudo-merge
commit `1d710d6b7` that records `c778f533b` as the base: `main` and `develop` carry the same
changes under different hashes (cherry-picks), so git's natural base (September 2025) gave 338
conflicts; with the explicit base `c778f533b` there were 109 files (87 content, 22 deleted
upstream). From now on the fork merges `main` / `main-hotfix` of upstream, never `develop`
(it requires frappe 17). Upstream also moved the SPA to frappe-ui 1.0.0-rc.1 and to
`@framework/ui` linked from `../../frappe/ui`: the build needs the `ui/` and `frappe/geo/`
folders of OUR frappe fork next to this app (`build-frontend.yml` clones them, sparse).

Decisions taken in this merge:

- **Translation (the bulk of our front diff)**: files whose only change of ours was `__()` took
  upstream's version, then ONE pass wrapped the strings upstream still writes in English
  (357 candidates in 66 files, three agents, each literal checked against the whole SPA before it
  became a label/value pair). `locale/fr.po` is ours plus the new msgids; `main.pot` is regenerated.
- **Customers**: upstream now keeps a customer's contacts in the `contacts` child table of
  `HD Customer` (`HD Customer Member`; roles `HD Customer` / `HD Customer Manager`; patch
  `move_contact_dynamic_link_to_hd_customer`). Our mirror of the ERP Customer
  (`overrides/customer.py`) is kept: `link_contact_to_hd_customer` now adds the Contact as a
  MEMBER (it used to write a Dynamic Link) and `patches/mirror_erpnext_customers.py` backfills
  members. Upstream deleted `overrides/contact.py` (the email-domain guess): the ERP link comes
  first through our `Contact.on_update` hook. Upstream's two-way ERP integration stays OFF.
- **hooks.py**: upstream's `doc_events` and `override_doctype_class` as they are (its Customer
  handlers are now plain `doc_events`, as ours were); ours added: `Customer` second handler,
  `Contact.on_update`, `HD Article` / `Wiki Document` (the KB mirror).
- **Comments**: upstream moved `HD Ticket Comment` / `HD Notification` into the core `Comment` /
  `Notification Log` (patches `migrate_hd_ticket_comment_to_comment`, `migrate_hd_notifications_to_notification_log`);
  the old tables stay, nothing writes them. `hd_ticket_comment.py` took upstream's stub. Consumers
  outside this repo (`nora` bridge, `neoffice_devops` support pre-check) are moved in the same wave.
- `hd_ticket.py`: `TICKET_COUNTER` numbering and the acknowledgement `lang=` kept (upstream still
  draws from the shared empty-prefix series); `get_last_received_communication` kept next to
  upstream's `_last_threadable_communication`.
- `www/helpdesk/index.py` boot: ours (`socketio_port`, `lang`) plus upstream's `default_country`.
- `NeoCockpitHDSidebar.vue`: upstream replaced `command-palette/CP.vue` with `CommandPalette.vue`
  (`openPalette()`); `roots/AgentRoot.vue`: `useOnboarding` now comes from `@framework/ui`.
- `EmailEditor.vue`: rebuilt on upstream's v1.31.0 editor; the NORA button and dialog re-applied
  in its toolbar (same behaviour as before).
- **Found by the first run of the suite and by the first look on the dev instance** (not by the
  merge, which was clean on all of them): `api/doc.py` came out of the three-way merge with the
  cached `_get_filterable_fields` defined twice, one copy calling itself (no conflict, the file
  compiled; the upstream test `test_user_without_read_access_is_refused_even_when_cached` caught it);
  `NeoSuggestReplyDialog.vue` rendered an empty bar on frappe-ui 1.0 (`v-model:open` + `size` +
  `bare` default slot instead of `v-model` + `:options` + `#body`); the SLA texts were English
  template literals (`useSLA.ts`); the list footer, the status column and a click on a status cell
  lost their translation or their key (`ListViewBuilder.vue`, `Tickets.vue`, `SlaStatusList.vue`).
- **Contacts and invitations**: our frappe's `create_contact()` never creates a Contact (a known
  divergence of the fork), so upstream's `after_accept` left an invited user with no contact and no
  membership: `hooks/user_invitation.py` creates the contact itself when none exists.
- **Permissions shadowed by a custom set**: where `Custom DocPerm` rows exist, frappe ignores the
  JSON. Our instances carry such a set, and HD Ticket's had no `Agent` row (agents went through an
  `All` row, which upstream removes from the JSON and frappe's migrate then drops from the custom
  set): patch `keep_agent_roles_on_shadowed_doctypes` copies the standard Agent / Agent Manager rows
  back. Patch `clear_dangling_contact_users` runs before upstream's member migration, which aborts
  the whole migrate on a contact whose user was deleted.
- `package.json`: our `[skip-build]` guard + `build:force`, plus upstream's `test:e2e` scripts;
  `desk/package.json`: our `NODE_OPTIONS` prefixes (JSON cannot carry a marker), plus upstream's
  `postinstall: patch-package`. `.gitignore`: upstream's, our weld repair is spent.
  `pyproject.toml`: upstream's (`requires-python >=3.10` and `frappe >=15.123.1,<17.0.0` are now
  upstream's own values; our lowering is spent).

### Upstream merge of 2026-09-24 — `develop` up to 2026-06-02, and why not further

**Merged**: `upstream/develop` at `c778f533b` ("Merge pull request #3417 from
RitvikSardana/security-new-ticket", 2026-06-02): 1 259 upstream commits on top of the old
BASE below. It carries upstream's security work of that period: the February security PRs
(#2960, #2961, #2966: permission checks on API endpoints, select instead of read, the
`All` role removed from HD Agent), the March authorization / privilege-escalation fix and
its tests (e79107eec, 345c34a6c, 3f23513ca), the May permission guard on whitelisted
methods (cee84c850), and the security-new-ticket PR itself.

**Why the cut is there and not at the tip.** Measured the same day, three walls stand after
2026-06-02, and each one is a project of its own, not a merge:

| From | Upstream change | What it needs from us |
|---|---|---|
| 2026-06-03 (099c78d6c) | frappe-ui 0.1 → **1.0** (beta) | every component of ours (NeoCockpit sidebar, NORA dialog) re-checked against a new major |
| 2026-07-21 (20f65744a) | `desk/package.json` links **`@framework/ui` from `../../frappe/ui`** | a `ui/` package in frappe itself: upstream frappe v15 got it on 2026-08-03 ("feat(ui): backport @framework/ui components"), our frappe fork does not have it (tracker #138) |
| 2026-08-15 (aed32274a) | ticket comments and notifications moved to core `Comment` / `Notification Log` with `Notification Type` records | **frappe v16**: `Notification Type` does not exist in frappe v15. `develop` is the v16 line from here on |

Upstream's v15 line is `main` (1.30.1 on 2026-09-03, `frappe >=15.116.1`). It has the same
first two walls, plus a new customer model (`HD Customer Member`, roles `HD Customer` /
`HD Customer Manager`, a bidirectional ERPNext integration gated by `ERPNext HD Settings`)
that overlaps our one-way `overrides/customer.py` mirror. All 211 Python modules of `main`
import cleanly on our frappe 15.89 (measured on the hub), so the backend is not the
obstacle; the SPA build and the customer/portal model are.

**Next step (done on 2026-10-24, see above)**: move the fork onto `main` (the v15 release line) once the build can resolve
`@framework/ui` (vendor upstream frappe's `ui/` into the build, or land #138), porting our
divergence as a squash onto `main` (measured: 100 conflicted files, 173 hunks). From then on
the fork merges `main` / `main-hotfix`, never `develop`.

Decisions taken in this merge:

- `hd_ticket.py` acknowledgement subject: OUR line kept. Upstream now wraps it in `_()` too,
  but without `lang=`, which re-breaks the language in workers (see below).
- `HD Agent` permissions: upstream's fix taken (the whole `All` row removed), stronger than
  ours (only `select` removed). Our patch `agents_are_not_a_public_directory` stays: it
  cleans the Custom DocPerm rows the JSON cannot reach.
- `www/helpdesk/index.py` boot: upstream's `timezone` and `dir` added next to our
  `socketio_port` and our `lang` (ours has the system-language fallback, upstream's has none).
- `desk/src/telemetry.ts`: upstream's `useTelemetry`, still WITHOUT the sibling-app
  `posthog.js` import (upstream drops it later on its own).
- `desk/vite.config.js`: upstream's async config; our `build` block moved inside it.
- `EmailEditor.vue`: rebuilt from upstream's new editor (signature pre-fill, quoted reply,
  From selector) with our NORA button in upstream's toolbar style. The suggestion now lands
  ABOVE the pre-filled signature, and "append or replace?" is only asked when the agent typed
  something beyond the signature.
- `MobileSidebar.vue`, `layouts/Sidebar.vue`, `Settings/emailConfig.ts`: upstream's versions,
  which now wrap their strings themselves; only the Notifications label was re-wrapped.
- `AssignmentModal.vue`, `ticket-agent/TicketContactTab.vue`: deleted upstream (replaced by
  new components); our changes to them were i18n only, so the deletion is taken.
- Upstream's ERPNext integration defines `HD Customer.erpnext_customer` too: its definition is
  kept (the auto-merge had kept BOTH, and two fields with one fieldname abort the migrate), and
  its `Customer` class override is left out of `override_doctype_class` because
  `neoffice_theme` overrides that class as well (frappe keeps one per doctype, the last app
  installed winning in silence). The class's behaviour runs as `doc_events` instead
  (`integrations/erpnext/customer.py`, block marker), as upstream itself did later in `main`.
- `hd_ticket/api.py`: two `except A, B:` clauses (Python 3.14 syntax, PEP 758) parenthesized;
  the fleet runs Python 3.12, and a local `py_compile` under 3.14 does not see it. Check with
  `python3.12 -m compileall helpdesk` before pushing an upstream merge.
- `test_hd_team.test_weighted_users_synced` skips itself when Assignment Rule has no
  `weighted_users` (frappe 15.89 has no Weighted Distribution rule).
- `helpdesk/locale/fr.po`: our catalogue wins where it has a translation (1 227 entries),
  upstream's Crowdin fills the rest (39); 20 upstream identity translations were dropped
  (an identity translation is a veto in the merged catalogue, see 1b49f5458).

### Base of the divergence

```
BASE = 33785829c10b826e834fb092135625023e00da97
     = "Merge pull request #2951 from aerodeval/fix/posthog-issue"
       Shariq Ansari, 2026-01-28, on upstream/develop
```

Since 2026-09-24 the merge-base with `upstream/develop` is `c778f533b` (2026-06-02): see the
section above.

The branch name lies about the base, as usual: our `version-15` is **not** a fork of an
upstream `version-15` (none exists) — it is `upstream/develop` cut at 2026-01-28 plus our
own commits. Establishing it:

| upstream branch | tip contained in ours? | merge-base with `origin/version-15` | our commits since |
|---|---|---|---|
| `develop` (9b1023c86) | no (2170 commits ahead) | **33785829c1** (2026-01-28) | **32** |
| `main` (1c3361cc0) | no (2608 ahead) | 536d06681f (2025-09-16) | 936 |
| `main-hotfix` (893a3f178) | no (2602 ahead) | 536d06681f (2025-09-16) | 936 |
| `legacy` (602cacdea) | **yes** — but 3885 commits behind (2023-03-26) | itself | 3885 |

`legacy` is contained but is an archived 2023 branch that would attribute 3853 upstream
commits to us; the correct base is the merge-base with `develop`, which is the most recent
upstream commit reachable from our history.

### Attribution proof

```
git rev-list --count origin/version-15 ^BASE                                       -> 32
git rev-list --count origin/version-15 ^BASE ^upstream/develop ^upstream/main \
                                       ^upstream/main-hotfix                       -> 32
git log --format=%an origin/version-15 ^BASE | sort -u
    -> Jeremy, Jérémy Christillin, github-actions[bot]      (no upstream author)
git log --merges origin/version-15 ^BASE                    -> (empty, no merge commits)
grep -c "cherry picked from commit" over those 32 commits   -> 0  (no upstream backport)
```

`git blame` (no `-w`) on a sample of unmarked hunks — `helpdesk/search.py:124`,
`helpdesk/helpdesk/utils/email.py:34`, `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.py:507`,
`desk/src/socket.ts:12`, `pyproject.toml:7` — points at `0d407a9773`, `87dd854474`,
`8fc1e754b8`, `cc1dba969a`, `856197c286`: all ours. The 32 commits are exactly our
divergence, nothing of upstream's is attributed to us.

### Non-commentable files we changed

| Path | What we changed | Why | At the merge |
|---|---|---|---|
| `package.json` | `build` script wrapped in a guard (`[skip-build]` when `helpdesk/public/desk/assets` exists, unless `FORCE_REBUILD=1`); real build moved to `build:force` | `bench build` used to run `yarn build` on every instance and OOM-killed the 4 GB tenants. Commit-the-build: the SPA is compiled by the `build-frontend` GitHub workflow and committed; instances only pull. | keep ours, re-apply on top of upstream's script |
| `desk/package.json` | `dev` / `build` prefixed with `NODE_OPTIONS=--max-old-space-size=2048/4096` | vite runs out of Node heap on small builders | keep ours |
| `desk/patches/frappe-ui+1.0.0-rc.1.patch` | the hunks on `src/components/DatePicker/CalendarPanel.vue` added after upstream's own (`suggestion-renderer.ts`), 2026-12-26 | the calendar of every date field wrote `Today`, `Dec 2026` and `S M T W T F S` whatever the language: frappe-ui has no prop, slot or setting for them. The marker is inside the patched file. On `version-16` the same change is `desk/patches/frappe-ui+1.3.0.patch` | keep upstream's hunks and ours; when frappe-ui changes version, write the patch again for that version (`npx patch-package frappe-ui`), or drop ours once frappe-ui translates its calendar |
| `helpdesk/public/desk/manifest.webmanifest` | added (build artifact) | see "Build artifacts" below | take upstream / rebuild |
| `helpdesk/public/desk/sw.js.map` | added (build artifact) | see "Build artifacts" below | take upstream / rebuild |
| `helpdesk/locale/fr.po` | 13 `msgid` added (FR) | strings of our own additions: the acknowledgement subject `Ticket #{0}: We've received your request` and the NORA reply-suggestion dialog (`Suggested reply`, `Draft — reread before sending`, `NORA is writing…`, `Use this reply`, `Regenerate`, `Suggest a reply`, `Could not draft a reply`, `Your reply already contains text — it will be replaced.`, `Append`, `Replace`, `Instruction (optional)`, `e.g. explain the delay and offer a call`) | merge both sides; ours are additions only, no upstream `msgid` was retranslated |
| `helpdesk/locale/fr.po` | 4 `msgid` added (FR), 2026-12-26 | the verbs of the tag rows of a ticket's feed (`added tag`, `added tags`, `removed tag`, `removed tags`): the sentence stays stored in English (`api/tags.py`), `TicketTimeline.vue` shows its verbs translated, and on Frappe 16 the framework's own tag rows (`ui/`, `grouping.ts`) read the same entries | merge both sides; ours are additions only |

| `helpdesk/helpdesk/doctype/hd_customer/hd_customer.json` | **nothing any more (2026-09-24)**. We had added `erpnext_customer` (Link → Customer, unique); upstream now ships the SAME fieldname (Data, read-only) for its own ERPNext integration, and the merge kept both definitions — two fields with one fieldname abort the migrate. Upstream's is kept; our mirror (`overrides/customer.py`) writes the same field. The unique index goes with our definition. | take upstream |

| `helpdesk/helpdesk/doctype/hd_article/hd_article.json` | added `wiki_document` (Link → Wiki Document, read-only) | identity of the knowledge-base mirror; without it the mirror would have to guess which wiki document an article belongs to, by title | keep ours, pure addition |
| `helpdesk/helpdesk/doctype/hd_settings/hd_settings.json` | added a "Knowledge Base Mirror" section: `mirror_kb_to_wiki` (Check, default 0) and `kb_wiki_space` (Link → Wiki Space, read-only) | the mirror is off until someone turns it on, and the space it writes into is recorded rather than resolved by route — a route can be renamed, and the mirror must not start writing into whatever answers to it afterwards | keep ours, pure addition |

| `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.json` | added a permission row for `Desk User` (read, write, create, email, print; no delete, export, report or share), `modified` bumped (2026-11-08); since 2026-11-13 a second row, level 7 read (an employee reads the ticket they raised like any requester), and `modified` bumped again | upstream v1.31.0 moved `create` from `All` to `HD Customer` / `HD Customer Manager`: an employee who is no agent could no longer open a ticket to the support, NORA's `helpdesk_ticket_create` included (Jérémy, 08.11: the employees get it back, the portal accounts do not). `Desk User` is the role of every desk account; what they read stays scoped by HD Ticket's `permission_query` / `has_permission`. `patches/staff_open_their_own_tickets.py` copies the row into the Custom DocPerm set that shadows it on our instances | keep ours, re-add the row if upstream rewrites the permissions |

**Two JSON DocTypes are modified** (`hd_article.json`, `hd_settings.json`; `hd_customer.json` went back to upstream on 2026-09-24), and one carries a permission row of ours (`hd_ticket.json`). Nothing else in the fork changes
a DocType schema.

### Submodule pointer (unreachable — no comment syntax at all)

| Path | Ours | Upstream at BASE | Note |
|---|---|---|---|
| `frappe-ui` (gitlink, `.gitmodules` → `frappe/frappe-ui`) | `a302a61dc32bfe1e868412f67dad6f7ca144254d` = v0.1.259, 2026-01-19 (**repaired 2026-09-04**, `4bc1b1948`; was `3d0c58a03c342bc64db55684e1c31ddacc9ff017` = v0.1.232, 2025-12-04) | `a302a61dc32bfe1e868412f67dad6f7ca144254d` = v0.1.259, 2026-01-19 | **This WAS a rollback, not an upgrade** — fixed, ours and BASE now agree and there is nothing of ours to preserve on this gitlink. It had ridden along inside `8fc1e754b8 "fix: use received communications to determine reply email account"` — a commit about email accounts. Almost certainly a stale local submodule checkout committed by accident. **At the merge: take upstream's pointer** (nothing is lost, ours is BASE's). A gitlink cannot carry a comment and `git show HEAD:frappe-ui` is not a blob, so `fork_markers.py check` will always report this hunk. |

### Build artifacts (commit-the-build) — mark the SOURCE, never the artifact

Since `cc1dba969a` (2026-05-07) this fork commits its compiled SPA so that instances pull
it instead of rebuilding (4 GB tenants OOM on `yarn build`). The `.gitignore` change that
un-ignores them carries the marker; the artifacts themselves are regenerated by the
`build-frontend` workflow on every push touching `desk/**` and must never be hand-edited.
`desk/vite.config.js` sets `outDir: ../helpdesk/public/desk` with **`emptyOutDir: true`**
and `indexHtmlPath: ../helpdesk/www/helpdesk/index.html`: every build wipes that directory
and rewrites that file, so a marker written into any of them is guaranteed to be erased.

| Artifact | Source that carries the marker |
|---|---|
| `helpdesk/public/desk/**` (assets/, manifest/, videos/, images, `sw.js`, `workbox-*.js`, `registerSW.js`) | `.gitignore` + `desk/**` |
| `helpdesk/public/desk/index.html` | `desk/index.html` (unmodified) + `.gitignore` |
| `helpdesk/public/desk/favicon.svg` | `desk/public/favicon.svg` (unmodified) |
| `helpdesk/www/helpdesk/index.html` | generated copy of `helpdesk/public/desk/index.html`; `.gitignore` |

`fork_markers.py` skips `**/assets/**` and the hashed chunks on its own, but still reports
these three (their `.html` / `.svg` extension looks commentable to it):
`helpdesk/public/desk/index.html`, `helpdesk/public/desk/favicon.svg`,
`helpdesk/www/helpdesk/index.html`. **They are artifacts — expected, do not mark them.**

**At the merge**: drop all of `helpdesk/public/desk/` and `helpdesk/www/helpdesk/index.html`
from the conflict resolution and let the workflow rebuild them from the merged sources.

### Files we added (no upstream equivalent)

| Path | Purpose |
|---|---|
| `desk/src/components/NeoCockpitBridge.vue` | mounts the shared Neoffice chrome (the `frappe-sidebar-react` IIFE bundle) inside the Vue SPA |
| `desk/src/components/NeoCockpitHDSidebar.vue` | NeoCockpit as the Helpdesk sidebar, with upstream's `Sidebar.vue` as the fallback |
| `desk/src/components/NeoSuggestReplyDialog.vue` | NORA reply-suggestion dialog (read-only towards the ticket) |
| `desk/src/components/ticket-agent/work/**` | the activity behind a ticket: the block of the details, its windows, their clock (`clock.check.ts` is run by hand with node), the question before a ticket closes. Draws nothing where `neoffice_activity` is not installed |
| `CLAUDE.md` | branch/build conventions of this fork for Claude Code sessions |
| `.github/workflows/build-frontend.yml` | commit-the-build pipeline |
| `.github/workflows/tests.yml` | fleet CI caller (`bvisible/neoffice-ci`) |
| `.github/workflows/upstream-preview.yml` | weekly bench on upstream `frappe`/`erpnext` (tracker #138) |
| `.github/workflows/fork-markers.yml` | this discipline, enforced on every push |
| `helpdesk/overrides/customer.py` | keeps `HD Customer` a mirror of ERPNext's `Customer`, and attaches a Contact to its support customer by following the ERP link instead of guessing an email domain |
| `helpdesk/patches/mirror_erpnext_customers.py` | one-off catch-up of that mirror for the customers and contacts that already exist |
| `helpdesk/kb_wiki_mirror.py` | mirrors `HD Article` and the wiki both ways, inside ONE dedicated wiki space (the wiki also holds company knowledge, and a helpdesk article is public) |

`.github/**` is skipped by `fork_markers.py` by design (a marker added there would be
counted as a non-comment addition); the four workflows are ours in full and carry their
own header comment.

### Merge forecast (measured 2026-09-04 against `upstream/develop` = 9b1023c86)

Upstream is **2170 commits** ahead of BASE and has touched **628 files**; we touched 25
(artifacts excluded). The intersection is 14 files — those are the whole conflict surface:

| File | upstream churn since BASE | expected at the merge |
|---|---|---|
| `desk/src/components/EmailEditor.vue` | 529+/219−, 73 commits | **hard conflict**. Our NORA button + `applyNeoSuggestion` are additions in a heavily rewritten file. Re-apply by hand from the markers. |
| `helpdesk/helpdesk/doctype/hd_ticket/hd_ticket.py` | 486+/261−, 88 commits | **hard conflict**, and one trap: upstream now writes `subject=_("Ticket #{0}: We've received your request").format(self.name)` — the same line as ours **minus `lang=self.reply_language()`**. Taking upstream there silently re-breaks the language in workers. |
| `desk/vite.config.js` | 138+/81−, 23 commits | conflict on the `build` block; keep ours, it is a memory constraint of our runners. |
| `desk/src/index.css` | 163+/1−, 25 commits | trivial: ours is appended at the end, re-append after upstream's file. |
| `desk/src/components/CommunicationArea.vue` | 122+/75−, 17 commits | one-line conflict on the `onClickOutside` `ignore` list. |
| `desk/src/telemetry.ts` | 4+/88−, 2 commits | **take upstream whole** — it rewrote the file around `useTelemetry` and dropped the posthog import itself. Our change is spent. |
| `helpdesk/search.py` | 8+/38−, 5 commits | upstream removed HD Ticket from the Redis index (tickets moved to `search_sqlite.py`); the Article index remains, so our idempotent `create_index` / `drop_index` still apply. Keep ours. |
| `desk/package.json` | 14+/5−, 23 commits | keep our `NODE_OPTIONS` prefixes. |
| `package.json` | 2+/5−, 4 commits | keep our `[skip-build]` guard + `build:force`. |
| `pyproject.toml` | 12+/1−, 8 commits | keep `requires-python = ">=3.10"` until the fleet moves to 3.14. |
| `.gitignore` | 6+/0−, 5 commits | keep our un-ignores. The `desk/stats.htmlCLAUDE.md` weld is already fixed (`b7eace9e6`), so upstream's `desk/stats.html` line merges clean. |
| `desk/src/components/layouts/DesktopLayout.vue` | 2+/3−, 2 commits | small conflict on the `<Sidebar />` swap. |
| `helpdesk/locale/fr.po` | (locale) | merge both sides, ours are additions only. |
| `frappe-ui` | submodule | **take upstream's pointer** — ours is now the same commit (rollback repaired, `4bc1b1948`). |

`desk/src/socket.ts` and `helpdesk/helpdesk/utils/email.py` are untouched upstream since
BASE (0 commits): they merge clean.

### Defects found while marking — status

Recorded during the marking pass of 2026-09-04 and worked through the same day. Each line
says what was actually done and which commit did it. **Two of them were wrong diagnoses**;
they are kept here with the correction rather than deleted, because the wrong version was
written down first and someone will meet it again.

| # | Where | Status |
|---|---|---|
| 1 | `.gitignore` — `desk/stats.htmlCLAUDE.md` welded into one dead entry | **fixed**, `b7eace9e6` |
| 2 | `frappe-ui` gitlink rolled back 27 releases | **fixed**, `4bc1b1948` |
| 3 | `helpdesk/search.py:227` — legacy `FT.DROP` said to use the wrong name | **NOT FOUNDED** |
| 4 | `helpdesk/search.py:142` — index said not to be namespaced per site | **NOT FOUNDED** |
| 5 | `helpdesk/helpdesk/utils/email.py` — `LIMIT 1` with no `ORDER BY` | **fixed**, `48cd88935` |
| 6 | `NeoSuggestReplyDialog.vue` — draft interpolated into HTML unescaped | **fixed**, `82093ab0a` |
| 7 | `desk/src/socket.ts` — `window.socketio_port` read but never written | **fixed**, `8d19ec94a` |
| 8 | `.github/workflows/build-frontend.yml` — artifact push with no retry | **fixed**, `1e4259efa` |
| 9 | French `////` markers and comments in three files | **fixed**, `31534ca9f` |
| 10 | `helpdesk/www/helpdesk/index.py` — `allow_guest` gated only by a flag | **reviewed, kept**, `ac6aa3247` |

1. `.gitignore` — `b713b86fd "chore: add CLAUDE.md to gitignore"` appended `CLAUDE.md` to a
   file whose last line had no trailing newline, welding it onto the previous entry, so from
   that day **neither** path was ignored. Upstream's `desk/stats.html` is restored on its own
   line. `CLAUDE.md` stays **tracked on purpose**: it carries this fork's branch and
   commit-the-build conventions, and a clone that cannot see it cannot follow them.
2. `frappe-ui` — pointer restored to `a302a61dc` (v0.1.259), the version `desk/package.json`
   pins. The build never noticed because it resolves frappe-ui from the npm registry and
   `build-frontend.yml` checks out without submodules; only a human running `git submodule
   update` — or the next three-way merge — was misled.
3. **NOT FOUNDED.** The note claimed the RediSearch < 2.0 fallback drops a namespaced name
   while the index is created under the raw one. It is the opposite: `HelpdeskSearch.redis`
   is `frappe.cache()`, and `frappe.cache().ft(name)` returns
   `RedisearchWrapper(index_name=self.make_key(name))`, where `make_key` prefixes with
   `frappe.conf.db_name`. So `ft()` and the explicit `make_key` on line 227 speak the **same**
   name and the fallback drops the right index. `search.py` is untouched.
4. **NOT FOUNDED**, same root cause as 3: the index name IS namespaced per site, through the
   very same `make_key` as the document prefix. Two sites sharing one Redis get two distinct
   index names, and one site rebuilding cannot drop the other's. Verified 2026-09-04 in
   `frappe/utils/redis_wrapper.py` (`ft()` l. 292, `make_key()` l. 41).
5. `helpdesk/helpdesk/utils/email.py` — our widening to `enable_outgoing == 1` can match
   several support mailboxes where upstream's `default_outgoing == 1` matched at most one, and
   the `LIMIT 1` had no `ORDER BY`: the mailbox a ticket answered from was whatever the engine
   returned first. Now `ORDER BY default_outgoing DESC, name ASC`. Only the third fallback of
   `sender_email()`, so it was latent — but it is the one that runs when the two above are
   silent.
6. `NeoSuggestReplyDialog.vue` — the draft is written **from the customer's own thread**, so
   text they typed could come back through the model and reach the agent's editor and the
   outgoing mail as live markup. `& < > "` are now escaped before the `<p>`/`<br>` are built,
   `&` first so the other entities are not escaped twice.
7. `desk/src/socket.ts` — `window.socketio_port` is now emitted by `get_boot()` in
   `helpdesk/www/helpdesk/index.py`, which covers the rendered page and the dev path through
   `get_context_for_dev()` alike. **Related finding, deliberately left alone**: the
   `window.site_name = "{{ site_name }}"` line in `desk/index.html` is dead — `site_name` is
   not in the website context, so Jinja never substitutes it and the page carries the literal
   placeholder. It is harmless only because `get_boot()` overwrites the key further down the
   same page. Upstream's line; take upstream's at the merge.
8. `.github/workflows/build-frontend.yml` — the artifact step now fetches, resets onto the
   current tip, replays the built artifacts (emptyOutDir semantics preserved: a chunk this
   build no longer emits must not survive) and retries up to three times. Rebasing was
   rejected on purpose — artifacts are derived, never authored, and a rebase would only
   invite conflicts over vite's hashed chunk names.
9. French `////` markers and comments rewritten in English in `hd_ticket.py`,
   `CommunicationArea.vue` and `NeoSuggestReplyDialog.vue`. Wording only, no behaviour
   change. It matters most in `hd_ticket.py`, which the forecast above calls a hard conflict:
   a marker exists to tell the resolver our intent, and one they cannot read does not.
10. `helpdesk/www/helpdesk/index.py` — `get_context_for_dev` is `allow_guest=True` behind
    nothing but `developer_mode`. **Reviewed and kept.** `desk/src/main.js` awaits it before
    `app.mount()`, and the router guard that sends a logged-out visitor to `/login` only runs
    after the mount, so refusing Guest would leave a logged-out developer on a blank page with
    no way to sign in. What keeps it safe is the shape of the payload: `get_boot()` returns
    the caller's OWN session (its own `csrf_token`, its own `session_user`) plus site-wide
    display settings — nothing belonging to another user, no credential. That property is now
    stated next to the code, because **any key added to `get_boot()` becomes readable by an
    anonymous visitor of a developer_mode site**.

## Auto-marked (fork-markers workflow)

- `frappe-ui` — submodule pointer restored from `3d0c58a03` (v0.1.232, 2025-12-04) to
  `a302a61dc` (v0.1.259, 2026-01-19) — the pointer had been rolled back 27 releases as a
  stale checkout carried, unqualified, inside `8fc1e754b8` ("fix: use received
  communications to determine reply email account"), a commit about an unrelated email fix
  (4bc1b1948 "fix(submodule): frappe-ui pointer back to v0.1.259, it had been rolled back 27 releases")
- `helpdesk/helpdesk/doctype/hd_agent/hd_agent.json` — removed `"select": 1` from the `All` role permission block — `select` let any portal account enumerate every agent's e-mail address (an agent's `name` IS their e-mail) via the collection endpoint, even though `read` on the document itself was correctly refused; a companion patch (`helpdesk/patches/agents_are_not_a_public_directory.py`) clears the same flag from existing sites' Custom DocPerm rows, since the JSON alone doesn't affect sites that already exist (cfa160f5a "fix(agents): the agent list was enumerable by any portal account")
