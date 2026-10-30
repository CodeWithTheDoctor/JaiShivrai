-- Maharaj standing flat: built in Aseprite from the hero sprite (one process, layered result).
-- Layers (bottom -> top): legs (new left leg: churidar from the planted right leg + the left mojari on the ground),
-- body (the hero sprite with the raised leg and its mojari erased below the hem).
-- Run: aseprite -b --script-param src=<hero.png> --script-param out=<base> --script maharaj_standing.lua
local src = app.params["src"]
local out = app.params["out"]
local hero = Image{ fromFile = src }
local W, H = hero.width, hero.height
local spr = Sprite(W, H, ColorMode.RGB)
local body = spr.layers[1]; body.name = "body"
local legs = spr:newLayer(); legs.name = "legs"
legs.stackIndex = 1                                   -- under the body
local bodyImg = Image(hero)                           -- a copy we can edit

-- copy a rectangle of the hero onto `dst` at (dx, dy), only where `keep(x, y)` and the source is opaque
local function blit(dst, sx, sy, w, h, dx, dy, keep)
  for y = 0, h - 1 do
    for x = 0, w - 1 do
      local c = hero:getPixel(sx + x, sy + y)
      if app.pixelColor.rgbaA(c) > 0 and (keep == nil or keep(sx + x, sy + y)) then
        dst:drawPixel(dx + x, dy + y, c)
      end
    end
  end
end

-- 1) the new left leg on its own image
local legImg = Image(W, H, ColorMode.RGB)
-- churidar from the planted right leg: rows 368-419 (below the right hem's edge) -> 341-392, then the
-- near-ankle stretch 404-419, whose outline width is constant, repeated so every join lines up
blit(legImg, 170, 368, 37, 52, 110, 341)
for k = 0, 2 do blit(legImg, 170, 404, 37, 16, 110, 393 + 16 * k) end
-- the left mojari (side view with the curled toe), moved down onto the ground (+12, +42)
local function mojari(x, y)                    -- excludes the shela lining above the shoe's top-left edge
  if x < 105 then return y >= 397 - (x < 88 and 0 or math.floor((x - 88) * 0.5)) end
  return y >= 390                              -- below the old leg's cuff: the new churidar flows into the shoe
end
blit(legImg, 76, 384, 63, 35, 88, 426, mojari)

-- 2) erase the raised leg + its mojari from the body: below the hem, between the shela lining and x 139
local function hem(x) return 324 + (x - 70) * 0.4 end                 -- the hem's lower edge (measured on the render)
local function leftEdge(y)                                              -- the shela lining's right edge
  if y < 345 then return 95 end
  if y < 388 then return 95 + (y - 345) * 13 / 43 end
  if y < 398 then return 105 - (y - 388) * 3 end
  return 76
end
local transparent = app.pixelColor.rgba(0, 0, 0, 0)
for y = 326, 418 do
  for x = 70, 139 do
    if x >= leftEdge(y) and y > hem(x) + 1 and (y >= 388 or x <= 133) then
      bodyImg:drawPixel(x, y, transparent)
    end
  end
end

spr:newCel(body, 1, bodyImg, Point(0, 0))
spr:newCel(legs, 1, legImg, Point(0, 0))
spr:saveAs(out .. ".aseprite")
spr:saveCopyAs(out .. ".png")
print("saved " .. out)
