# 2D Game Dev Lessons (Godot + pixel art)

Lessons from two projects. Intentionally incomplete - add to it as new lessons come up.

1. *Castle Messenger* (`~/Desktop/Side_Projects/PixelGameExpriment`): a small Godot 4
   platformer with a hand-drawn character, generated animations and a CC0 castle tileset.
   Reference code there: `art_src/make_player.py`, `art_src/back_view.py`,
   `art_src/make_castle.py`, `scripts/player.gd`, `scripts/main.gd`, `scripts/debug_capture.gd`.
2. *Jai Shivrai* prologue look test (this repo): a 30 s cinematic Sahyadri valley,
   every layer drawn by code from reference photos. Sections 7-9 below; the art rules
   live in `STYLE_GUIDE.md` and the process in `WORKFLOW.md`.

---

## 1. Machine setup (this Mac)

- **Run Godot by its real path:** `/Applications/Godot.app/Contents/MacOS/Godot`.
  `/usr/local/bin/godot` is a symlink. The .NET (mono) build then looks for its
  assemblies next to the symlink and pops up ".NET assemblies not found".
- **The build is Godot 4.5 + LimboAI + .NET.** GDScript works fine.
  - `--headless --editor --quit` crashes on exit.
  - `--headless --path . --import` works. Use it after adding or changing assets.
- **No `timeout` on macOS.** Wrap runs as `perl -e 'alarm 60; exec @ARGV' <cmd>`.
- **The shell exports `CC=/opt/homebrew/bin/gcc-15`, which doesn't exist.**
  Prefix native builds with `CC=/usr/bin/clang CXX=/usr/bin/clang++`.
- **MCP servers (user scope):**
  - `godot` (Coding-Solo/godot-mcp): launch, run, debug output, scenes.
  - `aseprite` (willibrandon/pixel-mcp): drives Aseprite, which was compiled
    from source at `~/src/aseprite/build/bin/aseprite`.
  - Newly added MCPs only load after restarting Claude Code.
  - Aseprite also runs Lua scripts directly: `aseprite -b --script x.lua`.
- **Piskel has no API.** It's useful only as the user's drawing tool. They
  export PNGs and we take it from there.

## 2. Working with the user's art

- **Exported PNGs are usually upscaled** (the Piskel export was 24× per pixel).
  - Find the scale from horizontal run lengths: the most common run is the pixel size.
  - Downsample by sampling pixel centres, then crop to the bounding box.
  - Dump the sprite as an ASCII grid with a colour legend. It makes body parts
    easy to locate by row and column.
- **Animate a single drawing by cutting it into parts** and posing each part per frame:
  - Upper body: shifted for bob and breathing.
  - Arm: sheared for swing, with the gap behind it painted in coat colour.
  - Legs: redrawn from scratch with knee x, foot x and lift, so one straight leg becomes two.
  - Far leg darkened to about 60% for depth.
- **Generate frames with a script** (Python + Pillow), not by hand.
  - Same frame size for every animation, one row per animation on the sheet.
  - Keep the character's centre column and feet row fixed across all frames,
    so switching animations never makes him jump.
- **Look at every result zoomed in (4–6×) and critique it before showing the user.**
  The user explicitly asked for this. Check for:
  - Proportions against the source (arm length, limb width).
  - Silhouettes that read wrongly. Two raised elbows read as "clutching his head";
    straight raised arms read as "rabbit ears".
  - Depth: what should be hidden behind what.
- **Facing has to make physical sense.**
  - Climbing a ladder needs a back view (he faces the ladder), not the side view.
  - Seen from behind, the arms sit between the body and the ladder. Draw them
    first so the back, head and hat hide them; only elbows and gripping hands show.
  - When drawing a new view, build it part by part, back to front. Give each part
    its own 1px black outline, which matches the source style and separates overlaps.
- **Flicker comes from too much change per frame.** At 3× zoom, 1px is 3 screen pixels.
  - Head bob: 1px, only on the footstep beats, never on every frame.
  - Arm swing: ±2px at most, in even steps.
  - Use enough frames that every limb moves one step per frame. Uneven jumps read as stutter.
  - Push every frame through the same drawing path, so "neutral" frames don't
    differ subtly from their neighbours.

## 3. Assets

- **OpenGameArt CC0 packs** can be downloaded directly with `curl`: scrape the
  page for `sites/default/files/...` links.
  - itch.io and craftpix need the browser (the user is logged in to both).
  - Always check the licence and record it in `CREDITS.md`.
- **Many packs are loose pieces, not a grid.** Find each piece's bounds with
  connected components (scipy `ndimage.label`) and crop them into your own
  16px atlas with a script.
- **Check tiles are seamless** by rendering a 3×3 repeat preview before using them.
- **Pixel density:** the castle art is drawn at 2× the character's pixel size,
  because at 1× the doors were shorter than him. That works, but the mixed pixel
  sizes show.
  - Next time, pick the character's height in tiles first (about 2.5 tiles), then
    choose or draw assets at the same density.
- **European castle packs won't fit an Indian setting** (e.g. Maratha hill forts).
  Expect to search specifically or draw custom tiles.

## 4. Godot patterns that worked

- **Display for a platformer** (Castle Messenger): 640×360 viewport, 1920×1080 window
  (an exact 3×), `stretch/mode="viewport"`, `scale_mode="integer"`, nearest filter,
  `snap_2d_transforms_to_pixel=true`.
  - **Caveat:** this snaps everything to whole art pixels, so *slow* parallax and
    sliding UI visibly step ("jitter"). For cinematics use the setup in section 8.
- **Build the level in code from an ASCII map.** The user can edit the map, and
  the tiles and collisions rebuild on Play.
  - The TileSet is built in code: physics layer 0 for solids, physics layer 1 for
    one-way ledges (`set_collision_polygon_one_way`).
  - Create the physics layers and add the atlas source *before* adding collision
    polygons to tiles.
  - Floor tiles get a "cap" variant when the cell above is empty.
- **Ladders are a list of `Rect2`s** plus a feet-point check, not Area2D overlaps
  (the body overlaps the ladder long after the feet clear its top).
  - While climbing, turn off the one-way collision mask.
  - At the top, snap to the ledge and stop climbing.
  - Pressing down while standing on a ladder top starts climbing down through the ledge.
- **Player:**
  - Origin at the feet.
  - Flip with `sprite.scale.x = ±1` (`centered=false` plus an offset).
  - Save the facing direction before climbing and restore it after.
  - Coyote time, jump buffering, jump cut on release, and down+jump to drop
    through one-way ledges.
- **Camera in a low-res viewport:**
  - Position smoothing and horizontal drag margins both make the player wobble
    ±1px on screen while the camera catches up, which reads as flicker.
  - What worked: the camera is a child of the player, locked horizontally, with
    only vertical drag.
- **High refresh rate (the user's monitor is 144Hz):**
  - Physics at 60Hz makes motion step unevenly.
  - Fix used: `Engine.physics_ticks_per_second = DisplayServer.screen_get_refresh_rate()` at startup.
  - Godot's physics interpolation was tried. It forces Camera2D into physics mode
    and wasn't verified to be clean, so it's off.
- **GDScript:** `var x := CONST_ARRAY[i][j]` fails because the type can't be
  inferred from an untyped array. Write `var x: String = ...`.

## 5. Testing without a human

- **`scripts/debug_capture.gd`:** run with
  `Godot --path . -- --capture=<dir>`. It plays a timed script of inputs
  (press, release, teleport), saves screenshots, logs state and quits.
  - Measure problems instead of guessing. For flicker, it logged the player's
    on-screen position every frame; while the camera follows, it must stay constant.
- **Gotchas:**
  - Godot releases held inputs when its window loses focus. A scripted walk can
    randomly stop, so rerun before assuming a bug.
  - `await RenderingServer.frame_post_draw` inside `_process` never resumed here.
    Read `get_viewport().get_texture().get_image()` directly instead; it holds the last drawn frame.
  - Pixel loops in GDScript are far too slow per frame. Save PNGs and analyse them in Python.
- **Re-import after regenerating assets** (`--headless --import`). Kill the user's
  running game before a test run, and relaunch it afterwards so they can play.

## 7. Art lessons from the Jai Shivrai look test (summary - details in STYLE_GUIDE.md)

- **Grain is self-inflicted.** Random speckle and Bayer dithering over large areas made v1
  look cheap. Clean colour clusters plus smooth alpha gradients ("hi-bit") fixed it.
- **Regularity is the enemy.** Even stripes, grids and equal spacing read as man-made
  objects (fences, tents, carpets, domes). Every repeated feature needs varied size,
  spacing and breaks.
- **Light and camera before detail.** Decide the sun position and the camera's eye level
  first. Backlit scenes: near = darker, far = lighter and hazier. Above eye level you see
  undersides, below it you see tops.
- **Regional specificity beats generic.** Draw from real reference photos
  (Wikimedia Commons + the user's own) and list the visual facts first.
- **Water reads as water** only with sky reflection, irregular banks and trees along both banks.
- **Rim light needs a reason:** only on edges silhouetted against brighter sky or haze,
  broken, fading away from the sun. A uniform outline reads as a sticker.
- **Distance needs less texture.** Crown texture on far ranges turned into grain; far
  layers should be smooth planes with a soft edge.
- **Self-critique with zoomed crops** caught most problems before the user did. When the
  user flags one instance, fix the whole class of problem.

## 8. Godot techniques for cinematic 2D

- **Smooth parallax with crisp pixels:** `stretch/mode="canvas_items"` (960×540 art
  resolution → 2× to 1920×1080), no transform snapping, sprites set to *linear* filter with
  `shaders/smooth_pixel.gdshader`. The shader keeps each texel sharp and only blends its
  1-screen-pixel edge, so layers glide at sub-pixel speeds. Apply it to UI that moves too.
- **Smooth sky:** a gradient shader (`shaders/sky.gdshader`) with a `progress` uniform
  blending a pre-dawn palette into a sunrise palette, plus the sun disc and glow.
- **Layered scene in code:** Sprite2D layers moved by `-pan * factor` (+ optional drift
  for clouds), mist as region-repeat sprites scrolling, AnimatedSprite2D from strip
  textures (flags, waterfalls, birds), CPUParticles2D for chimney smoke, additive rays,
  and a modulate tween from a cool night tint to white for the dawn.
- **Text:** Label + FontVariation (variable fonts: set `variation_opentype = {"wght": 600}`).
  Godot shapes Devanagari correctly; Pillow does too with `layout_engine=RAQM`.

## 9. Tooling gotchas (session 2)

- **Captures:** macOS stops redrawing a covered window, so screenshots repeat an old
  frame. Run captures with `--always-on-top`. With `canvas_items` stretch, captures come
  out at window size (1920×1080).
- **zsh:** `rm dir/*.png` with no matches aborts the *whole* command line. Avoid globs
  that may be empty in chained commands. A safety check also blocks `rm` on `$VAR/*`; use
  literal paths.
- **Python art scripts:** numpy-vectorise big loops. Per-pixel Python over 1200×540 is
  fine for a few layers (~20 s total), but crown stamping and terraces are the slow parts.
- **ElevenLabs free tier (10k credits/month):** the API can't use library voices or
  design voices (paid only); premade API voices are American, British or Australian.
  Sound effects generation *does* work on the free plan. Generate narration on the website.
- **Pillow fonts:** set `ImageDraw.fontmode = "1"` for aliased (pixel-crisp) text;
  variable fonts via `font.set_variation_by_axes([900])`.

## 10. 3D-to-pixel characters (session 2)

- **Pipeline:** jointed figure built by code in Blender, rendered with no anti-aliasing (Cycles, 1
  sample, filter 0.01, emission materials) as raw passes: material ID, camera-space normal, depth,
  and a lit pass with real cast shadows (sun angle 0 is noise-free at 1 sample). numpy then does the
  look: palette ramps, rim light, speckle cleanup, silhouette and depth-step outlines. Relighting is
  a palette re-tint, not a re-render.
- **Don't snap the root to the lowest foot vertex every frame.** The lowest point hops heel/toe and
  the body jitters. Plant, then low-pass to the step-rate harmonics.
- **Don't invent gait angles.** Use normative clinical gait curves; invented ones read as "stupid".
- **Overlap rigid pieces generously** (torso into sash, dhoti tops deep inside the skirt). Twist and
  swing open gaps or poke cloth through.
- **Cloth in Blender from a script:** keyframe the cycle several times, step `frame_set` in order,
  and render the last cycle. Never swap materials mid-simulation (it resets the cloth); switch
  passes with a scene property read by an Attribute node (type VIEW_LAYER).
- **Start cloth simulations from the rest pose** the cloth was built around, then animate into the
  pose. Keying the final pose at frame 1 starts limbs *inside* the cloth and it can never recover.
- **Test clipping in 3D:** after the simulation, `BVHTree.FromObject(cloth, depsgraph).overlap(...)` per
  object gives exact intersection counts. Far better than squinting at renders.
- **Small faces need designed pixels:** at ~16 px a face built from 3D spheres reads as an emoji. Project
  face anchors to the screen per frame and stamp hand-designed eyes and brows (front/3-4/profile).
- **Aseprite MCP (pixel-mcp) is stateless per call:** selections and the clipboard do not survive between
  calls. Use one `aseprite -b --script` Lua script for multi-step edits (Image:getPixel/drawPixel, layers, saveAs).
- **Measure, don't eyeball:** per-frame head-top and foot-bottom pixel rows; a debug render that
  colours each piece by its joint finds clipping in one shot.

## 11. Not learned yet (open questions)

- Audio: music, SFX, footsteps synced to the walk frames.
- Enemies, combat, hit and death feedback, respawn.
- Dialogue, cutscenes, title and end screens: needed for a story-driven short game.
- Exporting a playable build (macOS app, web) and the .NET build's export templates.
- Whether Aseprite + pixel-mcp beats the Python-script pipeline for character work
  (the environment art so far is all Python + numpy; Aseprite hasn't been needed yet).
- Character art at cinematic quality (Maharaj, Mavlas): the hardest open problem. Needs a
  user-drawn base or extra iteration.
- Shot transitions and a sequencer for a multi-shot prologue; syncing to narration.
- Drawing additional views and poses (front view, attack, riding) consistently
  from one side-view drawing.
- **For a historical game (e.g. Chhatrapati Shivaji Maharaj):**
  - Research the chosen episode carefully and get period details right
    (forts, dress, weapons).
  - Treat the subject respectfully; he is a revered figure.
  - Ask the user which episode and what tone before designing anything.
