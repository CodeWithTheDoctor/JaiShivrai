# Jai Shivrai — Style Guide (art bible)

Everything here was learned through rounds of the user's feedback on the
prologue look test. Follow it before drawing anything. The approved reference
frame is `art_src/preview/v6_final_frame.png`.

## The bar

- The look should make a Maratha's heart swell for Swarajya: grand, lush, reverent.
  The touchstone for mood is *Ghost of Tsushima*, but the place is **Sahyadri / Bharat**.
- Pixel art, but **"hi-bit"**: crisp pixel clusters, plus smooth modern light,
  gradients and motion. Never "grainy".
- Accuracy matters to the audience. The user will catch generic or wrong
  details, such as a pine instead of a banyan, or a European castle tree.

## Hard rules (each one was a real mistake)

| Don't | Do instead | Why |
|---|---|---|
| Random single-pixel speckle; ordered dithering over large areas | Clean clusters of flat colour; smooth alpha for sky, mist, rays and haze | v1 looked "grainy" |
| One flat colour per face; boxy trapezoid mountains | Silhouette first, then planes, spurs, cliff bands and forest texture | "Doesn't do justice to the Sahyadri" |
| Perfectly regular patterns (even stripes, grids, equal spacing) | Vary width and spacing and break lines up with noise | Read as fences, beehives, tea plantations, carpets, geodesic domes |
| A uniform 1px rim/outline on every edge | Rim light only where an edge is silhouetted against brighter sky or haze, broken across treetops, fading with distance from the sun | "The yellow outline" |
| Lighting every layer the same | Decide the light first. Backlit = near layers darker and cooler, far layers lighter and hazier | "Can't tell which hill is which" |
| Drawing things in flat elevation | Decide the camera height first: below eye level you see tops; above it, undersides. Curves bow accordingly | The crag "angle" question |
| Generic or foreign elements (pine-like trees, grey European ranges) | Regional specifics from reference photos: banyan, Konkan or Deghar village, basalt, monsoon green | "Not a tree you'd find in Satara" |
| A symmetric sunburst | Few, irregular, soft rays | Reads as the Japanese rising-sun flag |
| A water ribbon with a uniform dark border | Water mirrors the sky (brightest ribbon in the scene), irregular banks, **trees lining both banks** | Rivers kept reading as roads |
| Generic ornaments (diamonds) | Culturally meaningful motifs: dhal, talwar curve, Devanagari shirorekha | "AI-sloppy" |
| Snapping slow-moving layers to whole pixels | The sub-pixel shader on everything that moves (`shaders/smooth_pixel.gdshader`) | Parallax and title "jitter" |

## Lighting and camera (decide these before drawing a shot)

1. **Sun position and time of day.** The prologue look test is dawn, with the sun behind the fort, right of centre.
2. **Backlight logic:** faces toward the camera are in shadow; the haze between layers glows. Brightness by depth (light to dark): far ranges → hero mountain → foothills → foreground silhouettes.
3. **Camera height:** the look test sits roughly at machi level. The valley is below eye level (we see roofs and terraces from above); the balekilla crag is above it (no top visible, ledges bow upward).
4. **Aerial perspective:** blend toward the haze colour with distance and with depth below each ridge (`haze()`).

## Palette notes (look test)

- **Sky (shader):** zenith `#28204e` → violet `#70406e` → rose `#e27868` → horizon gold `#ffd696`. Pre-dawn version in `shaders/sky.gdshader`.
- **Haze:** `#cfcabc`.
- **Monsoon greens:** hero `#24482e / #2f5a34 / #3f7238 / #5a903e / #7fae4a`; grass clearings `#a2cc56`.
- **Basalt:** `#34323c / #45424c / #5a5560`, rim `#c49a78`, cracks `#24222a`.
- **Bhagwa (saffron):** `#f2861e`, dark `#c05e16`, light `#ffb050`.
- **Gold (title):** `#461e0e → #7a4016 → #b06c22 → #e2a038 → #face6e → #ffeebe`.
- **Village:** roofs are dark weathered tile `#4e3c36 / #5c463c / #6a4c3c`, lit hip `#8e7262`; walls lime-white, ochre and laterite.

## Element recipes (all in `art_src/make_valley.py`)

- **Sahyadri fort mountain:**
  - a forested body (`forest()`) with spur shading radiating from the summit;
  - 2–3 broken basalt cliff bands with moss lips;
  - an irregular basalt crown (balekilla), drawn with volume and backlit;
  - walls with round burujs along the machis, the Bhagwa flag on top;
  - tiered waterfalls (drop → splash → cascade) with smooth spray.
- **Far ranges:** smooth planes (no crown texture, which reads as grain at distance), a soft treeline edge, aerial-perspective haze, clouds draped over them.
- **Clouds:** translucent streaky stratus in blue-grey, warm only near the sun, drifting slowly.
- **Valley:**
  - enclosed by forested foothills on both sides (never a mountain alone on a plain);
  - contour terraces that grow taller toward the camera, a few flooded plots mirroring the sky;
  - groves, and a river with trees on both banks.
- **Village (gaon, 1600s):**
  - a dense cluster against a hill foot, mostly dark hipped roofs seen from above with short wall strips;
  - mango trees and coconut palms between the houses;
  - a temple in a walled stone courtyard by the river, with a **deepmal**. No modern tarps or paint.
- **Banyan (vad):** a massive trunk of fused, twisted root-columns converging upward, pale grey-tan; curtains of reddish-brown aerial roots; a lush dome canopy built from leaf clumps.
- **Title:** gold metal pixel lettering with a bevel and a Devanagari-style headline bar, "॥ जय शिवराय ॥" above, dhal ornaments, and a curved talwar in the menu version (`art_src/make_title.py`).

## Characters (agreed in session 2; reference: `art_src/preview/poc3d_v7_sheet.png`, `poc3d_v7_walk.gif`)

The user's verdict on v6: "drastically better". The look and the rules that got there:

- **Method:** jointed 3D figures built by code in Blender (`art_src/characters3d/build_maval.py`),
  rendered without anti-aliasing as raw passes (material ID, normal, depth, part group); the pixel
  look is made in numpy (`shade.py`). Not hand-drawn sprites; not AI.
- **Realistic proportions** (~7.3 heads), seen from any angle: three-quarter views, turnarounds,
  dramatic angles. Not flat side views. ~137 px tall for a medium-wide shot at 960×540.
- **Simple shading, crisp borders.** Three tones per material (shadow, base, light) from the surface
  normal only. **No realistic cast shadows** on characters ("the person doesn't need that much
  realism"); they stacked into dirty dark spots. The darkest tone is reserved for lines.
- **Lines:** the silhouette, plus a line on the farther part wherever one body part overlaps another
  (sleeve over shirt, pheta over skin, arm over sash). Soft lines (in the shadow tone) for folds such
  as the pheta's wrap bands. **No lines on facial features**: a noisy face reads as deformed.
- **Faces:** clean and minimal in body shots (skin, one eye, a brow, the moustache). Emotion goes in
  close-ups drawn at a much larger scale (e.g. T4, Maharaj's moments). The game may be played on an
  iPad (faces are ~4–5 mm on screen there).
- **Motion:** legs from normative clinical gait curves; a smooth step-rate bob (no per-frame
  snapping); arms ~15° forward / ~25° back, trailing the body, elbow bending on the forward swing.
  16 frames per stride at 12 fps. **Cloth is simulated** (skirt, sash end), pinned at the waist and
  pushed by the limbs.
- **Props must read in flat shading:** give them their identifying shape and a contrasting material
  (the dhal needs its dome, brass rim and bosses, or it reads as a bag).
- **Relighting** is a palette re-tint (`relight()`, `TORCH`): night shadows go deep blue-violet, and
  whites go warm cream on the lit side and cool blue in shadow, never flat peach.
- **Gameplay** (if the game has any): the user's Messenger style (style C, black outline).
- **Maharaj:** the **film look**, look 1 "darbar": ivory zari angarkha, saffron-gold **jire-top** (a tall
  cone of spiral wraps leaning back, a knot at the back of the top, a sarpech and plume, pearl swags),
  saffron patka, a red shela over the left shoulder, layered malas with a sun pendant. **A warrior's build**
  (broad, barrel-chested). Rendered at **2× pixel density**: he is the most detailed figure in the game.
  **No glow, aura or halo**: his divinity comes from posture, bearing, the way he walks and speaks.

## Typography

- **Title:** Cinzel Black as the base, rendered aliased, then treated as pixel gold metal.
- **Devanagari:** Yatra One. **Subtitles:** Eczar (wght 600) with a dark outline.
- Narration is in English; iconic Marathi lines may be used, but only once verified against a source.

## Motion

- Slow parallax pans with a smoothstep ease. Factors in the look test: clouds 0.03, ranges 0.04–0.14, hero 0.25, foothills 0.38, valley 0.5, foreground 1.0.
- Flags at 7–8 fps (the user loved these), waterfalls at 9 fps, birds flapping at 5 fps.
- Everything that moves gets the sub-pixel shader, including UI that slides.

## Audio

- Ambience by ElevenLabs sound generation. Keep water and ambience low (about −9 dB); it was too loud at +4.
- Narrator: an older Indian male storyteller voice, "Shiv – Mature Deep" in the ElevenLabs library. On the free plan this must be generated on the ElevenLabs **website** (the API refuses library voices and voice design). The look test plays `audio/narration_01.mp3` automatically if it exists.
