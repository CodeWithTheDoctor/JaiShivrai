# Character style (step 2): research and options

**Status: v1 options REJECTED; new direction agreed (session 2), proof of concept next.**

## User's verdict on v1 (session 2)

- **A and B "look pretty horrible."** C (their Messenger, restyled) was the best of the three.
- **Gameplay** (if the game has any controllable play, still undecided): **C** style.
- **Cinematic prologue:** something more realistic and "pseudo-3D": 2D pixel art that shows
  different perspectives and has volume (three-quarter views, dramatic angles), not flat side views.
  Closest reference: **Blasphemous** (hand-drawn pixel art, realistic anatomy, dramatic angles and
  heavy shadow), **but with real, smooth animation** instead of frame-skipping.
  *The Last Night* is "way too hardcore" (it is 2D sprites in a 3D-built world, the opposite of what
  the user wants). Wide shots may still use a smaller, zoomed-out version.
- **Maharaj:** the **film look** (saffron), not the white jama of the period portraits.
- **Agreed method to test:** build simple 3D models in Blender (installed; scriptable through Python),
  pose and animate them, render them at low resolution, then clean up in code (a locked palette,
  sharp shadow shapes, selective outlines) so they read as pixel art, not 3D. Characters at
  **12 fps** with full in-betweens; camera and FX smooth. Risk to watch: the "plastic 3D" look.
Sheet: `art_src/preview/char_styles_v1.png`. In-scene scale test: `char_styles_v1_in_scene.png`
(+ `_zoom.png`). Generator: `python3 art_src/characters/make_style_sheet.py`.

## References (Wikimedia Commons, in `art_src/refs/set4_characters/`, sources in `sources.txt`)

| Reference | What it gives us |
|-----------|------------------|
| Portraits of Shivaji Maharaj from his lifetime (British Museum c. 1680–87; Rijksmuseum c. 1675–85, two) | His face, turban and dress |
| *The Siege of Daulatabad, 1633* (Padshahnama) | A Mughal army in the Deccan: soldiers' dress, standards, horses |
| *Surrender of Udgir fort, 1636* (Padshahnama) | A Deccan fort, cannon, army camp |
| *Mahratta Women of the Konkan*, *Mahrattas of the Dekhan*, *A Mahratta Chief* (photos, 1855) | Everyday Maratha dress (later than our period, but the drape of the nauvari and pheta changed little) |

## Visual facts (draw from these)

1. **Maharaj (all three portraits agree):** seen in profile; a rounded turban with a black heron
   plume (kalgi) and a jewel or pearls at the front; long sideburns joining a **pointed beard** and
   moustache; an aquiline nose; a pearl earring.
2. **His dress:** a long **white jama** (striped or floral) to below the knee; a **dark sash across
   the chest**; a dark waist sash (patka) with gold; a sword at the hip, his hand resting on the hilt.
3. **Mughal army, 1633:** **no uniforms.** The jamas are green, red, white and yellow, with white or
   striped turbans. They carry round dark shields with bosses, lances, bows and quivers. The pennants
   are **orange-red and swallow-tailed**, and the horses wear rich caparisons.
4. **Village women:** a **nauvari** (nine-yard saree) tucked between the legs, ending at mid-calf;
   the pallu over the left shoulder, falling down the back; a short-sleeved choli; the hair in a bun
   at the back; bare feet; bangles; a nose ring (too small to show at sprite size).
5. **Village men:** a wound **pheta** with a tail; a white dhoti tucked at the back (kaccha); a shawl
   (uparne) or a short jacket; bare feet.

Not done yet: films (Tanhaji, Har Har Mahadev, Farzand, Chhaava) and existing Shivaji sprites. Film
stills are copyrighted, so they are for discussion only, never something to draw from.

## The three options (same three characters, all facing right)

| | A "Diorama" | B "Hi-bit" (recommended) | C "Messenger" |
|---|---|---|---|
| Height | ~24 px | ~40 px | ~80 px |
| Outline | none | 1 px, coloured from each material's darkest shade, lighter on the sunlit side | 1 px black |
| Tones per material | 3 | 4–5 | 2–3 (from the user's drawing) |
| Face | a dot for the eye; the beard as a shape | eye, nose, beard and moustache read | full features |
| Cost to animate | lowest (4–6 frames, small) | medium | highest (big, many pixels per frame) |
| Fits the environment art | yes, but faces vanish at real size | **yes: no hard line, the same "hi-bit" clusters** | no: the black line reads as a sticker on the outline-free world |

Why B: the environment has no outlines anywhere (STYLE_GUIDE: rim light only where there's a reason).
A coloured selective outline separates a figure from the busy green without the sticker look.
At 40 px a face still reads, which matters for Maharaj. And 40 px figures are affordable to
animate across the prologue's many people shots. The same rules then scale: wide shots draw the same
style at fewer pixels, and the T4 close-up draws it at more.

## Known weaknesses of v1 (my own review)

- **The heads are big** (about 4.5 heads tall). That's friendly and readable, but less heroic than
  the Ghost of Tsushima touchstone. Option: keep B's rules and lengthen adults to about 6 heads
  (48 px).
- **Maharaj's near arm** is only a shading line on white; it needs one more value step.
- **Lighting:** the sprites are lit for daytime, sun upper right. In the backlit dawn frame they look
  too bright. Each shot will need a palette shift (a dawn, dusk or torchlight version), done by
  palette swap, not by redrawing.
- **C** keeps the user's body and face; only the pheta, the colours, the sash and the dhoti are new.
  Its silhouette (a big head, a long single leg) is still the platformer drawing.

## 3D → pixel proof of concept v1 (session 2)

Code: `art_src/characters3d/build_maval.py` (Blender, `-b --factory-startup -P ... -- <out> walk|turn`)
renders raw passes (material ID, camera-space normal, depth) without anti-aliasing;
`shade.py` does the look in numpy (5-tone palette ramps per material, a key light and a rim
light, speckle cleanup, silhouette and depth-step outlines, `relight()` for torch or dusk);
`sheet.py` makes `art_src/preview/poc3d_v1_sheet.png` and `poc3d_v1_walk.gif` (12 fps).

- **Proves:** any angle from one model (8-view turnaround), a smooth 12-frame walk for free, crisp
  pixels with no 3D blur, and relighting the same frames for torchlight.
- **Not yet at the Blasphemous bar:** the figure is a mannequin built from primitives (boxy torso,
  stick limbs, ball hands, rigid cloth). The next quality steps: a proper sculpted body mesh, cloth
  with folds (or Blender cloth simulation), real hands, and more pixels for close shots. Then
  hand-painted detail passes on key frames, plus a darker, richer palette.

## Proof of concept v2 (session 2, reviewed)

`art_src/preview/poc3d_v2_sheet.png`, `poc3d_v2_walk.gif`. Changes, aimed at the user's three notes:
- **Shadows:** Blender renders a lit pass with real cast shadows (sun with angle 0, one sample,
  noise-free); shade.py turns it into bands. Shadows lean cool and highlights warm (`PAINT`).
- **Walk:** a procedural gait (`leg_pose`): heel strike, loading, push-off, mid-swing knee flexion,
  with the hip leading. `plant()` drops the root so the lowest foot touches the ground, so the bob
  comes from the legs.
- **Clothes:** lofted shapes (`tube()`) with fold ridges: a V-shaped torso, a flared angarkha skirt,
  a baggy folded dhoti, front pleats, a hanging sash end, loose sleeves, calves, thumbs.

Remaining: a thin white notch at the hem mid-stride (reads as the angarkha's side slit); torchlit
whites go flat peach (the relight needs work); faces are small and dark at this size; the arms are thin.

## Proof of concept v3 (session 2): fixes for the user's v2 feedback

The user on v2: "jittery… bobbing up and down", the arms and legs move "weird", the arms look
"cylindrical", the face isn't visible, and "the torso seems to be flying above the waist… a gap".
- **Bob:** v2 re-planted the lowest foot vertex every frame, so the root hopped as the lowest point
  switched between heel and toe. v3 plants once per frame, then keeps only the step-rate harmonics
  (`smooth_bob`). Measured: the head moves 0–1 px per frame, 2 px total; the feet stay within 1 px of the ground.
- **Legs:** driven by normative clinical gait curves (sagittal hip/knee/ankle vs % of cycle,
  Winter/Perry shape: hip +30 at heel strike, knee 60 mid-swing, ankle -18 at toe-off), scaled 0.85.
- **Arms:** a deltoid cap, a bell sleeve with folds, a muscled forearm, a wrist joint, a flat hand
  and thumb. Each arm swings opposite its leg, trailing 7% of the cycle; the elbow bends on the
  forward swing; the hand drags behind.
- **Torso gap:** the chest shape now overlaps down into the sash.
- **Face:** the key light is lower and further forward, so the pheta no longer shadows the face; the camera is more side-on (-68 deg).
- **Frames:** 16 per stride at 12 fps (about 1.3 s, a measured walk).
- **Hem notch:** found by a debug render (colour each cloth piece by its joint): the near thigh's
  dhoti tube rose through the skirt. The tube now starts lower and narrower.

## Proof of concept v4 (session 2): arms and cloth physics

The user on v3: "the legs are actually fine". The arms "just move forward and come back to the same
level as the torso… artificial", and "his hands are going through the shirt… the shirt would move,
there would be some physics."
- **Arm swing:** now about 15 deg forward and 25 deg back (it was ±12), mapped from the hip curve,
  so the hand passes behind the hip. The arms were tilted slightly *inward* (a sign bug), so the
  hands passed through the flared skirt; they now hang 9 deg outward.
- **Cloth:** the angarkha skirt and the sash end are Blender cloth simulations, pinned at the waist.
  Legs, arms and torso collide with them. The walk is keyframed three times; the cloth simulates
  all three; the third cycle is rendered (the cloth has settled). Verified: skirt vertices move 3–8 cm
  (3–6 px) per stride; the front hem kicks out on the forward stride and falls back in at passing.
- **Passes without resetting the cloth:** one switchable material per piece (`pass_mat`, read
  through the scene property `pass_mode` via an Attribute node), instead of swapping materials,
  which resets the simulation.
- **To check:** Blender's camera-space normals have z pointing *away* from the camera (camera-facing
  surfaces have blue ≈ 38), so the rim-light vector in shade.py may light the wrong edges. The key
  light now comes from the lit pass, so this only affects the rim.

## v5 (session 2): simple shading for characters (the user's decision)

The user on v4: the walk "feels a lot more natural", but stacked shadows made spots "extra dark…
looks a little funny", and then: **"the shadows on the person don't have to be that mega realistic…
basic shadows are good enough."**
- **Decision:** characters use simple cel shading, three tones per material (shadow, base, light)
  from the surface normal only. No cast shadows, no rim light. Tone 0 (the darkest) is reserved for
  outlines. Outlines: the silhouette plus big depth steps (> 12 cm, a limb in front of the body).
  A 3x3 majority cleanup gives clean clusters. Realism lives in the environment, light and motion.
- Cause of the dark spots in v4: near-zero cast-shadow pixels were painted with the outline colour,
  plus depth-step lines fired on small steps (cloth folds, the moustache in front of the cheek).
- Fixed: the camera-space normal z is flipped (Blender's +z points away from the camera).

**Faces (my recommendation to the user):** at this size the face is about 12 px, roughly 4–5 mm on an
iPad. Small faces don't hurt engagement (Blasphemous, Hyper Light Drifter, Alto), but *noisy* faces
do. So: clean simplified faces in body shots, and emotional beats (Maharaj, the commander's smile in
T4) as close-ups drawn at a much larger size. **Platform note:** the game may be played on an iPad.

## v6 (session 2): borders between parts, a readable shield, the hand clear of the skirt

The user on v5: "the borders of the character's arm… need more contrast… the sleeve is fading into
the rest of the shirt", the pheta-to-skin "fade is too gradual… needs more bordery stuff", the hand
still seems to clip through the skirt, and the shield "looks like a bag now".
- **Inner outlines by part group:** a 4th pass renders each object's group (`grp` custom property,
  read by an Attribute node of type OBJECT). shade.py draws a line on the farther pixel wherever a
  different group is in front: sleeve over shirt, pheta over skin, arm over sash. Facial features share
  the head's group, so the face stays clean.
- **Shield:** a domed leather face, a brass rim ring and four larger brass bosses. Reads as a dhal
  from behind; the brass rim shows edge-on in the walk view.
- **Hand vs skirt:** the arms hang 12 deg outward (was 9), forearm and hand colliders are thicker
  (2 cm) and the cloth keeps a 1.2 cm collision distance.
- The lit passes are no longer rendered (characters use simple shading).

## Maharaj v1 (session 2)

Render: `Blender -b --factory-startup -P art_src/characters3d/build_maval.py -- <out> turn|walk maharaj`,
then `python3 art_src/characters3d/sheet.py <out> <dir> maharaj`. Previews: `art_src/preview/maharaj_v1_*`.

**References** (`art_src/refs/set5_maharaj/`, sources in `sources.txt`): M. V. Dhurandhar's paintings
(1920s, public domain), where the popular "film look" comes from, plus statue photos (Raigad, Pratapgad).
Film stills are copyrighted, so they are for discussion only. Visual facts used:
1. A tall pagdi / jire-top with a jewelled sarpech at the front and a plume (kalgi).
2. A long pointed beard, an upturned moustache, long sideburns, an aquiline nose, a pearl earring (bhikbali).
3. A long jama with a fitted chest and a very full skirt that flares in motion; full sleeves.
4. A wide patka (gold/saffron) with long ends hanging at the front.
5. Red churidar and red-gold mojari with curled toes; strands of pearls; a talwar at the hip.
6. The film look: saffron dominant, and the chandrakor tilak.

**Build:** the same skeleton, walk and cloth as the Maval. The jama skirt and both patka ends are
simulated cloth; the turnaround also lets the cloth settle (30 frames) before rendering. The sword
hangs outside the jama. Colour options from one render: **A** ivory jama, **B** full saffron jama
(saffron jire-top and a gold-saffron patka in both).

**Iterations before showing the user:** v0 read as a dress (a rigid cone) with a gnome-hat jire-top and a
candle-like plume; the pearl loops looked like headphones; the sleeves were elbow length. v1 fixes:
cloth-settled skirt with deeper folds, a rounder crown leaning back with a knot, a swept-back plume,
no face loops, full sleeves, the beard on the jaw only (the face was a dark blob), wider and stiffer
sash ends (they broke into gold flecks), the sword outside the jama (it was poking through).

**Open:** the jire-top's exact shape (the real jire-top has a distinctive profile; the user may have a
reference); the chandrakor is only 1 px at this size; the front-view sash ends are still slightly broken.

## Maharaj v2: grand (session 2)

The user on v1: "the jire-top needs to be much more grand. Overall the character needs to look a lot more
grand, almost divinely… I'm okay with other characters not having very good graphics, but Maharaj's
needs to be divine, really extremely good and detailed. Almost as if he's an avatar of God himself."
They shared five film stills (`art_src/refs/inspo_film/`, git-ignored: copyrighted, discussion only).

**Visual facts from the user's references:** a pagdi much bigger than the head, with crossing bands and
gold zari stripes (saffron, or red-gold), a red turra fan and a gold tassel; a full broad beard, a big
curled moustache, curly hair to the shoulders, gold hoop earrings with a pearl drop, a bold red
chandrakor; many layered malas to the waist (pearls, gold beads, kavdi) and a gold sun pendant; an ivory
angarkha with zari buttis, the diagonal wrap edged in trim, a hem border; a wide striped patka with
hanging ends; a red brocade shela; an ornate gold hilt and a red scabbard; a war version with a
char-aina and the Bhagwa flag; always lit like a deity (back glow, fire, embers).

**What changed in the pipeline:**
- `maharaj.py`: his own module (exec'd by build_maval.py when the character is maharaj).
- **2× pixel density** for Maharaj only (336 px render, figure ~290 px), so pearls and zari can exist.
- **Pattern channel** (green of the ID pass): zari stripes, buttis, trim borders, drawn in Generated
  coordinates so they fold with the cloth; shade.py paints them gold / trim; lone pixels are dropped.
- **Two-bone IK** (`ik_arm`): hands placed on targets (the sword hilt, the hip, the flagpole).
  Guessed joint angles gave a scarecrow.
- **Hero mode**: pose, settle cloth (and the flag in a wind field) for 40 frames, render hero/front/side.
- `divine.py`: gold rim light (back-lit edges only), a soft wide aura, a prabhamandal (a soft disc of
  light behind the head, with a few faint uneven rays; not a thin ring, not a sunburst), embers,
  and the options board `art_src/preview/maharaj_v2_options.png`.

**Mistakes fixed on the way:** guessed arm angles (scarecrow, then a fist over the belly) → IK;
scabbard fittings floating; the scabbard colliding with the skirt and tearing a flap; patka ends as thin
tubes shredded under simulation → flat ribbons, and solidified ribbons exploded (collision distance >
thickness) → single layer; the flagpole followed the forearm (horizontal) → planted pole; the
aura read as a uniform yellow outline → wider and softer; the halo read as a European saint's ring → filled
prabhamandal; a plume like a candle → removed.

**Known weaknesses:** the face is small and dark at full-body size (it needs a close-up for divinity);
the char-aina reads as a grey box; the flag is small and limp; the zari reads as fine sparkle.

## Maharaj v3 (session 2): the user's decisions on v2

The user: "None of the jiretops look like Shivaji Maharaj's jiretop" (refs `art_src/refs/inspo_film/jiretop_inspo_10-12`).
"All of them look too skinny. This man was a warrior, mate." "I like look 1. But the shela hasn't been
put around him accurately." "Divine wise, no need for B and C. A is fine. **The divinity should be
through posture, looks, the way he walks, the way he talks and commands respect.**"

**Decisions:** look 1 (darbar: ivory zari angarkha, saffron-gold jire-top, saffron patka, red shela).
**No glow, aura or halo effects on him.** Divinity comes from bearing, stance, gait and voice.

**Jire-top facts (refs 10–12):** a tall CONE of spiral wraps that LEANS BACK, each wrap smaller than the
one below; gold zari bands run diagonally across the wraps; a gathered fabric knot sticks out at the
back of the top; a jewelled sarpech (ruby) low on the front with a plume rising from it; pearl strings
swagged across the front; a tassel and plume at the back (ref 12). v2's round domes were wrong.

**Changes in v3:**
- **Warrior build:** a broad barrel chest (`MH_TORSO`), shoulders 0.205 (Maval 0.168), arms ×1.3,
  neck ×1.3, thick thighs and calves, a wider waist and hips. The head keeps its size, so he stands ~8 heads.
- **Jire-top:** a core cone plus 8 stacked, narrowing spiral wraps on a joint tilted back 14°, the
  knot and fan at the back of the top, a gold tassel, the sarpech with ruby, a 5-feather plume, and two
  pearl swags.
- **Shela:** a flat cloth draped over the LEFT shoulder (front panel down the chest, back panel down
  the back), pinned on the shoulder top, simulated so it settles over the body (hero and turn modes).
- **Chandrakor:** a slim crescent arc of tiny beads (a torus read as a red blob next to the eye).
- Previews: `art_src/preview/maharaj_v3_hero.png`, `maharaj_v3_turnaround.png`.

**Next for Maharaj:** a regal walk and idle (upright, measured, the left hand on the hilt), a close-up
bust for emotional beats; the shela still hangs a little stiff; the pearl swags read a bit busy.

## Maharaj v4 (session 2): bigger head, face stamps, hands, charisma check

The user on v3: "Jiretop looks great but too big for his head… his head can be bigger." "His head looks a
bit funny." "Being the main figure of this world and the most righteous, he can have a more detailed face,
unlike all other characters." He must look **charismatic**: "a leader everyone listened to… people tried
so hard to get a glimpse of him… his aura was unbelievable." Also: "defined hands… Maharaj has to be
detailed and well created with respect", and "his garments are overlapping with the shela".
Face references: `art_src/refs/inspo_film/face_inspo_13-19` (git-ignored).

**Face facts from the refs:** intense, steady eyes under heavy upper lids; thick brows set low; a strong
aquiline nose; a long face with strong cheekbones; a full beard groomed to the jaw and chin; a thick
moustache whose tips curl up (17); long wavy hair to the shoulders (14, 16, 18); a red chandrakor, often
with a dot below (16, 17); hoop earrings with pearls; a calm, controlled expression, chin slightly up.

**Changes in v4:** head ×1.15, jire-top ×0.84 and raised so it hugs the head; long hair locks behind the
ears; a beard on the jaw and chin (the cheeks show); a flatter moustache with crisp upturned tips;
**face stamps**: Blender projects face anchors (eyes, brows, tilak, lip) per frame
(`*_face.json`) and shade.py stamps hand-designed eyes/brows/tilak/mouth for front, three-quarter
and profile views, with an occlusion test and a nudge onto the face in profile;
**hands**: a palm, four two-segment fingers, a thumb, a ring, with soft lines between fingers
(generic soft groups now work for any material); the shela narrowed to sit inside the arm, thicker
colliders; the patka ends moved clear of the wider skirt.

**Charisma check (my honest assessment):**
- Working: the silhouette (jire-top, broad warrior frame), the stance (fist on hip, hand on hilt,
  chin up), the richness (malas, zari, shela), the colour story.
- **Not working: the face at full-body size** (~16 px wide). It reads jolly and round, not commanding.
  The moustache arc reads as a smile, and the slit eyes read as squinting. Primitive 3D spheres plus
  stamps can't carry charisma at this size.
- At full-body size the fingers are ~1 px each; detailed hands only pay off in close-ups.

## Maharaj v5 (session 2): the user's v4 defect list, each fixed at its cause

Feedback crops: `art_src/refs/inspo_film/fb_v4_21-29` (git-ignored). Mojari refs 26–28: a fitted, low-cut
slipper, ivory/gold embroidered, a pointed toe whose tip curls up and back like a hook.

| User saw | Cause | Fix |
|---|---|---|
| Things clipping through the shela | The hero pose was keyed at frame 1, so the arm started *inside* the cloth; the malas sat at the shela's depth | Simulate from the rest pose and move into the stance (frames 1→16, settle to 40); malas start higher and hang further out, *on top of* the shela; the shela's ends tuck into the patka. **Measured with a BVH overlap test after the simulation (`CLIPTEST`): 0 intersections.** |
| Sides of the head look bald | Bare skull between the ears and the jire-top | A hair shell over the sides and back, plus temples |
| Face ugly / jolly | A round, wide face; a band of bare skin between the moustache and a low beard read as a grin | A long, narrow face (`MH` skull and jaw), cheekbones, a nose bridge; the beard rises to meet the moustache; heavy brows set low on the eyes (stamps) |
| Waist proportions off | The skirt flared right at the waist (bulging hips) | A taller patka; the jama hugs the hips and flares below them |
| "Missing texture" | The left sleeve points at the camera; its flat end cap rendered as a blank white disc | The cuff tapers into the kada and the hand |
| Mojari wrong | A red clog with a gold dot | A fitted gold slipper (a tube along the foot) with a pointed toe and a 9-bead curl rising up and back |
| Elbow looks broken | The hem/cuff trim pattern also hit the bottom of the upper sleeve (at the elbow); the sleeve tubes met with a gap | `notrim` on the upper sleeve and torso; a rounded elbow joint |
| Legs too skinny | Lean Maval legs | Thicker churidar thighs and calves. (Overshooting them to a 24 cm thigh tangled the skirt cloth; settled on ~19 cm.) |

Previews: `art_src/preview/maharaj_v5_hero.png`, `maharaj_v5_heads.png`, `maharaj_v5_turnaround.png`.

## Maharaj v6 direction (session 2): the target portrait

After v5 ("the face looks awful… like a villain", clipping, "garments coming from his ears") the user
supplied a full portrait (`art_src/refs/inspo_film/maharaj_target_portrait_34.png`) as THE target, and said
tracing is allowed. Their corrections: Maratha flags ARE swallow-tailed (double tail); Raigad's walls do
look crenellated like that.

**Decisions:**
- **Jire-top = the portrait's**: compact and rounded, wrapped in red/orange/gold stripes, a gold knot/fan
  on top, a gold tassel with pearls at the side. (This replaces the tall cone.)
- **Shela**: over ONE shoulder and down that ONE arm (not both arms).
- **Pose**: one foot up on a rock, a hand on the knee, the other hand on the sword hilt, gazing at the horizon.
- **Face**: calm, confident, level brows, a slight warmth; a trimmed full beard, a curled moustache, a tilak,
  wheatish skin. NOT stern or scowling (v5 read as a villain).
- **Costume**: an ivory angarkha with gold buttis, a gold-bordered diagonal wrap, a wide gold band at the hem;
  layered pearl malas with a sun pendant; an orange patka with gold bands; red brocade shela with green/gold
  borders; a red scabbard and gold hilt; gold mojari; white churidar.
- **Method**: a real anatomical base (Blender Studio Human Base Meshes, CC0) for the head and hands; the face
  derived from the portrait; full-figure review (every view, every region, clipping test on ALL cloth and
  jewellery) before showing.

**Base mesh (fetched):** Blender Studio Human Base Meshes v1.4.1 (CC0), from
`https://mirror.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip`,
unzipped to `art_src/refs/basemesh_dl/` (git-ignored; re-fetchable). Use the **segmented
`*_male_primitive_realistic` figure**: pelvis → belly → chest → neck → head (with eyes, upper/lower eyelids,
ears, nose, nose bridge as children); shoulders → upper/lower arms → hands → 4 fingers + thumb (one piece
each, pivot at the knuckle); legs → feet → toes. It sits at x≈-6.19, faces -Y, pelvis origin z 0.96, head
origin z 1.51 (head 0.235 m tall). Its hierarchy matches our joint rig, so its pieces can be parented to
our joints (rotate +90° about Z so -Y becomes +X). Head render: `art_src/preview/maharaj_v6_basehead.png`.

## Maharaj v6 (session 2, day 2): built and reviewed

Fixes made during the review, each found by measurement:
- **Skirt bunching** when the knee rose: the clip test showed 7,010 jama/right-hand overlaps (the hand trapped the
  cloth against the thigh). Maharaj's hands are no longer cloth colliders; the hand rests just above the cloth.
- **The skirt climbed to the chest** (overlapping malas and the sun pendant): it is pinned at the hips (z > −0.14).
- **The patka was hidden at the front**: the raised knee sat at hip height in front of the waist. A material-ID
  debug render showed it. The stone is now ~36 cm, the foot further forward, and the hand rests just above the knee.
  Visible patka pixels: 0 → ~1,400. The torso shape also now ends inside the patka band, and the lean is shared by
  hips (10°) and chest (7°).
- **The flag swept across his face**: the pole is behind his right shoulder and the wind blows backward (−X).
- **The left hand was open on the hilt**: the fingers curl about their knuckles (80° grip; 18° relaxed on the knee).
- **Eyes read closed and looking down** (the head inherited the lean): head pitch −20°; open-eye stamps.
- **The clip test was in object space** (BVHTree.FromObject): it is now built from world-space vertices.
  Final counts are all at legitimate contacts (hand on the jama, patka over the jama waist, flag on its pole).

## Review tooling + Maharaj v7 (session 2, day 2)

The user, on v6: the shela/patka clipped through the angarkha and the hand through the jama (I had called those
overlap counts "legitimate"); he looked bent over; the flag was sad; the orange patka end under the red shela read
as one cloth changing colour. "You are not good at critiquing sprites." Research (MindStudio, dsplce, CVPR 2024
"Eyes Wide Shut", arXiv 2502.17422): vision models miss small details; locate deterministically, judge on crops.

**`art_src/characters3d/review.py`** (run after every hero render):
`python3 review.py <render_dir> <look> <out_dir>`. The build writes every cloth overlap with 3D sample points
(`clip.json`) and their projection per view (`<view>_clip.json`). The gate tests whether each point is VISIBLE
(on the visible surface, nothing in front); visible = FAIL unless in `ALLOW` with a reason (only flag/pole).
Outputs `review_clip.png` (a marked 6× crop per spot), `review_tiles_<view>.png` (4× tiles A1…) and the
checklist. Validation: on v6 it found both clips the user saw (patka end x jama 22, jama x hand 16) and four more.

**v7 fixes:** upright stance (no lean; ~45 cm step, foot forward-and-out so the knee is beside the waist); cloth
FROZEN after the simulation, then the right hand RAYCAST onto the jama and aligned along its surface (and
KEYFRAMED: the render re-applies keyframes and had silently restored the old pose); patka knot at the left hip
instead of hanging ends; the shela moved outward (clear of the malas and hair); the arm drape rebuilt to lie OVER
the forearm and fall down its outer side; the sword hangs clear of the skirt (as a collider it snagged the skirt;
skirt self-collision made it unstable); smaller earrings; flag removed from the showcase.
Gate: 56 → 4 spots; the 4 are the jama emerging below the patka's bottom edge, judged invisible on their crops
(`art_src/preview/review_v7/`). Known: fingers splay a little; the far eye reads as a line.

## Maharaj 2D hero sprite v1 (session 2, day 2)

For hero moments (first appearance, close and still shots), Maharaj is hand-built 2D pixel art from the user's
target portrait (tracing allowed by the user). Code: `art_src/hero2d/`.
- `cutout.py`: GrabCut guided by background/foreground strokes; pale sky removed except over the face; below the hem,
  only hand-traced leg/foot polygons are kept (the stone's tan top matches the mojari colour); the straight
  flagpole traced as a line; the scabbard restored along its line.
- `pixelize.py <cut> <out> 300`: area downsample so the figure is ~300 px (same as the 3D sprite), a 48-colour
  k-means palette plus forced greens (k-means dropped the shela's green border), lone-pixel cleanup, islands
  < 60 px removed, a hue-matched dark outline on the silhouette.
- Output: `art_src/preview/maharaj_hero2d_v1.png` (176×333), comparison `maharaj_hero2d_vs_3d.png`.
- Known: his raised left foot needs a masonry step in the scene; the sprite is a single still (no animation);
  movement shots keep using the 3D sprite (v7).

## Maharaj sprite from the user's pixel art (session 2, day 2) — CURRENT

The user: "the 3d one looks awful still… the 2d one… the background isn't cropped properly. Use this pixel art of
Maharaj. Turn that into a sprite… Feel free to trace, infer various positions etc. AI art is allowed now."
Source: `art_src/refs/user/maharaj_pixel_source.jpeg` (pixel art on a 5 px grid, JPEG, white background).

`art_src/sprites/make_maharaj_sprite.py <out.png>`: detects the grid phase, samples each 5×5 cell by the median of
its centre 3×3 (no JPEG blur), removes the background by flood fill from the border, removes ENCLOSED background
pockets (pure neutral white ≥ 50 cells: inside the arms; smaller neutral spots are pearl highlights and stay),
defringes light neutral edge cells, snaps to a 64-colour palette, cleans lone pixels and specks.
Output: **`assets/characters/maharaj_hero.png` (297×461, native resolution)**; check sheet
`art_src/preview/maharaj_sprite_v1_check.png`. At 960×540 he stands ~460 px tall: a hero shot as-is; smaller shots
need a scaled or redrawn variant.

The 3D pipeline is retired for Maharaj (the user rejected v7). Next: other poses (idle, walk) inferred from this
drawing by cutting it into parts and posing them (GAMEDEV_LESSONS §2).

## Maharaj idle animation v1 (session 2, day 2)

`art_src/sprites/make_maharaj_idle.py <strip.png> <preview.gif>` → **`assets/characters/maharaj_idle.png`**
(24 frames of 297×463 in a horizontal strip, 8 fps, a 3 s loop) and `art_src/preview/maharaj_idle_v1.gif` (2×).
Whole-pixel moves only, every frame built from the untouched sprite by the same function (no drift):
- breath: everything above chest row 137 rises 1 px (frames 7–18). That row is duplicated; it was chosen
  automatically as the most vertical row in the chest, so the stretch is invisible;
- sway (frames 11–20, lagging the breath): the tassel moves 1 px out (a column duplicated beside it); the shela tip
  1 px in (it sits at the canvas edge);
- blink at frame 20: skin from the cheek fills the eye, plus a dark lash line (the left eye's lash row is one lower).
Reviewed: frame-to-frame diffs (changes only at the designed frames, so no flicker) and 8–12× crops of each part.

## Maharaj standing flat + its idle (session 2, day 2)

The user: the hero pose "only makes sense if Maharaj has one foot on a rock… create an idle standing pose when flat
on ground". They also said I did better with Aseprite than Blender, so this was done in Aseprite.
- **The Aseprite MCP is stateless per call** (each command is a separate batch process): a selection or clipboard
  made in one call is gone in the next, so select → copy → paste across calls silently does nothing. Single-call
  ops (draw_pixels, get_pixels) work. For real edits, run ONE Lua script: `aseprite -b --script-param ... --script`.
- `art_src/sprites/aseprite/maharaj_standing.lua` → `maharaj_standing.aseprite` (layers: legs under body) and
  **`assets/characters/maharaj_standing.png`**: the raised leg and its mojari erased below the measured hem edge
  (y = 324 + 0.4·(x − 70)); a new straight left leg from the planted right leg's churidar (rows 368–419, below the
  right hem's edge, then the constant-width near-ankle rows 404–419 repeated so the outline never steps); the left
  mojari moved down onto the ground (+12, +42), without the old leg's cuff.
- Idle: `make_maharaj_idle.py <strip> <gif> <source>` → **`assets/characters/maharaj_standing_idle.png`**
  (24 frames, 8 fps) and `art_src/preview/maharaj_standing_idle_v1.gif`; the legs never change across frames.
- Known: the left hand still rests where the knee was (it now reads as resting on the thigh); the left side of the
  hem is still raised (it reads as the jama's flare).
