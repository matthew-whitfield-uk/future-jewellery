# future-jewellery

A silver jewellery line of three pieces: one block of silver, one bar of light. Agents design and iterate; Matt steers and decides.

- **What to work on:** [`BACKLOG.md`](BACKLOG.md) lists all items and their status.
- **How agents work here:** [`CLAUDE.md`](CLAUDE.md).
- **How a design gets reviewed and revised:** [`docs/design-loop.md`](docs/design-loop.md).
- **The design language:** [`spec/design-language.md`](spec/design-language.md). Guidelines that change as Matt reviews, with a change log.
- **The plan:** [`docs/plan.md`](docs/plan.md) is the snapshot agents read. The full steering doc is at https://claude.ai/artifact/F9KnfHRBeZm4rxR3WSdQnZ.

## Greenlighting

Nothing runs until its card says `status: greenlit`. To approve an item, either tell the agent session ("greenlight B1, B2 and B5a") or change `status: proposed` to `status: greenlit` in the card under `tasks/` and run `python tools/build_backlog.py`.

Each greenlit item comes back as one pull request. Merging it marks the item done and unlocks what depends on it.
