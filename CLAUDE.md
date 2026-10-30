# Jai Shivrai: Return of Jawali

A very short narrative pixel-art game (proof of concept) about Chhatrapati Shivaji
Maharaj's 1656 campaign to take Jawali. English narration, with iconic Marathi lines
where verified. The appeal is the visual aesthetic and the animation: "make a Maratha's
heart swell for Swarajya". Engine: Godot 4.5 (.NET + LimboAI build), GDScript.

Read these before doing any art or shot work:
@STYLE_GUIDE.md
@WORKFLOW.md
@GAMEDEV_LESSONS.md

## Working with this user

- They give visual feedback with screenshots and are (rightly) picky. Critique your own
  output with zoomed crops *before* showing it (checklist in WORKFLOW.md). When they flag
  one instance of a problem, fix the whole class of problem.
- They want art **drawn by code from real reference photos**. *Updated in session 2 for Maharaj:* the user
  said "do what you must… you can trace stuff if you need". AI-generated images the user supplies may be
  used as design targets and traced where that helps (e.g. `art_src/refs/inspo_film/maharaj_target_portrait_34.png`). Search Wikimedia Commons; their own references are in `art_src/refs/user/`,
  past feedback screenshots in `art_src/refs/feedback/`.
- They welcome pushback ("you can contest me"): argue from light, camera and physics logic.
- Free tools only (no paid assets or services).
- When asked to "open the game": `/Applications/Godot.app/Contents/MacOS/Godot --path .`
  (never `/usr/local/bin/godot`; that path triggers a .NET error popup).

## Current state (end of session 1)

- **Approved:** the 30 s prologue look test (shot 1, golden-age Sahyadri valley at dawn).
  Reference frame: `art_src/preview/v6_final_frame.png`. Scene: `scenes/prologue.tscn`
  + `scripts/prologue.gd`. Art: `art_src/make_valley.py` (all layers), `make_title.py`
  (logo), `make_fx.py` (rays). Shaders in `shaders/`.
- **Story outline:** the user's 8 story cards are in `docs/story_cards.png`. The prologue
  goes: golden Bharat → invasions → "not black and white" → Shahji Raje's dream of
  Swarajya → birth of Shivaji → years later, the march on Jawali (More betrayed Maharaj and
  sheltered fugitives) → the game: the strategic winning back of Jawali.
- **Audio:** `audio/dawn_ambience.mp3` (ElevenLabs SFX). Narration not recorded yet: the
  user generates it on the ElevenLabs website with the "Shiv – Mature Deep" voice and
  saves it as `audio/narration_01.mp3` (auto-plays). The API key is in `.env` (never
  commit). The free plan cannot use library voices through the API.
- **Character:** the user's "Messenger" sprite (`art_src/refs/user/messenger_character_original.png`)
  may become the Maval scout once restyled (pheta, angarkha, sash, dhoti, mojari).
  The user hasn't confirmed yet.

## Decisions made (session 1, end)

- **History:** follow the tradition where Chandrarao More betrayed Maharaj and sheltered
  fugitives, so Maharaj had to fight him. (Still verify any quoted Marathi line before using it.)
- **Scout:** restyle the user's Messenger as a Maval scout (pheta, angarkha, waist sash,
  dhoti, bare feet or mojari). Approved.
- **Birds** in the look test: the user likes them. Keep them.
- **Maharaj's design:** research many depictions (period portraits, films such as Tanhaji,
  Har Har Mahadev, Farzand and Chhaava, and any existing sprites), then propose 2–3 sprite
  style options at different sizes and **agree an art style with the user before animating**.
  Getting on the same page is the priority.
- **Narration** comes last.

## The prologue sequence (user's plan: `docs/prologue_sequence.png`)

1. **Peace:** sky view of golden-age Bharat (= the approved look test) → women going to
   the river for chores → children running and climbing trees → medium close-ups of tools
   at work → men farming.
2. **Terror:** an explosion or cannon fire destroys a structure → horsemen approaching
   (soldiers' uniforms and flags: verify historically, don't assume "green") → quick shots
   of fires; a woman on the ground surrounded by horsemen (handle tastefully, by
   implication); the camera tilts up to a fiery orange sky with smoke → close-up of a hand
   on a throne, pulling out to the invader general on it, soldiers beside him → blackout.

Notes for planning it:
- It needs many *people* (women, children, farmers, soldiers, horses, the general). Character
  animation is the hardest and slowest art here. Prefer wide shots with small figures (cheap,
  readable, elegant) and keep true close-ups to a few (tools, the hand on the throne).
- Reuse the approved valley set from new angles wherever possible.
- The user's own story card says "not everything is black and white". Keep the villainy
  grounded rather than cartoonish. Agreed: a satisfied look ending in a *subtle*, slightly evil smile.
- Context: Jawali's More was an *Adilshahi* (Bijapur) vassal. The prologue's invaders are
  the general Sultanate/Mughal era, so check which power each shot depicts.

## Next steps (agreed direction)

1. ~~Turn `docs/prologue_sequence.png` into `docs/PROLOGUE_SHOTLIST.md`~~ **Signed off (session 2)**,
   with a shot tracker at the top (update it as shots move through the stages). Decisions D1–D7
   are recorded at the end of that file (unnamed invader commander, Terror at night with torches,
   title at the end of the prologue, temple ringed by fire but never shown destroyed).
   The repo is under git since session 2 (branch `main`, no remote yet).
2. **Character style agreement** (Maharaj + the scout restyle + one villager): research,
   style options, the user picks. This decides the cost of every people shot.
   **Session 2:** v1 options (A diorama, B hi-bit, C Messenger) were rejected for cinematics. Agreed:
   **Blasphemous-like realistic "pseudo-3D" pixel art with smooth 12 fps animation**, made by posing
   3D models in Blender and rendering them to pixel art with a code clean-up pass. C (Messenger
   style) is for gameplay, if any. Maharaj in the **film look** (saffron). Details and the user's
   exact words: `docs/CHARACTER_STYLE.md`.
   **Done (session 2):** the Maval proof of concept went through v1–v7 and was approved ("drastically
   better"). The character rules are now in STYLE_GUIDE.md (section "Characters"). Code:
   `art_src/characters3d/` (`build_maval.py` = Blender figure + walk + cloth; `shade.py` = pixel look;
   `sheet.py` = preview sheet + GIF). Run:
   `Blender -b --factory-startup -P art_src/characters3d/build_maval.py -- <out> walk|turn`, then
   `python3 art_src/characters3d/sheet.py <out> <preview_dir>`.
   **Next: Maharaj in the film look** (research first, agree a design with the user, then model).
3. Refactor the reusable generators out of `make_valley.py` into `art_src/pixel_toolkit.py`.
4. **Animatic:** every shot as a rough blockout with timing, in a sequencer scene. Lock pacing.
5. Polish shot by shot (Peace first, reusing the valley; then Terror).
6. Narration (user, ElevenLabs website, or the ElevenLabs MCP after a Claude Code restart).


## HANDOFF (session 2, day 2, latest)

**Maharaj = `assets/characters/maharaj_hero.png`**, made from the user's own pixel-art image (AI art and tracing
are now allowed by the user). The 3D Maharaj (art_src/characters3d) is retired; the user found it awful.
See the last section of `docs/CHARACTER_STYLE.md`. Next: idle and walk poses inferred from the drawing.

## HANDOFF (session 2, day 2) — Maharaj v6 shown to the user

v6 reviewed and shown: `art_src/preview/maharaj_v6_vs_portrait.png`, `maharaj_v6_hero.png`, `maharaj_v6_heads.png`,
`maharaj_v6_turnaround.png`. Details and every fix are in `docs/CHARACTER_STYLE.md` ("Maharaj v6").
Known open: close-ups (the face stamps are sized for game scale; at 4–5x the base-mesh eyes stare and the
brows vanish, so close-ups need their own pass); the arm drape hangs stiff in the standing turnaround.
Next (if v6 is approved): his walk and idle; the close-up portrait.
