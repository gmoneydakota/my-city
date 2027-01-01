# Kestrel: Harbor City

An open-city swinging game in one page. You play Kestrel, an original courier hero
(not Spider-Man, which is Marvel's), in a New York-style city of our own.

## How to play
- Open `index.html` in a desktop browser, or `https://gmoneydakota.github.io/my-city/outputs/job-51/`
  once this is on the default branch. It needs internet the first time (three.js from a CDN).
- Press **Play**. Run (`W`), jump (`Space`), hold `Q` or the left mouse button to swing.
  Let go on the way up, then hold `E` or the right button.
- `Shift` reel in, `X` pay out, `C` dive, `F` zip, push into a wall to climb, `T` assist,
  `N` day / golden hour / night, `R` reset, `H` help. Touch screens and gamepads work.
- Fly through the gold rings for a timed run. Best time is saved in your browser.

## What is physically modelled
- Gravity 9.81 m/s², air drag (about 44 m/s terminal, about 70 m/s diving), 75 kg body.
- Lines are elastic fibre: they pull and never push, stretch about 1.5% under body weight,
  sag when slack, take time to reach the wall, bend around building corners and fall when released.
- Lines only stick to real surfaces within 90 m. Reeling in stalls above 3.2 kN.

## Where it bends reality
- Air steering and leg pumping are stronger than a real person could manage.
- **Swing assist** (on by default, `T` to turn off) shortens the line so you clear the street,
  bends your path toward where you look, and hops you off the ground when a line catches.
- The climbing, jump height and survivable impacts are superhero-level.

## Limits
Graphics are a stylised browser render, not photoreal. Buildings are box shapes, and the
skyline across the rivers is scenery only.
