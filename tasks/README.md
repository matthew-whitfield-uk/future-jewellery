# Task cards

One file per work item. The front matter is the source of truth for status; `BACKLOG.md` is generated from it by `python tools/build_backlog.py`.

## Front matter

```
id: B5a                     unique; the letter is the workstream
title: Model pipeline
workstream: B               A regulation, B product, C makers, D brand and site
status: proposed            proposed | greenlit | in-progress | review | done | parked
owner: agent + Matt         agent, or agent + Matt when Matt has a hands-on step
wave: 1                     suggested order: 1 to 5, later, any, parked
depends_on: B1, B5a         IDs that must be done first, or none
output: tools/, models/     where the result lands
```

## Body

- **Goal:** one sentence on what exists when the item is done.
- **Inputs:** what to read first.
- **Output:** files or folders the item produces.
- **Done when:** checks Matt can verify in a minute. The PR ticks them off.
- **Matt decides:** the single choice the item hands back.
- **Matt's part:** any hands-on step only he can do.

## Adding or changing an item

Copy an existing card, give it the next free ID in its workstream, set `status: proposed`, and run the backlog builder. New items are never greenlit by an agent.
