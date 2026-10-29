# Prologue shot list: Peace → Terror

Source: the user's plan `docs/prologue_sequence.png` (story cards 1–2 in `docs/story_cards.png`).
This covers the first two acts of the prologue only (Peace, Terror). Shahji Raje's dream, the
birth and the march on Jawali get their own list later.

**Status: SIGNED OFF** by the user in session 2 (decisions D1–D7 at the end).

Running time: **about 75 s** (Peace ≈ 44 s, Terror ≈ 30 s). Art resolution 960×540, 2× to 1080p.

---

## Shot tracker

Stages, in order: **Brief → Refs → Blockout → Animatic → Art → Anim → Engine → ✅ Approved**.
Mark a stage `✓` when done, `~` in progress, `–` not started.

| #  | Shot | Dur | Diff. | Brief | Refs | Block | Animatic | Art | Anim | Engine | Approved |
|----|------|----:|:-----:|:-----:|:----:|:-----:|:--------:|:---:|:----:|:------:|:--------:|
| P1 | Golden Bharat: the valley at dawn | 18 s | done | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✅ (look test v6, needs trim) |
| P2 | Women at the river ghat | 6 s | ●●●○ | ✓ | – | – | – | – | – | – | – |
| P3 | Children at the banyan par | 6 s | ●●●○ | ✓ | – | – | – | – | – | – | – |
| P4 | Tools at work (3 inserts) | 6 s | ●●○○ | ✓ | – | – | – | – | – | – | – |
| P5 | Men ploughing the paddy | 8 s | ●●○○ | ✓ | – | – | – | – | – | – | – |
| T1 | Cannon strikes the fort (dusk) | 4 s | ●●○○ | ✓ | – | – | – | – | – | – | – |
| T2 | Torch-bearing horsemen crest the ridge (night) | 6 s | ●●●● | ✓ | – | – | – | – | – | – | – |
| T3 | Montage: village fire, temple ringed by fire, the woman, the sky | 10 s | ●●●○ | ✓ | – | – | – | – | – | – | – |
| T4 | The hand on the throne → the usurper | 8 s | ●●●● | ✓ | – | – | – | – | – | – | – |
| T5 | Blackout | 2 s | ○○○○ | ✓ | – | – | – | – | – | – | – |

Difficulty: ●○○○ trivial · ●●○○ new set or FX, few figures · ●●●○ new set plus several animated
people · ●●●● hard character animation (horses, a large expressive figure).

Shared work that blocks many shots:

| Item | Needed by | Status |
|------|-----------|--------|
| Character style agreement (size, palette, outline, how faces read) | P2, P3, P5, T2, T3, T4 | – |
| `art_src/pixel_toolkit.py` refactor | every new shot | – |
| Sequencer scene (cuts, crossfades, timing, subtitles) | animatic | – |
| Draft narration script `docs/PROLOGUE_SCRIPT.md` | animatic | – |
| Music and SFX plan (peace theme, terror theme, cannon, hooves, fire) | animatic | – |

---

## Director's through-lines

1. **One day in the life of the valley.** Peace runs from dawn (P1) through morning (P2, P3) to
   bright afternoon (P4, P5). Terror arrives at dusk (T1) and plays out at night, lit by torches
   and fires (T2–T4); the burning village turns the night sky orange (T3d).
   The light itself tells the story; we never need a "time passes" card.
2. **The same place, twice.** Every Terror shot that can reuse a Peace location does: the fort,
   the village, the temple, the terraces. The audience recognises what is being lost.
   It is also the cheapest way to build Terror.
3. **Wide and small for people, close only for hands.** Faces appear in one shot only (T4).
   Peace inserts (P4) and the throne (T4) are the only close-ups.
4. **Restraint in Terror.** Threat and aftermath, never violence on screen. The woman's beat
   is told by shadows and a cut, not by showing what happens.
5. **Sound carries the cuts.** The first cannon boom is heard over P5 before we see it (a sound
   bridge). The music cuts to silence on the blackout.

---

## Act 1: Peace (≈ 44 s)

### P1: Golden Bharat (18 s) — approved

- **Beat:** a kingdom of villages and forts at peace; the land is lush, ordered and loved.
- **Camera:** the approved look test: machi-level, slow left-to-right parallax pan.
- **Light:** dawn, sun behind the fort, right of centre (backlit).
- **Characters:** none (birds only).
- **Reuse/new:** 100% reuse (`scenes/prologue.tscn`). Trim from 30 s to about 18 s.
- **Title:** the look test fades the title in at 21 s. In the prologue the title should come
  *after* the story has earned it (see decision D1), so this cut has no title.
- **Out:** cut to P2.

### P2: Women at the river ghat (6 s)

- **Beat:** daily life; the river feeds the village.
- **Camera:** wide, from a little above, on the river bank by the temple seen in P1. Stone ghat
  steps run down into the water, with trees on both banks.
- **Light:** early morning, sun low from the right; long shadows; the water mirrors a pale gold sky.
- **Characters:** 3–4 women in nauvari sarees (two colour variants). One walks down the steps
  with a brass or copper water pot (handa / kalshi) on her hip or head; two beat washing on flat
  stones; one wrings out a cloth.
- **Animation:** walk with pot (6–8 frames), washing beat (4 frames, staggered between women),
  ripples on the water.
- **Reuse/new:** new close set for the ghat, built from the river, bank-tree and haze generators.
- **Ambience:** water, cloth slaps, birds.

### P3: Children at the banyan par (6 s)

- **Beat:** joy and freedom; the next generation.
- **Camera:** wide, eye level, in the village square under the great banyan (vad), which has a
  stone platform (par) around its trunk, typical of a Maharashtrian village.
- **Light:** mid-morning, dappled light through the canopy.
- **Characters:** 3–4 children: two chase each other round the par, one climbs the trunk, one
  swings on the aerial roots.
- **Animation:** run cycle (6 frames), climb (4), swing (pendulum motion plus a 2-frame pose).
- **Reuse/new:** the banyan recipe already exists (look-test foreground); the par and the house
  fronts are new.
- **Ambience:** children's laughter, far away.

### P4: Tools at work: three inserts (3 × 2 s)

- **Beat:** skill and craft; the village makes everything it needs.
- **Camera:** medium close-ups of **hands and tools only, no faces**. This keeps the cost down and
  makes the people universal.
  - **a. Kumbhar (potter):** a spinning wheel, wet hands raising a pot.
  - **b. Lohar (blacksmith):** a hammer on glowing iron, a burst of sparks. (This quietly sets up
    the swords to come.)
  - **c. Jate (stone hand-mill):** a woman's hand turning the grindstone, flour spilling.
    The women's grinding songs (jatyavarchya ovya) would make a beautiful scratch track here.
- **Light:** warm late-morning light; the smithy is darker, lit by the forge.
- **Animation:** short loops of 4–8 frames each; sparks and flour as particles.
- **Reuse/new:** three small new sets. Bigger pixels on screen, so these need careful cluster work.

### P5: Men ploughing the paddy (8 s)

- **Beat:** abundance; the land worked with care. Then the first sound of what is coming.
- **Camera:** wide, from the hillside looking down across flooded terraces, the same terraces
  as in P1 but closer.
- **Light:** bright afternoon, high sun, flooded plots mirroring the sky.
- **Characters:** a pair of bullocks pulling a wooden plough (nangar) with a farmer behind, and
  two or three men transplanting rice seedlings, bent over.
- **Animation:** bullock walk (6 frames, reused for both, offset), ploughman walk, a slow
  transplanting bend.
- **Out:** at 6 s a distant **boom**. The ploughman stops and straightens up, looking toward the
  fort. Hard cut to T1.

---

## Act 2: Terror (≈ 30 s)

### T1: Cannon strikes the fort (4 s)

- **Beat:** the invasion begins; what seemed permanent can fall.
- **Camera:** the P1 framing (same mountain, same fort), held still. This is a deliberate repeat
  of the opening, so the audience recognises it.
- **Light:** dusk; the sky shifts toward a bruised violet-orange.
- **Action:** a muzzle flash and a puff of smoke from the ridge on the left, then one buruj on the
  fort's wall bursts (flash, debris, a column of smoke).
- **Were there forts then?** Yes. Many Sahyadri forts are far older than Shivaji Maharaj: Panhala
  was built by the Shilahara king Bhoja II around 1200, Devagiri was the Yadava capital until Alauddin
  Khalji's raid of 1296, and Shivneri was an old fort long before his birth. The prologue compresses
  centuries of invasion into one night, ending in the Sultanate and Mughal era, when cannon were in use.
- **Why the fort, not a house:** cannons of this era were **siege guns**, used against forts.
  Babur brought field guns to Panipat in 1526, and the Deccan Sultanates cast huge siege guns
  such as Bijapur's Malik-e-Maidan. So the explosion is historically sound (it answers your
  "I don't know if explosion makes sense"). Pointing it at the fort also reuses the approved art.
- **Reuse/new:** reuse the P1 layers with a dusk tint; new explosion and smoke FX.

### T2: Horsemen crest the ridge (6 s)

- **Beat:** the invaders arrive; the threat has a face. The terror music starts.
- **Camera:** low, from the terraces looking up at the ridge road. **Night.** The riders are dark
  silhouettes against the last glow of the sky, each carrying a **burning torch**. The torches are the
  terror: a line of fire moving down toward the village. It reads instantly, needs no interior detail
  on the figures, and avoids propaganda (the user's idea: "fire in their hands").
- **Characters:** 8–12 horsemen with lances, torches and one or two standards, kicking up dust.
- **Animation:** one gallop cycle (8 frames), reused with offsets, two or three rider and horse
  variants, and dust as particles. **This is the hardest animation in the prologue.** The
  silhouettes and the dust are how we keep it affordable.
- **Costume (needs research, see D3):** these armies had **no uniforms**. Contemporary Mughal
  paintings (e.g. the Padshahnama) show riders in varied jamas, turbans and mail. "Green" (and
  "black") uniforms are modern associations, not documented. Draw period-accurate shapes
  (turban, jama, mail, lance, shield) from the Padshahnama plates on Wikimedia Commons; at night
  the colours sink into silhouette anyway. Standards: period shapes, no specific dynasty's emblem.
  Torches add orange flicker light on the horses' flanks and the dust (additive glow sprites).

### T3: Montage (≈ 10 s, four quick shots)

- **a. The village burns (2 s):** the P1/P5 village roofs catch fire; smoke rises. Reuse the
  village art, with fire sprites and smoke particles.
- **b. The temple (2 s):** the temple from P2, **still standing, ringed by fire**: the courtyard
  burning around it, the deepmal lit by the flames instead of lamps, smoke rolling across the
  shikhara. We never show it being destroyed; the threat is enough. This covers story card 2
  ("temples wrecked") by implication.
- **c. The woman (2 s):** a low angle. She is on the ground in the foreground, half-turned away,
  firelight on her. The **legs and shadows** of circling horses pass between her and the camera.
  She raises an arm, and we cut before anything happens. No faces of the riders; nothing shown.
- **d. The sky (4 s):** a slow tilt up from the flames to a fiery orange sky with smoke columns.
  This is the emotional peak, so the music swells. It needs a "fire" palette for the sky shader
  plus smoke layers. Cheap and very effective.

### T4: The hand on the throne → the usurper (8 s)

- **Beat:** a new power sits where the old one sat. Cold, settled, permanent.
- **Camera:** this cannot be a true pull-out. Zooming out in pixel art breaks the pixel grid,
  which would break the look. Instead:
  - **Open** on a close-up of a ringed hand resting on the carved armrest of the conquered king's
    seat (a lion-head simhasana), still for a beat.
  - **Tilt slowly upward** over one large drawing: hand → sleeve → chest → face, with soldiers
    standing in the shadows on either side.
  - The result is a reveal by camera move, done with crisp pixels.
- **Light:** an interior lit only by torches; warm light from the side, deep shadow. The darkest
  shot in the film so far.
- **Characters:** the commander (the largest, most detailed figure in the prologue: a breathing idle
  and one facial change) and 2–4 soldiers (still, in silhouette). He is an **unnamed invader
  commander**, not a named dynasty's general: dress from period Deccani/Mughal paintings (jama,
  turban with sarpech, sash with a katar, rings), no dynasty's flag or emblem in the room.
- **The expression:** a satisfied settling into the seat that **ends on a subtle, slightly evil
  smile**: one corner of the mouth lifts as the camera reaches his eyes. Readable for kids and young
  adults, without becoming a cartoon villain.
- **Out:** hold on his eyes, then hard cut to black.

### T5: Blackout (2 s)

- Hard cut to black, and the music cuts to **silence** at the same frame. Hold 2 s.
- This leads into the next section (Shahji Raje's dream of Swarajya), which can rise out of the
  dark: a single diya, perhaps.

---

## Characters this list needs

| Character | Shots | Size on screen | Animations |
|-----------|-------|----------------|------------|
| Village women (2–3 variants) | P2, P4c | small (≈ 28–36 px) | walk with pot, washing, wring |
| Children (3–4) | P3 | small (≈ 20–26 px) | run, climb, swing |
| Farmers + bullock pair | P5 | small | plough walk, transplanting bend |
| Hands only (potter, smith, grinder) | P4 | large | short tool loops |
| Horsemen (2–3 variants) | T2, T3c | small, silhouette | gallop, legs passing |
| The woman | T3c | medium-small | 2 poses |
| The general + guards | T4 | large | idle breathing, one expression change |

Everything except T4 lives at small sizes. That is why the character-style agreement (next step)
mostly decides one question: **what a 30 px Maratha villager looks like.**

---

## Decisions (signed off by the user, session 2)

- **D1: Title placement.** The title moves out of shot 1 and is revealed at the **end of the whole
  prologue** (as Maharaj sets out for Jawali).
- **D2: What the cannon hits (T1).** **A buruj on the fort.** Sahyadri forts predate the invasions,
  and cannon fits the Sultanate/Mughal end of the era.
- **D3: Invaders' dress and flags (T2).** No green (or black) uniforms. **Period-accurate dress from
  the Padshahnama, at night, carrying torches**: terror from fire, not from propaganda.
  Some creative licence is fine where it serves the mood.
- **D4: The temple (T3b).** **Standing, surrounded by fire**; never shown being destroyed.
- **D5: The man on the throne (T4).** **An unnamed invader commander** (the user asked for my
  recommendation). Why: the prologue covers about 350 years (1296 to the 1630s), so no single power
  fits; Shahji Raje himself served the Nizamshahi and Adilshahi courts, so naming one as the villain
  muddies his story and the "not black and white" card; and the game's own enemy (More, an Adilshahi
  vassal) should come out of the game's story, not the prologue. Expression: satisfied, ending on a
  **subtle, slightly evil smile**.
- **D6: Time of day.** Dawn → afternoon for Peace; dusk → **night** for Terror.
- **D7: The T4 camera.** A tilt-up reveal, not a zoom-out.
