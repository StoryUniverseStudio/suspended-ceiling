# Suspended ceiling: notes for AI agents

One adjustable suspended ceiling for Blender: mineral panels resting in a grid of thin steel rails. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Suspended ceiling.blend` | One adjustable object |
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

- **Origin:** one corner. The underside of the rails is at Z = 0, and everything else is above it.
- **Material slots:** `Panel`, `Rail`. **UVs:** `UVMap`, in metres. **Attributes:** `wear` and `tone`, on points, 0 to 1.
- Units are metres.

## Known traps

- **It's made to be seen from below.** The hangers and the space above aren't included.

## Change it

The script is `suspended-ceiling/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render it from below, and count the panels along two walls, at all three detail levels.
