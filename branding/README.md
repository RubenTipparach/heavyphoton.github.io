# Heavy Photon — Logo Concepts

> **The logo is raygun v3** (`raygun-v3-cyan.svg`, `-bold`, `-color`), at the
> end of this page. The v2 lockups it replaced, `raygun-v2-branded.svg` and
> `raygun-v2-compact.svg`, and everything else here are kept for reference:
> see `../CLAUDE.md`.
>
> The website's cuts of the v3 film and logo are written by
> `sh export_web_v3.sh`.
>
> Transparent, tight-cropped v2 cuts are generated into
> `../work/public/branding/` by `python3 export_web_svg.py`.

Three original logo directions for Heavy Photon Games. Everything is hand-built
vector — a custom blocky display alphabet (no fonts, pure paths) shared across
all three lockups, so the brand stays consistent whichever direction wins.

Open `preview.html` in a browser to see all three side by side.

| # | File | Direction |
|---|------|-----------|
| 01 | `concept1-dropship.svg` | **Dropship Crest** — stealth delta ship in a chamfered shield badge. Patch/sticker energy. Accent: acid volt `#D8FF3E`. |
| 02 | `concept2-mech.svg` | **Visor** — mech pilot helmet with glare-slashed visor; the O in PHOTON lights up to match. Accent: plasma magenta `#FF3E8A`. |
| 03 | `concept3-raygun.svg` | **Heavy Beam** — raygun firing a photon so heavy the beam sags. Accent: ion cyan `#3EE0FF`. |

Shared palette: ink `#0B0E14`, bone `#F2F0E9`.

## Raygun V2 variants

Concept 03 pushed further with a sharper v2 alphabet (chamfered corners,
blade-cut terminals, pointed A/V), accent-lit letters, and no GAMES line:

| # | File | Variant |
|---|------|---------|
| 03.1 | `raygun-v2-mainline.svg` | **Mainline** — first O of PHOTON lit cyan; the beam slams into an asteroid and ricochets off to the side, chipping a shard loose. Primary lockup. |
| 03.5 | `raygun-v2-embossed.svg` | **Stamped Steel** — the mainline lockup embossed into a bolted gunmetal plate, cyan energy still glowing. |
| 03.6 | `raygun-v2-branded.svg` | **Branded** — HEAVY stretched across the full gun; PHOTON in raised 3D relief on one big fat beam, first O solid bone. |
| 03.7 | `raygun-v2-branded-steel.svg` | **Branded Steel** — the branded cut on the plate; HEAVY debossed across the gun, PHOTON in raised steel relief on the glowing beam, first O in glowing bone. |
| 03.8 | `raygun-v2-compact.svg` | **Compact** — gun-only lockup: HEAVY across the gun, PHOTON small and letterspaced tucked under the HEA, charge tick at the muzzle. |
| 03.9 | `raygun-v2-compact-steel.svg` | **Compact Steel** — the compact cut debossed on the bolted plate. |

## Editing the compact and branded cuts

`raygun-v2-compact[-steel].svg` and `raygun-v2-branded[-steel].svg` are
structured for hand-editing: every object is its own named group, and each
group stacks ALL of that object's layers — shadow, face, and attached
details — so scaling or moving an object in Inkscape carries its fx with it.

Group names:

- Gun parts: `fin-1/2/3`, `grip`, `body`, `sight`, `trigger`, `barrel`,
  `muzzle`, `tip` (plus `shelf` on the branded cuts — the cyan rail lives
  inside it; on compact the rail lives inside `barrel`, the trigger notch
  inside `trigger`, the muzzle charge tick inside `tip`).
- `beam` (branded cuts): the glow copy and the crisp beam stacked together.
- Words: `word-heavy` and `word-photon` contain one group per letter
  (`heavy-h0`, `photon-o2`, ...), each stacking that letter's relief
  layers; the first O of PHOTON carries its own halo + bone face stack.

Adjacent parts overlap by a few units where they meet (hidden inside the
silhouette) so the assembled gun stays seamless, and in the steel cuts
each part's shadow copy is clipped by `<mask id="gunout">` /
`<mask id="gunout2">` so fx only render outside the gun outline. If you
resize a part dramatically, update its twin shape inside that mask so the
clipping follows.

The generator also refuses to overwrite any SVG that has been re-saved
from Inkscape (it detects the editor metadata), so hand edits are safe
from an accidental `python3 genlogos.py` — delete the file first if you
genuinely want it regenerated.

## Iteration archive

`iterations/` preserves earlier design states as standalone SVG + PNG
(the main files above always hold the latest cut):

- `*-iter1-preshelf.*` — the branded and compact cuts as they were before
  the gun grew its extended lower shelf (compact had PHOTON tucked small
  under the HEA; branded had the pre-shelf gun profile). The compact
  mainline was later reverted to this design.
- `compact-*-iter2-shelf.*` — the retired shelf experiment for the compact
  cut (PHOTON stretched along a widened gun underside). The branded beam
  cuts kept the shelf; the compact went back to iter1.

## PNG exports

Every mark is exported at 2x resolution (transparent where the artwork has
no background) in `png/`. Regenerate them after editing any SVG with:

```sh
NODE_PATH=$(npm root -g) node export_pngs.js "$PWD"
```
| 03.2 | `raygun-v2-strike.svg` | **Strike** — beam fired straight through the name; both O's ride the beam, slug punches out the far side. Widescreen banner. |
| 03.3 | `raygun-v2-sticker.svg` | **Slap** — square sticker, tilted gun, stacked stencil-scanline wordmark. Volt colorway. |
| 03.4 | `raygun-v2-icon.svg` | **Roundel** — icon-only cut for avatars/favicons. |

## Regenerating / tweaking

All three SVGs are generated by `genlogos.py` (no dependencies, stdlib only):

```sh
python3 genlogos.py
```

Colors, letter spacing, and every shape coordinate live at the top of the
script, so remixing a concept is a one-line edit away.

## Raygun v3

New guns for the logo, designed as 3D objects first; the silhouette is then
traced from the model rather than drawn.

**Current: `fivera`, in `raygun3d/out/scifi/`.** Fiver with a bare coil wound
barrel, Kilo's slotted claw nozzle and a triangle stock whose top runs straight
into the receiver's and the barrel's. HEAVY and PHOTON sit in recesses cut along
the body's own lines, and the sights and front grip no longer copy the MP5's.
`fivern` is the version before, with framed plaques, a lower stock and round
sights; `fiverp` before that has Pulsar's rings for a tip.

`raygun3d/wall.py` hangs it square on in front of a dark red wall in floral
paper, with a dim blue LED strip behind it (`raygun3d/out/wall/`). The paper's
pattern is drawn by `raygun3d/wallpaper.py`.

`raygun3d/fire_passes.py` and `raygun3d/fire_film.py` make the logo film on the
same wall (`raygun3d/out/film/`, cut to 15, 10 and 5 seconds, with sound), lit only by the gun: it charges bar by bar, the name blinks on, every
light swells, the back light holds, it fires, dark. Each light is rendered once
and the film adds them up, so retiming it needs no new render.
Its sound is mixed by `raygun3d/film_sound.py` from real recordings in
`raygun3d/sfx/`, all CC0 and credited there.

Every cut is 1920x1080 at 30 fps, twice: the `.mp4` to watch or upload, and an
`.ogv` for Godot, which plays only Ogg Theora. The 10 second one opens the
website and Mining Mike (`resources/video/heavy_photon_logo_film.ogv` there).
Its encoder drops frames that are identical, which would shorten the dark start
and put the picture ahead of the sound, so the black stretches carry a 16 pixel
corner that flickers by 6 levels in 255:

```sh
ffmpeg -i heavy_photon_logo_film.mp4 -vf "geq=lum='if(lt(X,16)*lt(Y,16),16+6*mod(N,2),lum(X,Y))':cb='cb(X,Y)':cr='cr(X,Y)':enable='lt(n,24)+gt(n,417)'" -c:v libtheora -q:v 9 -g 15 -pix_fmt yuv420p -c:a libvorbis -q:a 7 -ac 2 heavy_photon_logo_film.ogv
```

The two numbers after `enable` are the black stretches in frames: 24 and 417
for 15 seconds, 24 and 267 for 10, 5 and 135 for 5.

**Its flat logo is approved in three cuts, each for its own occasion,** written
by `raygun3d/fiver_logo.py` from the model's own profile. All are transparent
outside the gun, with PNGs in `png/`:

| File | Use it for |
| --- | --- |
| `raygun-v3-cyan.svg` | The main one: headers, title screens, video |
| `raygun-v3-bold.svg` | Small sizes, down to about 80 px wide; `png/raygun-v3-bold-square.png` is an avatar |
| `raygun-v3-color.svg` | Patches, stickers and merch; the stock ends in wood |

The site, cinematics and boot screens still carry the v2 lockups until the swap
is approved. Two spare one-colour cuts, `outline` and `solid` (dark backgrounds
only), are in `raygun3d/out/logo/`.

It comes from two guns in the same round, Fiver and Kilo. Like the rest, they are
from `raygun3d/scifi.py`: plasma cells wound in coils, layered armour, HEAVY in
polished silver on a dark bay. Fiver is drawn over a photo of an MP5K so its
proportions are the real gun's, and `fiverk` is the same gun with the stock
off. The `trace` view renders a gun square on at a photo's scale, to lay over
it. Ninety, Kilo, Apex and Clairon come from the same script.
`raygun3d/bloom.py` adds the glow to the renders.

**The round before: sci-fi classics, in `raygun3d/out/classics/`.**
`raygun3d/classics.py` models five guns on famous outlines: Kilo (M4), Ninety
(P90), Apex (APC9), Clairon (FAMAS) and Fiver (MP5). HEAVY is on the body and
PHOTON is on the part that became the photon chamber. `raygun3d/silhouette.py`
traces each `-cut.svg` from its model.

`raygun3d/futureguns.py` (`out/future/`) has four that follow no real gun:
Leviathan, Pulsar, Wraith and Hexadrive. `raygun3d/longguns.py` (`out/long/`)
is the round before: Longhaul, Buzzsaw, Mantis and Lancer.
`raygun3d/og_letters.py` writes the lettering all of them carry.

Steps on the way there: `raygun3d/og_gun.py` (the current logo's layout as a
real object) and `raygun3d/sketches.py` (four pistols).

`raygun-og/` came earlier: flat lockups drawn by hand and extruded
(`genlogos_og.py`, `raygun3d/og_render.py`).

The rounds before it, in `raygun3d/`:

- **Logo cuts** (`logo_guns.py`): **Nightwatch** with a 25% longer
  barrel, plus **Switchblade**, **Magistrate**, **Sawbones** and
  **Undertaker**, all reduced to a few big shapes and one trigger.
  `lettering.py` tries HEAVY PHOTON on Nightwatch. Outputs in `out/logo/`.
- **Cyberpunk** (`cyber.py`, the detailed models): **Nightwatch** (stacked barrels, resin
  grip, twin triggers), **Kingpin** (a big-bore revolver with a plasma cell
  drum) and **Ghostline** (an open coil gun with a power cell up front).
- **Retro** (first round, `concepts.py`): **Bulldog**, **Comet** and
  **Breacher**. Passed over as too classic.

An earlier flat round was rejected and is only in git history.

- `raygun3d/kit.py`: the modelling kit (lathes, lofts, bevelled plates,
  materials, studio). `cyber.py` adds worn steel, resin and neon light.
- `raygun3d/silhouette.py`: traces a model's flat side view to SVG
  (`pip install potracer pillow numpy scipy`).
- `raygun3d/out/`: per gun, `_hero` and `_side` renders, the `.blend`,
  `-solid.svg` (one shape) and `-cut.svg` (with the model's part lines and
  the plasma in cyan).

```sh
cd raygun3d
blender -b --factory-startup -P logo_guns.py -- nightwatch OUT --views hero,side,flat --samples 32 --save
python3 silhouette.py OUT/nightwatch_flat.png OUT/nightwatch 20
python3 lettering.py OUT/nightwatch-cut.svg OUT/nightwatch-lettered.svg
```

Nothing replaces the v2 finals until one is picked; lettering, cinematics and
the 3D logo render follow after that.
