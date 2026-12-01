# TrollaDel Product Requirements Document

Version 1.0, 2 November 2026. Current requirements baseline, ready for review before the requested PRD milestone on 5 November. [PRD_DRAFT](docs/PRD_DRAFT.md) preserves earlier planning and extension history. Publication, a real-world pilot and final course submission are separate decisions.

## Purpose and users

TrollaDel is a responsive website for finding and borrowing everyday items nearby. Its problem hypothesis is that information about available items, dates and returns is scattered across personal messages and community channels. A clear request-to-return journey should reduce coordination work; this hypothesis still needs user validation.

The demonstration uses fictional adult accounts and items. An account can be an owner in one loan and a borrower in another. Trolla is the first example area. Local contacts may help recruit future testers, but recruitment and demand are not established results. Trolla IL is not represented as a partner or sponsor.

V1 follows the revised [product brief](product-brief.md): one reliable lending journey, server-side access control and evidence that another person can run the project. Rental prices, richer discovery and a local community prototype are user-requested extensions, not additional minimum course requirements.

## Goals and scope

An owner can list an item, a borrower requests dates, and both understand acceptance, collection and confirmed return. Rejected/cancelled requests do not reserve an item. Conflicting bookings cannot both be accepted. Private loan information belongs only to participants.

Included extensions are daily-price listings, image galleries, category/area/price/date discovery, favorites and participant conversations. The community module is separately controlled. Nationwide use is a future ambition, not a verified deployment.

No payment processing, deposits, refunds, insurance, identity verification, binding bidding agreements, live push notifications or production support service is implemented. Demo account access is not identity verification. A rental quote is a displayed record, not a processed payment.

## Core journey

1. An owner signs in and lists an item with title, description, condition and approximate area.
2. A borrower reviews the item, selects inclusive start/end dates and sends a request.
3. The owner accepts or declines. Acceptance rechecks current database state and availability.
4. Participants see dates, recorded price and the actions allowed in the current state.
5. The owner records collection. The borrower may report return; only the owner confirms final return after inspection.
6. An overdue collected item remains unavailable until return is confirmed, rather than being silently released.

## Functional requirements

| ID | Requirement | Acceptance example |
| --- | --- | --- |
| F01 | Login creates a session; logout ends protected access. | Logged-out state-changing requests are refused. |
| F02 | Only the item's owner can edit it or make owner decisions. Ownership comes from the authenticated session. | Changing owner IDs or URLs cannot edit another account's item. |
| F03 | Listings have readable title, description, condition and approximate area. | Invalid forms explain the error and preserve valid non-sensitive input. |
| F04 | Requests require valid ordered dates and cannot target the borrower's own item. | Reversed/past dates and self-loans fail; valid requests create one record. |
| F05 | Only the owner accepts/declines a pending request. | Borrowers and outsiders cannot decide; stale actions recheck current state. |
| F06 | Both dates are included. Accepted/collected periods cannot overlap, including under concurrent decisions. | Equal, nested and boundary-touching periods conflict; next-day periods do not. Two concurrent conflicting acceptances cannot both succeed. |
| F07 | Either participant can cancel before collection, releasing the reservation. | Outsiders cannot cancel; a collected loan cannot use pre-collection cancellation. |
| F08 | Only the owner records collection and confirms final return. | Borrower return reports do not themselves set RETURNED. |
| F09 | Overdue collected items block acceptance and handover until confirmed returned. | The interface explains the block without exposing unrelated borrowers. |
| F10 | Private loan details/conversations are participant-only; contact disclosure follows accepted-loan rules. | Public listings and guessed loan IDs reveal no unrelated contact/history. Cancellation cannot retract information already seen. |
| F11 | Galleries accept at most six JPEG/PNG images, each at most 5 MiB; decoded content is checked and filenames generated. | Oversize/disguised/unsupported files fail. The total request limit is separately 32 MiB. |
| F12 | Repeated/stale submissions cannot bypass ownership or produce conflicting transitions. | A second decision observes the first decision's final state. |

### Loan states

REQUESTED becomes ACCEPTED, DECLINED or CANCELLED. ACCEPTED becomes COLLECTED or CANCELLED. COLLECTED becomes RETURNED after owner confirmation. DECLINED, CANCELLED and RETURNED are terminal. Overdue is a derived label on COLLECTED, not a state that releases capacity. A missed collection remains visible and is not called a completed return.

### Extensions

| ID | Requirement | Boundary |
| --- | --- | --- |
| X01 | Free lending or a daily NOK rate. Inclusive days, rate and total are captured on each request; money uses integer øre. | Later price edits do not alter existing requests. No actual payment. |
| X02 | Text, category, approximate area, free/rental, price and optional-date discovery. | Discovery is a snapshot; transactional acceptance remains authoritative. |
| X03 | Optional maps group coarse locations. | Geographic grouping, not demographic profiling, device GPS or verified residence. |
| X04 | Account-scoped favorites and participant-only messages with unread indicators. | Shared demo identities share state. Badges update on navigation/reload, not live push. |
| X05 | A separate local community prototype supports discussions/help, text-only sales/giveaways and private demo job responses. | Disabled under PUBLIC_DEMO. Moderators cannot read private job responses. No real trade or binding contract. |

## Interface and architecture

Norwegian labels, readable statuses, visible form labels, clear primary actions and useful empty/error states are required. Keyboard focus and narrow mobile layouts must be checked. Valid input should survive validation errors; status must not depend on color alone. Catalogue, loans and conversations should be understandable without implementation knowledge.

The current local implementation uses Flask, SQLite, server-rendered views, account sessions and local image storage. Loan rules are enforced on the server with transactional availability checks. State-changing requests use CSRF protection. Runtime secrets must not be versioned. Clean local setup must not need private cloud credentials.

## Privacy and pilot boundaries

Use synthetic data for repeatable tests. Public listings omit precise contact information and unrelated loan history. Logs must not contain passwords, tokens or unnecessary private messages. Optional external map requests should be understandable to users.

A real pilot needs separate decisions on account ownership, consent, acceptable items, moderation/support and retention/deletion. Working local moderation is not proof that a public community service is ready.

## Verification and definition of done

Core completion requires F01–F12, meaningful valid/invalid-action tests, an observed complete journey and a repeatable clean setup from the README. Extension tests do not replace core acceptance checks. Historical execution evidence is in [TEST_RESULTS](docs/TEST_RESULTS.md); past passes are not a new test run or participant study.

Manual acceptance plan: use fictional owner, borrower and outsider accounts; list, request, accept, collect and return; separately decline/cancel; attempt overlapping periods and unauthorized access; inspect mobile/keyboard behavior; confirm PUBLIC_DEMO keeps the community module off.

Optional usability target: invite up to five adults to a synthetic local task and aim for four of five to finish without step-by-step assistance. Record actual counts, difficulties and missed targets. Recruitment is not a core completion condition. No interviews or completed real loans are invented.

## Delivery and next steps

Review this baseline before 5 November. The lecturer's [2 November reminder](https://himolde.instructure.com/courses/4498/discussion_topics/68855) gives a desired completion date, without a submission hour or separate submission location.

Final course work still needs accurate process evidence, test documentation, a usable README and the reflection report. Final publication/submission date must be confirmed separately. [The 29 October guidance](https://himolde.instructure.com/courses/4498/discussion_topics/68759) offers Vercel as the supported host; compatibility with the current Flask/SQLite/uploads design must be evaluated, including persistent storage, before migration.

This revision consolidates existing work. Application code, accounts and hosting are unchanged. It is local, not committed, pushed or submitted. Earlier planning remains in PRD_DRAFT; actual work and KI contributions are recorded in [PROCESS_LOG](docs/PROCESS_LOG.md).
