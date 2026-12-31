# Suspended ceiling

One adjustable suspended ceiling for Blender: mineral panels resting in a grid of thin steel rails.

![A white suspended ceiling seen from below](images/preview.jpg)

- **Laid out like a real one:** the cut panels along opposite walls match
- **Old panels sag** a little, each by a different amount
- **Any panel size:** 2 × 4 ft and 2 × 2 ft are presets
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Suspended ceiling.blend`, or append the **Suspended ceiling** object to your scene. Select it and change the settings in its **Suspended ceiling** modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder materials: **Panel** goes with [Ceiling tile](https://github.com/StoryUniverseStudio/ceiling-tile), and **Rail** with [Powder coat](https://github.com/StoryUniverseStudio/powder-coat).

The origin is one corner, level with the underside of the rails. Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length | Along X |
| Width | Along Y |
| Panel length | Along Y |
| Panel width | Along X |
| Rail width | The metal strips |
| Recess | How far the panels sit above the face of the rails |
| Panel thickness | The panels |
| Sag | Old panels bow downwards |
| Seed | Slightly different for each number |
| Edge wear | Marks rubbed edges, for materials that show wear |
| Panel, Rail | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "ceiling-3660-x-4880:Hero"
```

| Object | Size | What it is |
|---|---|---|
| Ceiling 3660 x 4880 | 3.66 m × 4.88 m × 31 mm | With 2 × 4 ft panels |
| Square panels | 3.05 m × 3.05 m × 31 mm | With 2 × 2 ft panels |

Sizes are X × Y × Z.

Names, sizes and origins match at every level, so you can swap one level for another.

## Where the design comes from

The panel sizes are the common American ones. The rails and thicknesses are estimates. It's made to go with [Dorm room](https://github.com/StoryUniverseStudio/dorm-room).

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

The picture uses [Ceiling tile](https://github.com/StoryUniverseStudio/ceiling-tile) and [Powder coat](https://github.com/StoryUniverseStudio/powder-coat).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
