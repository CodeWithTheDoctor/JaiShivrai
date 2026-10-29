# Workflow: from script to finished shots

The look test needed about six rounds of user feedback, mostly about things
that a checklist and the right order of work would have caught. This is that
order.

## 0. Plan before pixels: script → shot list → animatic

Polishing a shot that later gets cut or re-timed is the most expensive mistake.
Standard film and animation practice is to lock timing with a rough **animatic**
(timed blockouts + scratch audio) before final art, because rough shapes are cheap
to throw away and polished art is not.

1. **Script:** the narration lines, in English (`docs/PROLOGUE_SCRIPT.md`).
2. **Shot list:** one row per shot: number, story beat, narration line(s), duration, camera (height, angle, move), time of day and light direction, key elements, mood, and transition into the next shot.
3. **Animatic in Godot:** every shot as a *blockout*: flat grey-and-colour silhouettes, the planned camera move, real timing, and scratch narration (or subtitles only). Watch the whole prologue end to end and fix pacing now.
4. **Only then** polish shots one at a time, in order of importance (opening shot first, already done; then the most different mood, e.g. the invasion shot).

## 1. For each shot: brief → references → camera/light → blockout → detail

1. **Brief (5 lines):** what the viewer must feel and understand; the hero element; time of day and light; camera height and angle; how it links to the shots on either side.
2. **References:** search Wikimedia Commons (and the user's photos in `art_src/refs/user/`) for the specific real things (forts, trees, dress, weapons, villages). Make a contact sheet and **write down 5–8 visual facts** before drawing. The user wants things *drawn from* references, never generated or traced.
3. **Camera and light decisions first** (see STYLE_GUIDE): where the eye level is, where the sun is, what is backlit, and the depth order of brightness.
4. **Blockout:** silhouettes and big value masses only. Check composition and depth separation at 1× scale before any texture.
5. **Detail pass:** reuse the generators (`forest`, `haze`, `ridge`, `crown_tpl`, `cloud_layer`, house, palm, the waterfall builder…).
6. **In-engine:** add the motion (parallax factors, drifts, sprites) and capture frames.

## 2. Self-critique checklist (run it before showing the user anything)

Look at a 1× full frame **and** 3–4× zoomed crops of the hero element, the near layer and any water or village:

- [ ] Any single-pixel speckle or large dithered areas? (grain)
- [ ] Any perfectly regular pattern: stripes, grids, equal spacing, identical shapes?
- [ ] Does every rim or outline have a light-logic reason (silhouetted against something brighter, facing the sun)?
- [ ] Do adjacent layers separate in value? Squint: can you tell the near hill from the far one?
- [ ] Is every object drawn for the shot's camera height (tops vs undersides, bowing of curves)?
- [ ] Is every element regionally specific (Sahyadri, Maratha, 1600s), with nothing modern and nothing foreign?
- [ ] Does water read as water (sky reflection, banks, trees lining it), not as a road?
- [ ] Does any ornament or motif look generic? Replace it with a culturally meaningful one.
- [ ] Does every moving thing use the sub-pixel shader? Any stepping in slow moves?
- [ ] Do UI and title overlap or clutter the focal point (e.g. the flag on the crag)?
- [ ] Audio levels: is the ambience under the narration?

Write the critique down honestly, fix it, *then* show the user. Present it as
"here's what I changed and why", and name the remaining weaknesses.

## 3. Showing work to the user

- Launch the game for them (`/Applications/Godot.app/Contents/MacOS/Godot --path .`), and also save the final frame to `art_src/preview/vN_final_frame.png`.
- The user gives feedback with screenshots. Treat each one as a *class* of problem and fix it everywhere, not just in the spot they circled.
- The user welcomes disagreement ("you can contest me"). If physics or art logic says otherwise, explain it.

## 4. Commands

```bash
G=/Applications/Godot.app/Contents/MacOS/Godot            # never /usr/local/bin/godot (breaks .NET)
python3 art_src/make_valley.py                             # regenerate prologue shot 1 layers (~20 s)
python3 art_src/make_title.py && python3 art_src/make_fx.py
$G --headless --path . --import                            # re-import after regenerating assets
$G --path . --always-on-top -- --capture=/some/dir         # saves frames at 1,6,12,18,24,29.5 s, then quits
$G --path .                                                # play
```

`--always-on-top` matters: macOS stops redrawing a covered window, so captures
come out stale without it.

## 5. Scaling to many shots

- One generator script per shot (`art_src/shots/shot_02_invasion.py`, …), all importing a shared toolkit. **Do this refactor first:** move the reusable functions out of `make_valley.py` into `art_src/pixel_toolkit.py`.
- One Godot scene per shot, plus a sequencer scene that plays them in order with cuts or crossfades, timed to the narration.
- Keep each shot's approved frame in `art_src/preview/` as the regression reference.
