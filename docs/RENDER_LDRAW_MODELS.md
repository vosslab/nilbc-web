# Render a LEGO baseplate

The double-straight track image shows how much a builder can read from one view. You can count the
studs from the front edge to the first track and still see the ballast beneath the rails.
Use this render as a reference for other baseplate assemblies.

![Two ballasted tracks across a green baseplate, seen from just above the front edge at a near-overhead angle.](../site_src/assets/images/standards/track_double_straight.webp)

## Reproduce the reference image

Run these commands from the repository root on a Mac with BrickLink Studio 2.0 installed under
`/Applications/Studio 2.0`. Studio supplies the part geometry and colors. The
[render script](../devel/render_track_model.py) assembles those parts, calls POV-Ray to light and
render them, and uses `cwebp` to encode the result. Studio can stay closed.

```bash
test -r "/Applications/Studio 2.0/ldraw/LDConfig.ldr"
command -v povray cwebp
```

The first command should succeed and the second should print both executable paths. On a Mac
with Homebrew, `brew install povray webp` supplies the two command-line tools.
Render the [editable reference model](../site_src/assets/models/track_double_straight.ldr)
to a preview directory:

```bash
preview_dir=$(mktemp -d)
source source_me.sh && python3 devel/render_track_model.py \
  site_src/assets/models/track_double_straight.ldr \
  "$preview_dir/track.webp"
file "$preview_dir/track.webp"
```

Open the WebP at the path printed by `file`. The reference output is 2352 by 2301 pixels.
At the 720-pixel width used on the standards page, all four corners should fit in frame and the
studs should still be distinct.

## Make a second model

1. Open the reference model in Studio or LeoCAD and save your assembly under a new name.
   For a first variation, keep the baseplate and tracks in place and change the ballast color.
   That gives you a direct comparison under the same lights.
2. Save or export as LDraw under `site_src/assets/models/`. For a model with subassemblies,
   embed them in the same file and match the first `0 FILE` name to the filename on disk.
   The renderer looks up other referenced parts in Studio's installed LDraw library.
3. Center the model in X and Z. The reference baseplate has its top at Y = 0. In LDraw,
   moving up one plate means subtracting 8 from Y. One stud along X or Z is 20 units.
4. Render to a new WebP. For example, if you saved the model as `track_ballast_variant.ldr`,
   run this from the repository root:

   ```bash
   source source_me.sh && python3 devel/render_track_model.py \
     site_src/assets/models/track_ballast_variant.ldr \
     site_src/assets/images/standards/track_ballast_variant.webp
   ```

## Adjust the view

The renderer uses a fixed camera. A second 32-by-32 baseplate centered like the reference can
use the same settings. For a larger assembly, adjust the scene in `write_scene()`. Its settings
apply to every model rendered with that script.

| What you see | What to adjust |
| --- | --- |
| Corners clipped or too much empty space | Scale the orthographic camera's `right x*736` and `up y*720` together. Larger values show more of the assembly. |
| Too little of the ballast height is visible | Increase the horizontal distance between camera and target. The reference camera is at `<30, 1200, -310>` looking at `<0, 8, 0>`. |
| Shadows hide the studs | Raise the shadowless fill light slightly. The broad 900-by-900 area light softens shadow edges. Keep enough shading to distinguish each stud. |
| The crop is right but more pixels are needed | Increase POV-Ray's `+W2352` and `+H2301` proportionally in `main()`. These set output resolution. |

## Use the image

Compare the render with the dimensions on the page it will illustrate. On the double straight,
count four studs from each baseplate edge to the nearest track and eight between the tracks.
The light gray ballast is one way to achieve the specified two-plate height.

Embed the WebP with alt text describing what the builder needs to see. For a model the club
shares, link its editable file beside the image, as on the
[track specifications page](../site_src/standards/track-specifications.md). Matchstick's
Studio file is a private render source. Keep it in the local `matchstick/` directory and publish
the rendered images on the [mascot page](../site_src/matchstick/index.md).

To rebuild the rotating WebP from the local Studio
file, run the [Matchstick renderer](../devel/render_matchstick_model.py) from the repository root.
Use `--portrait` to save a lighting preview under `LOCAL_ONLY/matchstick/`. The speech bubbles use the club artwork.

The Matchstick renderer also requires ImageMagick (`magick`) and the WebP animation encoder
(`img2webp`). The cheek domes use Studio's 48-segment curved primitives by default.
For a geometry comparison, render a preview with `--portrait --curve-segments 16`.
Each frame reserves one stop of highlight detail in a linear 16-bit PNG. A fixed curve
compresses the brightest values before conversion to sRGB, keeping exposure consistent
throughout the rotation. The alpha channel passes through separately from the color adjustment.

```bash
source source_me.sh && python3 devel/render_matchstick_model.py
```

## Render the Castle Collab road join

Open the [editable LDraw model](../site_src/assets/models/castle_road_join.ldr) in Studio to
inspect the road and axle alignment across the seam. The
[Castle Collab guide](../site_src/castle.md) publishes the WebP from this model.

```bash
source source_me.sh && python3 devel/render_castle_road_join.py
```

The renderer uses the same Studio parts library, POV-Ray, and WebP encoder as the track render.

## Render the falling bricks

Run on the Studio render Mac with Pillow, Helvetica, FFmpeg, POV-Ray, and ImageMagick installed.

```bash
source source_me.sh && python3 devel/render_matchstick_fall.py
```

The [falling-brick renderer](../devel/render_matchstick_fall.py) reads the private
`matchstick/Dragon_Mascot_Copy.io`. Its flat part list contains 151 bricks in 60 nonempty Studio
steps. Each 0.625-second step follows the authored order. Bricks in the same step land in quick
succession. POV-Ray renders the incoming bricks and seated model together while the model makes
two full turns. Both exports hold the finished three-quarter view for 1.25 seconds.

The MP4 renders at 60 fps and the looping WebP renders at 24 fps. Both follow the same
38.75-second sequence and are published as `matchstick_fall` assets. Use `--format mp4` or
`--format webp` to regenerate one export.

### Render the finished dragon in motion

```bash
source source_me.sh && python3 devel/render_matchstick_idle.py
```

The [idle renderer](../devel/render_matchstick_idle.py) reads the original grouped Studio model.
It places the head pivot at the centre of the tow ball and keeps both horns attached to the head
as it turns. Each horn rocks about its ear bar, each wing about its mounting pin, and each arm
about its shoulder stud. The whole figure turns about the midpoint between the feet. The wings
make 11 flaps in the 12-second loop, with a slight variation in speed and sweep. The renderer
exports a 60 fps MP4 and a 24 fps WebP with transparency.

The idle renderer also crops a 12 fps transparent loop and its first frame for the homepage.
Use `--home-only` to regenerate those crops from the existing idle WebP.
