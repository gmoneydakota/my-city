---
title: Build and playtest a 3D browser game
tags: game, three.js, physics, playwright, testing
agents: coder
learned_from: 51
related: static-job-page
---
## When to use
A playable 3D game as a single page in `outputs/job-N/`.

## How
1. Use original names, characters and art. Don't copy someone's character or game; say so up front.
2. Step physics at a fixed small timestep (1/240 s). Keep collision to boxes in a spatial hash.
3. Merge static geometry per material and instance props, so the draw calls stay low.
4. Expose `window.__game={update,keys,...}` so a headless script can drive frames and read state.
5. Test with Playwright: `npm pack three@<version>` and `page.route` the CDN URL to the local copy.
6. Check physics against numbers (free fall, terminal speed, pendulum period), then read screenshots.

## Gotchas
- A test that "presses" a toggle key twice without releasing it does nothing the second time.
- Ground friction can pin a player who is hanging on a rope; skip it while a line is held.
