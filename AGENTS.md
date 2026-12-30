# Suspended ceiling: notes for AI agents

One adjustable suspended ceiling for Blender: mineral panels resting in a grid of thin steel rails. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Suspended ceiling.blend` | One adjustable object |
| `Suspended ceiling - *.blend` | The ready-made ones, as plain meshes |
| `source/suspended_ceiling.py` | The node group. **This is the master** |
| `source/build.py` | The ready-made list, and rebuilds every `.blend` here |
| `asset.json` | The version. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Suspended ceiling.blend", link=False) as (src, dst):
    dst.objects = ["Suspended ceiling"]
ceiling = dst.objects[0]
bpy.context.scene.collection.objects.link(ceiling)

modifier = ceiling.modifiers["Suspended ceiling"]
ids = {s.name: s.identifier for s in modifier.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
getattr(modifier.properties.inputs, ids["Width"]).value = 3.66
getattr(modifier.properties.inputs, ids["Sag"]).value = 0.01
ceiling.update_tag()
```

## What to rely on

- **Ready-made objects:** `Ceiling 3660 x 4880`, `Square panels`.
- **Origin:** one corner. The underside of the rails is at Z = 0, and everything else is above it.
- **Material slots:** `Panel`, `Rail`. **UVs:** `UVMap`, in metres. **Attributes:** `wear` and `tone`, on points, 0 to 1.
- Units are metres.

## Known traps

- **Objects in the shared files sit in a row,** so set the location after appending.
- **It's made to be seen from below.** The hangers and the space above aren't included.

## Change it

1. Edit `source/suspended_ceiling.py`, or `READY_MADE` in `source/build.py`. New settings go last.
2. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
3. Render it from below, and count the panels along two walls.
4. Keep object names, setting names and origins the same, because other models depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
