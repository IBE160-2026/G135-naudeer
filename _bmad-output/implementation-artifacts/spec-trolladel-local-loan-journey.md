---
title: 'TrollaDel local loan journey'
type: 'feature'
created: '2026-10-10'
status: 'done'
baseline_commit: 'c6c71e7f0be8c5d75d01dfb9b54f6b1d24d198ee'
route: 'dispatch'
review_loop_iteration: 0
context: ['docs/PRD_DRAFT.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** TrollaDel has requirements but no application. The teacher recommends proving lending before adding discovery features or a public pilot.

**Approach:** Build a responsive Norwegian website for fictional neighbours to list items, request dates, decide, collect and return. Demonstrate this locally with repeatable tests and an honest development record.

## Boundaries and constraints

**Always:** Enforce R01–R12 from the PRD on the server. Use fictional accounts, no public addresses, inclusive Europe/Oslo calendar dates, and database transactions for acceptance. Preserve existing documents and local edits. Label the interface as a local demonstration, not a service endorsed by Trolla IL.

**Never:** Publish, push, submit coursework, send messages, collect real neighbour data, or change unrelated computer settings. No payments, administrator tools, identity verification, external notifications, search or public registration. Do not claim successful tests or usability participation before they happen.

## I/O and edge case matrix

| Scenario | Input or state | Expected behaviour | Error handling |
|---|---|---|---|
| Full journey | Valid item, dated request, owner approval, collection, return | Participants see each current state and its permitted next action | Keep entered values on form errors |
| Authentication | Wrong password, logged out session or missing CSRF token | Reject access or mutation | Plain error, no record change |
| Ownership | Another user edits an item or decides its loan | Reject even with forged owner fields | No private data or mutation |
| Dates | Invalid, past, reversed, same-day or self-loan request | Reject invalid requests; accept valid same-day requests | Explain date or ownership restriction |
| Race | Separate connections accept touching, equal or nested periods concurrently | At most one commits; next-day non-overlap succeeds | Conflict response without partial transition |
| Cancellation | Participant cancels before collection | Cancel and release reservation | Reject outsiders and post-collection cancellation |
| Overdue | Collected item passes return date | Keep loan overdue and block new acceptance and handover until return | Explain blockage; keep future booking visible |
| Privacy | Participant, outsider or cancelled request reads loan | Contact visible only to participants in ACCEPTED, COLLECTED or RETURNED | Exclude contact from catalogue and forbidden responses |
| Upload | JPEG/PNG, misleading filename, invalid content or over 5 MiB | Decode permitted images, strip metadata and generate filename | Reject unsafe input; no partial listing |
| Stale action | Repeat approval, collection or return report | One consistent state and one event | Reject duplicate transition without side effects |

</frozen-after-approval>

## Code map

- `product-brief.md`, `docs/PRD_DRAFT.md`: scope, R01–R12 and state rules.
- `requirements.txt`: dependencies installed in `.venv`; no existing app.
- `.gitignore`: `instance/` excludes runtime data and secrets.
- `_bmad/`, `.agents/skills/`: preserve installed BMAD 6.12.0.
- Preserve prior session edits under the user's instruction to continue. Base: `c6c71e7f0be8c5d75d01dfb9b54f6b1d24d198ee`.

## Tasks and acceptance

**Execution:**

- [x] `trolladel/db.py`, `trolladel/schema.sql` — add users, items, loans and events; initialize fictional data without resetting an existing database.
- [x] `trolladel/loans.py` — implement transaction-protected decisions, participant authorization, allowed transitions and overdue blocking.
- [x] `trolladel/__init__.py`, `trolladel/auth.py` — wire app, login/logout, CSRF checks, private session secret and secure response headers.
- [x] `trolladel/catalogue.py` — validate owner-scoped listing edits and decoded image uploads; clean unsuccessful new uploads.
- [x] `trolladel/templates/`, `trolladel/static/style.css` — build catalogue, item, forms, login and participant loan pages; include empty, error and next-action states.
- [x] `tests/` — automate matrix cases and R01–R12, including concurrent SQLite connections and controlled dates.
- [x] `README.md`, `docs/PROCESS_LOG.md`, `docs/TEST_RESULTS.md` — record installation, commands, fictional accounts, actual verification and remaining limitations.

**Acceptance criteria:**

- Given a clean Python environment, when following the README, then the application and tests run without paid services or undocumented setup.
- Given desktop and narrow screens, when navigating the full journey, then controls remain readable, labelled, keyboard-accessible and visibly focused.
- Given an authenticated participant, when a request changes state, then the page explains that state and only offers allowed actions.
- Given the complete automated suite, when it finishes, then all assertions pass and documentation records the actual result, not planned evidence.

## Implementation notes

- 2026-10-10: User explicitly approved this specification and requested implementation. Re-read the saved specification before advancing. The frozen intent is unchanged.
- 2026-10-10: Implemented all execution tasks. Existing-environment suite: 39 passed in 110.60s; clean-environment suite: 39 passed in 114.01s. Final affected checks: 10 passed in 24.39s. A fresh database in the clean environment served catalogue, item and login successfully. Browser acceptance checks are being completed separately and will be recorded in `docs/TEST_RESULTS.md`; no participant usability study is claimed.
- 2026-10-10: Main agent completed actual diff inspection, three independent review layers and triage, then re-engaged the original implementation agent for direct patches. Focused patch checks passed 25 cases; main final full runs passed all 53 cases in the existing environment (77.58s) and clean environment (77.60s), with no skipped cases. Main browser checks and corrected-page/mobile rechecks are recorded in TEST_RESULTS. All four acceptance criteria and every frozen matrix row have corresponding completed verification. The tree remains uncommitted, preserving existing planning/setup edits for the user's review; no push, publication or submission occurred.

## Spec change log

## Review triage log

Review date: 10 October 2026. All three independent review layers returned before triage. The application and tests were read directly; generated BMAD installation files are dependency material, not application behaviour. The table records each finding individually before grouping. Patch entries were sent together to the original implementation agent; no frozen requirement was changed.

| Finding | Verdict | Evidence and route |
|---|---|---|
| Blind 1: first-start secret publication race | low | A simultaneous second first-start process can read the newly created file before its contents are flushed. This local, single-server demo does not normally start simultaneous processes; an atomic publication/retry protocol adds complexity. Rejected under the low-frequency/complex-fix rule, not claimed safe for multiprocess production. |
| Blind 2: stale image restored by text edit | medium | `edit()` binds an image read before its write transaction. A replacement committed in between is overwritten by the old name. Patch: retain the current database image when no new upload was submitted. |
| Blind 3: EXIF orientation lost | medium | Pixels were rebuilt without applying orientation. An oriented phone JPEG is displayed rotated. Patch: transpose orientation before stripping metadata and test the result. |
| Blind 4: over-6-MiB envelope loses server-rendered values | low | The global request cap rejects the envelope before the form is parsed; the generic page cannot repopulate values. Supported images stop at 5 MiB and the browser retains its previous form through Back. A recoverable oversized-envelope flow needs additional client/storage logic. Rejected as a low-frequency complex fix for this bounded local demo; documented limitation, not a promise of server retention above the request cap. |
| Blind 5: long valid words overflow narrow layout | medium | Title, area and condition allow long unbroken text; only description/contact have wrapping rules. Patch: wrapping/min-width rules for existing containers, followed by narrow-screen QA. |
| Blind 6: HTTP exception headers lost | low | Returning a fresh rendered tuple removes `Allow` from a 405. Patch: retain the exception response and replace only its body. |
| Blind 7: repeated request creates separate loans | false | Each create request intentionally creates a distinct REQUESTED record. R12 governs transitions of an existing record; repeated approval/collection/return are protected. The tests deliberately create separate pending requests for conflict/cancellation checks. No failed transition or duplicate event within one loan is demonstrated. A new duplicate-request policy is not introduced in this build. |
| Blind 8: list hides missed/blocked conditions | low | `presentation()` computes these conditions but list rows only render the base label. Details explain them. Patch: expose the same explanation in the list. |
| Blind 9: blocked agreement always called future | low | The accepted-state block can also apply on or after its start. Patch: neutral wording for the existing condition. |
| Blind 10: pixel/save-error regression gaps | medium | Decoding limits and save cleanup branches exist without assertions for those failure paths. Patch: focused rejection and partial-file cleanup tests. |
| Blind 11: browser evidence pending | false | This was the correct interim status during review, not a final passing claim. Main-agent browser checks now cover creation, participant journey, outsider denial, 390px layout and keyboard focus; their actual observations will replace pending wording before acceptance. |
| Blind 12: in-review metadata requires updating | false | `in-review` and iteration 0 correctly describe the first active review. Implementation completion is not review completion. Final status changes only after review patches and full verification pass. |
| Edge 1: README init-db lacks context | false | Main agent ran the exact documented `.venv/Scripts/python.exe -m flask --app trolladel init-db`: exit 0, existing data preserved. Flask's actual CLI entry point supplies the context. An isolated callback runner is not the README invocation. |
| Edge 2: completed return still awaits confirmation | medium | Actual browser loan #1 was RETURNED yet showed the COLLECTED waiting notice because the historical event remains true. Patch: render that notice only while COLLECTED, with regression. |
| Edge 3: stale image replacement | medium | Verified same pre-transaction image binding as Blind 2. Grouped with that patch, but recorded separately. |
| Edge 4: concurrent first-start secret read | low | Same demonstrated narrow startup race as Blind 1; simultaneous first-start processes are not routine in this local single-server workflow, and fixing it requires publication/retry logic. Rejected under the low-frequency/complex-fix rule. |
| Edge 5: integer URL exceeds SQLite range | low | A manually constructed ID larger than signed 64-bit can cause an adapter overflow; normal generated IDs cannot. Rejected under the low-frequency/complex-fix rule because handling new input guards is unnecessary for routine local demo use. Public deployment must revisit hostile-input handling. |
| Edge 6: item zero edit becomes creation | medium | The `if item_id` test treats routed zero as the creation sentinel. Patch: use the existing None sentinel explicitly; GET/POST zero must remain nonexistent. |
| Edge 7: transaction waits across midnight | low | The clock is sampled before lock acquisition; a lock held across the exact Oslo midnight boundary can retain yesterday's day for up to the 15-second timeout. This requires simultaneous requests at that boundary and is not routine local use. Resampling clock inside domain transitions changes the injected-clock contract. Rejected under the low-frequency/complex-fix rule; production concurrency/date-boundary hardening remains necessary. |
| Verification 1: rendered actions unverified | medium | Pre-verified gap: direct endpoint posts pass even if action lists are empty. Patch: inspect and submit actual rendered form destinations/tokens for each participant and terminal state. |
| Verification 2: populated list isolation unverified | medium | Pre-verified gap: `/loans` tests only inspect an empty list. Patch: populated owner/borrower grouping and outsider exclusion checks. |
| Verification 3: valid image endpoint unverified | medium | Pre-verified gap: filesystem decode does not establish browser delivery; only a forbidden-file route was tested. Patch: fetch and decode current rendered image URLs; replaced images must become inaccessible. |
| Verification 4: production clock unverified | medium | Pre-verified gap: standalone ZoneInfo test and overridden app fixtures do not exercise `today()`'s production branch. Patch: controlled instant without TODAY override. |
| Main: PRD introductory status is historical but unclear | low | The opening still says approval is pending although it is now approved and implemented. Patch: add a dated implementation-status reference without rewriting historical scope or claiming a participant study. |

Patch groups: stale image (Blind 2/Edge 3); state presentation (Blind 8/9, Edge 2); image orientation and regression coverage (Blind 3/10, Verification 3); remaining direct corrections and test gaps individually. No intent_gap, bad_spec or pre-existing defer entry was found. The frozen intent remains unchanged.

Final disposition: all patch groups were applied and independently checked by the main agent against the resulting code, browser observations and both complete passing runs. No review item was put into the deferred-work queue. Low-frequency complex-fix rejections remain explicitly recorded above and in TEST_RESULTS as limits on public/multiprocess operation, not hidden production guarantees.

## Design notes

Use Flask, Jinja and SQLite, parameterized queries and transaction-protected state changes. `BEGIN IMMEDIATE` serializes acceptance; reread state and check overlap before committing. Browser availability is not authoritative.

Use forest-green and cream, Norwegian labels and clearly illustrative seed images. Hash passwords; use signed HttpOnly, SameSite=Lax sessions, a generated secret, bounded lifetime and CSRF on all mutations. Run on loopback without debug; public deployment requires separate security review.

## Verification

- `.venv/Scripts/python.exe -m pytest -q` — all assertions pass, including concurrency.
- `.venv/Scripts/python.exe -m flask --app trolladel run --host 127.0.0.1 --port 5173` — representative pages respond successfully.
- Check the full journey, narrow screens and keyboard focus in a browser; report unavailable checks.
- Verify clean-environment startup and inspect the diff for secrets, runtime data and unrelated changes. No commit or push.
