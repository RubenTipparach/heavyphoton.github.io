# Heavy Photon — working notes

## Brand: the raygun v3 is the logo

`branding/` holds a lot of exploration. **The raygun v3 is the logo now** (the
owner's pick, 2026-12-22). It comes three ways, all approved, for
different occasions:

| File in `branding/` | Use it for |
|---|---|
| `raygun-v3-cyan.svg` | **The default.** The website's still logo and the game's boot image |
| `raygun-v3-bold.svg` | Black and off-white only: one-colour printing, stamps, small sizes |
| `raygun-v3-color.svg` | Full colour, with the wood stock end |

PNGs are in `branding/png/`. The logo film (1080p, with sound) is in
`branding/raygun3d/out/film/`, cut to 15, 10 and 5 seconds. The 10 second cut
opens both the website and Mining Mike (the owner's pick).

The two v2 lockups, `raygun-v2-branded.svg` (4.39:1) and
`raygun-v2-compact.svg` (1.87:1), were final before it. They are still on the
business card, in the plate shop cinematic and in `branding/render3d/`; those
stay as they are until the owner asks for them to change. Do not use v2 for
anything new.

Not final, do not reach for: `raygun-v2-mainline`, `-strike`, `-sticker`,
`-icon`, `-embossed`, the `-steel` cuts, the `concept1/2/3` files, and anything
under `iterations/`.

The steel cuts are the same two lockups debossed on a bolted plate. They are a
*treatment* of the finals, not separate marks — use them only when a plate is
explicitly wanted, and never on artwork or a coloured background.

> Note: `branding/README.md` calls `raygun-v2-mainline.svg` the "Primary
> lockup". That line is stale — it describes the state of the exploration
> before the final pick. This file wins.

### Web-ready cuts

The boot screen plays the logo film if it loads within five seconds of the
page opening, and shows the cyan PNG if it does not (or if the visitor asked
for less motion or less data). The film starts silent every time; only the
speaker button in the corner turns its sound on. The rules are in
`work/src/intro.ts`. The web cuts in `work/public/branding/` are written by:

```sh
sh branding/export_web_v3.sh
```

`branding/export_web_svg.py` and `branding/render3d/export_web.py` cut the v2
lockups, which the site no longer shows.

### Palette

Ink `#0B0E14`, bone `#F2F0E9`, ion cyan `#3EE0FF`.

TENEBRIS renders in a PICO-8 palette, so anything sitting next to game art
should borrow from that rather than inventing colours: black `#000000`, deep
space blue `#1D2B53`, red `#FF004D`, orange `#FFA300`, yellow `#FFEC27`,
green `#008751`, blue `#29ADFF`, indigo `#83769C`, white `#FFF1E8`.

## Repo layout

- `work/` — the Vite source for heavyphoton.com. Edit here.
- `docs/` — the **built output**, served by GitHub Pages. Never hand-edit;
  run `npm run build` from `work/` and commit what changes.
  Note `emptyOutDir: false`, so old hashed bundles pile up in `docs/assets/`;
  delete any you orphan in the same commit.
- `docs/tenebris/` — the playable TENEBRIS demo build.
- `branding/` — logo source SVGs, `genlogos.py` that generates them, and PNG
  exports. `genlogos.py` refuses to overwrite an SVG that has been re-saved
  from Inkscape, so hand edits are safe.
- `branding/render3d/` — the primary lockup as a 3D scene: Blender (Cycles)
  geometry and lighting, Material Maker surfaces, preview renders for
  approval. See its README for the pipeline.
- `businesscard/` — business card generator and press files. See its README.
- `cinematics/plate_shop/` — the plate shop cinematic: a late-90s style
  cutscene that ends on the 3D logo. Built in Blender from scripts, with
  bodies, animation and textures borrowed from a sibling fps-game-demo
  checkout. See its README.

## Print work

US business card: 3.5 × 2 in trim, 1/8 in bleed every edge, 1/8 in safe margin
inside the trim. Anything that touches an edge must run the full bleed.
