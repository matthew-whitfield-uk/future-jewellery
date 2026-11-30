# future-jewellery: agent guide

A silver jewellery line of three pieces. The current direction is one block of silver carrying one bar of light.
Matt decides; agents propose. Read this file, then the task card you were given, before doing anything.

- Full plan (Matt's steering doc): https://claude.ai/artifact/F9KnfHRBeZm4rxR3WSdQnZ
- Snapshot of the plan for agents: `docs/plan.md`
- The design language, which changes as Matt reviews: `spec/design-language.md`
- Index of every work item and its status: `BACKLOG.md`

## How work is picked up

1. Only work on an item whose card in `tasks/` says `status: greenlit` and whose `depends_on` items are all `done`.
2. One item = one branch (`task/<ID>-<slug>`) = one pull request. Do not start a second item in the same session.
3. On starting, set the card to `status: in-progress`. On opening the PR, set it to `status: review`. Matt merging the PR makes it `done`.
4. After any status change run `python tools/build_backlog.py` and commit the regenerated `BACKLOG.md` in the same PR. The card front matter is the source of truth; `BACKLOG.md` is generated.
5. Stay inside the card. If you find work that is needed but not on the card, list it under "Follow-ups" in the PR. Do not do it.
6. Stop at a gate. Gates are Matt's decisions (`docs/plan.md`). Never pass one for him.

Statuses: `proposed` (not approved), `greenlit` (approved, pick it up), `in-progress`, `review` (PR open), `done`, `parked` (not before Gate 3).

The backlog is a plan, not a contract. When Matt's feedback changes direction, propose new cards or changes to existing ones in your PR. New cards start as `proposed`.

## Things agents never do

- Contact a supplier, maker, assay office or anyone else. Draft the message and hand it to Matt.
- Spend money, sign up for an account, register a name, mark or domain, or post anything publicly.
- Edit or overwrite anything in `plasticity/`. Those are Matt's files.
- Use film names, logos, props or quotes (Blade Runner, Prometheus and so on) in file names, copy or designs. They are the mood only.
- Store copyrighted images in the repo. Reference by link.

## Design: guidelines, and Matt's eye wins

The design language lives in `spec/design-language.md`. It is a set of guidelines that is expected to change, not a rulebook. Matt judges by looking, and what he says about a render outranks what the file says.

- **Follow the current direction by default**, so the pieces read as one line.
- **Show, don't argue.** Every design item leads with images. Matt reacts to what he sees, not to descriptions or measurements.
- **Offer a departure.** Whenever an item presents options, at least one deliberately breaks a guideline. Label it as a departure and name the guideline. This is how the language gets tested.
- **Never correct Matt back to the guidelines.** If he asks for something, or changes a model in Plasticity, that breaks a guideline, do it and treat it as evidence the guideline is wrong.
- **Let the language learn.** After each review, work out what the feedback implies and propose the edit to `spec/design-language.md` in the same PR, with a change-log line. If he killed every thin-edged option, the minimum edge goes up. Matt approves by merging.
- **Only four things are fixed:** makeable, wearable, hallmarkable, and clean of other people's marks. They are listed in the design language file. Everything else is taste and can move.
- **Do not rebuild old models** when the language changes unless asked. Record the language version each model was built against.

## Model rules

- Units are millimetres. Sterling silver (925) density is 10.36 g/cm3, defined in one place and imported everywhere.
- Every model change regenerates its STEP, STL, GLB, `weight.json` and renders in the same PR. Never commit a model without its weight.
- Values in `spec/params.yaml` are defaults. A piece may override any of them with a one-line reason.
- Checks that enforce a fixed constraint fail the build. Checks against a style guideline only warn.
- **Master file rule.** Until Gate 1 the code in `models/<piece>/` is the master and any variant can be regenerated from parameters. After Gate 1 Matt's export in `plasticity/<piece>/` is the master for that piece: agents measure, check and render it, and change geometry only by listing changes for Matt or when a card says otherwise.
- Every piece sold will weigh more than 7.78 g, so every piece needs a hallmark. Keep a flat hidden zone for it.

## What a pull request contains

- The task ID and one sentence on what now exists.
- For design items: the renders first and inline, then a weight table, then what changed and why in plain words.
- For design items: any edits to the design language that the last round of feedback implies.
- For research items: the summary, with every fact linked to its source and the date it was read. Mark estimates as estimates. End with "What Matt must do" and "Questions for a professional". Research is orientation, not legal or tax advice. Jurisdiction is the UK unless the card says otherwise.
- **The decision**: the single choice the card hands back to Matt, with your recommendation.
- Follow-ups you noticed but did not do.

## Layout

```
CLAUDE.md       this file
BACKLOG.md      generated index of all items
tasks/          one card per item (source of truth for status)
docs/           plan snapshot, gate records, process notes
spec/           design-language.md (living), params.yaml (B1)
references/     reference board, links only (B2)
models/         per piece: script, STEP, STL, GLB, weight, renders
plasticity/     Matt's exports; master after Gate 1; agents read only
feedback/       Matt's review and wear notes, per piece and round
research/       research summaries (workstream A, B8)
makers/         maker list, quote packs, draft emails (workstream C)
costs/          cost model and quotes
viewer/         browser 3D review page (B6)
tools/          scripts: pipeline, checks, backlog builder
```
