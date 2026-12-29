# Screens: design first, then build, then review

For every ticket that adds a screen or visibly changes one (a new layout, a new block, a different order or main action). A screen is designed before it is built, so it is built once. The numbers are defaults; a project's own docs may set others.

**The one rule without exception: a UX agent looks at every screen before the user does.** No picture of a new or changed screen goes to the user, and no ticket gets the "waiting for approval" marker, before a UX agent has reviewed the built pictures and its musts are repaired.

**Small fixes skip the design, never the review:** a text, a bug, one misplaced or cut-off control. Changed texts count too: longer texts change what is seen at a glance. When in doubt whether it is small, ask for a design.

## The five steps

1. **Design.** A fresh **UX agent** (read-only on the product code) makes the design as pictures, before any code:
   - what the user wants to know or do here first, in at most five lines, with what works and what does not on the present screen;
   - the design in the product's own look (its fonts, colours, icons, components), with realistic data. One design as a rule; two or three really different structures for a big or new screen, with one advised;
   - **every layout the product supports** (for example a large and a small window), and at least one **hard case**: a bad result, an empty list, the longest names, large text;
   - only data the product has; anything new is marked as new;
   - the size of the work (small, medium, large).
2. **The user chooses.** The orchestrator looks at the pictures first, then shows them inline with its advice and one question. Nothing is built before the user approves. The user's words and the pictures go on the ticket; the approved pictures are the ticket's acceptance criteria.
3. **Build.** An implementer builds the approved design test-first and runs the project's screen checks (sizes, themes, languages, input devices). A deviation the design did not foresee is reported with its reason, not silently decided.
4. **UX review.** A fresh UX agent puts real pictures from the running product beside the approved design, in every layout and the hard case, and gives **one** list of repairs: *must* (differs from the design, unreadable, cut off, unreachable with an input device) and *later*. The implementer's successor repairs the musts; the orchestrator checks them against the pictures. There is no second review round: what is left goes on the list for later.
5. **The user sees the result** in the product, only now: an implementer (or a remote session) that finishes a screen posts its pictures and asks for the UX review, not for the user's approval. It joins a merge train after their approval.

While a design waits for the user, other tickets go on. Several screens of one spec are designed together, so they stay consistent and the user answers once.

## The architect

The architect looks at structure, not at looks, so it is not part of every screen. Ask for its view **between steps 2 and 3** when the approved design needs new data, a new rule, a change to saved data or a shared component: which layer owns it, what already exists to reuse, what it touches. It answers in at most ten lines on the ticket. The scheduled architect review goes on as usual.

## What a UX agent checks

- **Hierarchy:** the most important fact or action stands out within two seconds; one main action per screen.
- **Grouping:** what belongs together stands together; numbers align so they can be compared.
- **Room:** a large window shows more at once and avoids scrolling; a small one shows the essentials first and puts the rest behind a tab or button. Same order, names and main action in both, and nothing reachable in only one.
- **Reach:** every action with every supported input device; focus is always visible.
- **Text:** short, no jargon, fits in every language and text size; contrast is enough.
- **Fixed elements** the user wants on every screen (listed in the project's docs) stay.

## The UX agent's brief

Keep one standing brief for it outside the repo and point every UX agent at it: this page, the project's look (theme, fonts, icons), its layouts and input devices, the elements the user wants on every screen, the hard cases, where pictures go, and which part it does: *design*, *review*, *weekly round*, or a *full review* of all screens as one whole before or after a big release.

## Older screens

Once a week, one UX agent looks at screens that never had a design, weakest first, a handful at a time, and proposes designs for them. Those follow the same steps from step 2. A screen that is good already is said to be good; no design for its own sake.

## Pictures for the user

One screen per picture at full size, never two stacked in one file; "now" and "proposal" apart, and a close-up of the part it is about.
