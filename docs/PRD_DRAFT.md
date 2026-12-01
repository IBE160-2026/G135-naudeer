# TrollaDel product requirements draft

## User-requested community extension — 13 October 2026, second session

Brede requested continued independent refinement, local forums for people without Facebook, neighbourly help, job/quote requests and sales alongside lending/rental. The extension remains an optional, local-only prototype; the frozen v1 scope and teacher feedback are preserved, not reinterpreted as a requirement for a large social platform.

Seven post types, six explicit example areas and normal text/area/type filters form a separate community feed with12 posts per page. Places are self-selected, not residence/identity validation. Public discussions differ from private job responses. Only an author and the individual responder can read that responder's proposed price/text; unrelated accounts and moderators cannot read another person's quotes. No contractual acceptance, payment, insurance, professional vetting, confirmed event attendance or real-world transaction is implemented.

Owner state changes close/reopen/withdraw without deleting data; moderator hiding is a distinct flag that an author cannot override. Reports are private, one per account/post, reviewed by server-configured local moderator IDs. Moderation can inspect/hide/reveal a public thread but not grant access to private offers. CSRF, transactional state re-read, duplicate submission tokens and per-account ten-minute activity limits apply. Shared-account PUBLIC_DEMO forcibly disables this module. New tables are additive; old loan, image and feedback data are not reset.

Prototype limitations: text-only sales/giveaway posts, no author text editing yet, no notifications for community replies/offers, no verified residency, no real membership/security governance, no retention/deletion workflow for real people and no claim of production safety. The isolated preview explicitly seeds13 labelled fictional examples and configures fictional Astrid as local moderator. This is not an external participant study.

Inspiration consulted13.10: [Nextdoor Communities](https://blog.nextdoor.com/2024/07/22/new-communities-feature-opens-lines-of-communication-between-neighbors) for locality-specific conversations, [Mittanbud's official start guide](https://mittanbud.no/privatperson/startguide/slik-fungerer-mittanbud) for separate job descriptions and responses, and [Frivillig.no's feature guide](https://om.frivillig.no/teknisk-info) for finding opportunities by place/type. No brand/content copying or adoption of their commercial/privacy guarantees. Actual execution and test results belong in PROCESS_LOG/TEST_RESULTS.

## User-requested marketplace refinement — 13 October 2026

Local extension after the earlier core journey: account-scoped favorites, removable search-filter chips and category shortcuts; optional start/end dates in discovery and public item detail; inclusive period totals and date carry-over. Discovery excludes overlapping ACCEPTED/COLLECTED loans and all items with an overdue COLLECTED loan. REQUESTED loans do not reserve. This is a snapshot only; transactional acceptance remains authoritative and unchanged. Availability exposes no private participants, loan IDs, dates of other bookings or contact details. No ratings, identity verification, insurance, payment integration or saved-search notifications are claimed.

Favorites use an additive `(user_id,item_id)` primary key, session-derived user ID, CSRF-protected POST and explicit idempotent save/remove, never GET mutation. Return destinations are restricted to the catalogue and that item's detail page. In the published shared-account demo, anyone using the same fictional identity would also share its favorites; the template states this. This round is local-only, not deployed. Existing data is not used for browser write tests; a fresh isolated synthetic preview has its own database/uploads/secret. Actual verification belongs in TEST_RESULTS, not these requirements.

Pattern inspiration, consulted 13.10.2026: [FINN Torget](https://www.finn.no/recommerce/forsale/search/) for category/area/price filters and list/map discovery; [FINN favorites](https://hjelpesenter.finn.no/hc/no/articles/22652363040786-Favoritter-Varslinger-p%C3%A5-Torget) for saved items (search-result evidence only: direct article retrieval failed); [Hygglo's renter guide](https://help.hygglo.info/nb/articles/10837672-slik-fungerer-hygglo-nar-du-leier) for date selection and inclusive calendar-day pricing. These patterns are adapted, not copied content/branding. Hygglo's commercial guarantees and payment flow are not implemented or implied in TrollaDel.

Version 0.2, 10 October 2026. Planning snapshot: BMAD 6.12.0 was installed and its Build planning workflow had started; at the time this draft was written, specification approval and application implementation were still pending.

Implementation status update, 10 October 2026: the local loan-journey specification was subsequently approved and the Flask/SQLite demonstration implemented. Actual verification and remaining limitations are recorded in [TEST_RESULTS](TEST_RESULTS.md). The requirements and planning history below are retained; their planned tests are not themselves evidence of completion.

## Purpose and scope

Build a responsive neighbourhood lending website with one complete local demonstration: an owner lists an item, a borrower requests dates, the owner decides, and both follow collection and return. V1 uses fictional adult accounts and low-risk items on the developer's computer. No public deployment, payments, external notifications, identity verification or administrator role is required.

The revised product brief defines scope. The teacher's feedback of 6 October calls for a smaller v1, optional pilot targets and traceable rules. The application rubric requires real process evidence, testing and a README that works in a clean environment. This draft provides requirements to review, not evidence that those requirements have been met.

## Users and access

An authenticated user can own items and borrow other users' items; owner and borrower are roles in a particular loan, not permanently different account types. Private loan information is accessible only to its owner and borrower. Logged-out users cannot read private records or mutate any record. Public item details never include a precise address, private contact details or loan history.

## Rules and planned tests

| ID | Required behaviour | Planned verification |
|---|---|---|
| R01 | Login creates a session; logout ends access. Authentication is not identity verification. | T01: successful login, failed login, logout and unauthenticated mutation. |
| R02 | Only an item's owner may edit its description, condition or image. Ownership comes from the session, not submitted owner IDs. | T02: owner succeeds; another user and a forged owner ID fail. |
| R03 | A listing has a title, description, condition, approximate area and one valid image. | T03: missing required values and invalid image are rejected without saving a partial listing. |
| R04 | Requests use valid calendar dates, start no earlier than today in Europe/Oslo, and end on or after start. A user cannot borrow their own item. | T04: valid and same-day requests succeed; reversed dates, invalid dates, past starts and self-loans fail. |
| R05 | Only the owner may accept or decline a REQUESTED loan. Acceptance rechecks dates and availability. | T05: borrower/outsider cannot decide; an expired start cannot be accepted. |
| R06 | Accepted loan periods include both dates. Two periods overlap when A.start <= B.end and B.start <= A.end. Only one overlapping request can be accepted, even concurrently. Pending requests do not reserve the item. | T06: equal, nested and touching periods conflict; next-day periods do not. Integration test uses separate concurrent database operations. |
| R07 | Owner or borrower may cancel a REQUESTED or ACCEPTED loan before collection. Cancellation releases its booking. | T07: cancellation succeeds for participants, fails for outsiders and after collection; a later request can use the released period. |
| R08 | Only the owner records collection, during the accepted period. A borrower may report return, but only the owner confirms RETURNED after inspection. | T08: valid journey; borrower cannot confirm collection/return; invalid transitions fail. |
| R09 | A COLLECTED loan past its end date is shown as overdue until the owner confirms return. Overdue is derived from date and state, not a state that releases availability. | T09: clock-controlled deadline test; overdue item blocks new acceptance and handover until return. Existing future bookings remain visible with a blocked-handover explanation. |
| R10 | A requester sees the owner's private contact only after acceptance, and only participants see the corresponding private loan detail. REQUESTED, DECLINED and CANCELLED loans do not expose contact data. | T10: API responses and page views for participants, outsiders and logged-out users; changing a loan ID never exposes another user's record. |
| R11 | Image upload allows one JPEG or PNG up to 5 MiB, validates content and decodability, and stores a generated filename. | T11: valid images work; oversized files, disguised non-images, SVG and dangerous filenames fail. |
| R12 | Status actions are checked against the current database state; repeated actions do not create duplicate transitions or collection events. | T12: stale decisions and repeated submissions leave one consistent final state. |

The file-size limit and date policy are proposed design choices. Confirm them during review before implementation. A cancelled loan cannot undo contact information already seen by a participant; do not promise otherwise.

## Loan states

REQUESTED can become ACCEPTED, DECLINED or CANCELLED. ACCEPTED can become COLLECTED or CANCELLED. COLLECTED can become RETURNED only after owner confirmation. DECLINED, CANCELLED and RETURNED are terminal. A borrower-reported return is an event, not an owner-confirmed return. Overdue is a label on COLLECTED loans after the agreed return date.

If an accepted loan is not collected before its end date, it remains visible as missed collection, with cancellation available. It is not silently marked returned. Owner and borrower must see the action allowed in the current state, not a generic menu of every possible action.

## Interface requirements

Use Norwegian labels. Primary navigation is Gjenstander, Mine lån and Logg ut. Each form has visible labels, a clear primary action, retained valid input after errors and a plain-language explanation of invalid dates or availability conflicts. Status must be communicated in words, not colour alone. Layout must work on narrow mobile screens and desktop. Test keyboard navigation and visible focus, image descriptions and readable contrast.

The list has a useful empty state. The item page explains what dates a request needs. Mine lån separates requests involving the user's own items from things the user wants to borrow. After a decision, show the new state and the next allowed action.

## Epics and implementation order

| Epic | Stories | Rules | Completion evidence |
|---|---|---|---|
| E01 Account access | S01 login/logout; S02 server-side access checks | R01, R02, R10 | Auth tests and a local walkthrough. |
| E02 Item catalogue | S03 list/detail; S04 create/edit listing and image | R02, R03, R11 | Catalogue and upload tests; mobile and keyboard checks. |
| E03 Request and decision | S05 dated request; S06 accept/decline atomically | R04, R05, R06, R12 | Validation and concurrency tests against the chosen database. |
| E04 Collection and return | S07 cancellation; S08 collection/return; S09 overdue display | R07, R08, R09, R12 | Full journey and state-transition tests. |
| E05 Delivery quality | S10 privacy review; S11 clean-environment run; S12 local usability evaluation | All | Actual test output, reviewed code and accurate README. |

For each story, record the implementation commit, tests run, defects found and decisions made. Do not mark a story complete solely because a planning document exists. Database concurrency is a blocker for accepting E03 as complete; a front-end availability check alone is insufficient.

## Architecture decisions still to make

Use one web application and one local database. Select the framework and database in the BMAD architecture step, with an explicit strategy for atomic overlap checking. Specify session security, image storage, retention of fictional test data, migration and reset commands. Do not depend on private cloud credentials to let the assessor run the application.

## Definition of done

V1 is done when R01–R12 are implemented, meaningful automated tests pass, the full journey is manually checked, and a clean-environment run follows the README without undocumented repairs. Process documentation must match the actual code. Record actual usability participation and difficulties; unmet recruitment targets must not be described as completed. Publication and real loans are optional later work.

## Sources

- [Revised product brief](../product-brief.md).
- [Teacher feedback of 6 October](https://github.com/IBE160-2026/G135-naudeer/blob/main/tilbakemelding-product-brief.md), remote commit `4e3c150c3ad4f3a1eee35c52425aa92295268f22`, read 10 October.
- [Application and process rubric](https://himolde.instructure.com/courses/4498/files/785658?module_item_id=158191), read 10 October.

## User-requested extension — 11 October 2026

The user deferred sharing and requested rental pricing alongside free lending. This changes the local demonstration scope, not the historical v1 brief or teacher-approved deliverable. Owners choose free or a daily NOK rate; borrowers preview and confirm an inclusive-calendar-day total. Price and total are frozen on each request. Existing free loans remain free, and existing authorization, date, availability and return rules still apply. Money is integer øre; an additive startup migration preserves records.

Actual payment processing, payment-status tracking, deposits, fees, refunds, public hosting and invitations remain out of scope. The prior frozen implementation specification is preserved as historical evidence. See PROCESS_LOG and TEST_RESULTS for the implemented extension and actual verification; no external participant study is claimed.

## Discovery and visible conversations — 11 October 2026

The user requested easier discovery by item type, geography and price, a national direction and clearer messages. The implemented local extension includes title/description search, free-text area filter, category, rental/free filter, daily price ceiling and ordering; optional user-opened OpenStreetMap/Leaflet maps with coarse 0.1-degree grouped positions; and participant-only loan conversations with unread messages/status-event badges. Existing listings migrate without invented locations or inferred categories. The previous assistant-created rental example is assigned a tools category and a fictional coarse Trolla-area point for QA.

This is geographic, not demographic, grouping. No profiling, precise home addresses, GPS or geocoding are collected. Maps cover Norwegian areas; this does not claim real users, nationwide deployment or validated country boundaries. Unread changes appear on navigation/reload; push and live polling are not implemented. A participant study and national production architecture remain separate. The v1 frozen specification remains historical, and this user-requested extension is recorded in PROCESS_LOG/TEST_RESULTS.
