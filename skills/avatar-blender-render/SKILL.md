---
name: avatar-blender-render
description: Use when rendering or fixing a Roblox avatar in Blender from an OBJ export: head or face missing, hair see-through, head alpha making parts show through, pale or dark lighting, or saving a clean scene. Applies to any Roblox avatar exported to OBJ with its .mtl and textures.
---

# Roblox avatar in Blender

## Expected input
- An OBJ exported from Roblox (`<avatar>.obj`) with its `.mtl` and PNG textures in the same folder.
- Material names as Roblox exports them: `Rig1Mtl` (body), `Rig10Mtl` (head and face decal), `Handle1Mtl`–`HandleN` (hair, hats, accessories). Other names still work, but the rules below target these prefixes.

## Run the fix script
From the plugin folder, in the project root:

    python blender_cli.py script blender-avatar-plugin/scripts/fix_avatar_materials.py -- <avatar>.obj <out>.blend [--light-w 2000]

The script imports the OBJ, fixes the material rules below, sets two area lights, sets the viewport to Material Preview, and saves the .blend. It needs Blender 4.2 or newer (tested on 5.3).

## Rules behind the script
1. **Head disappears, things behind it show through**: the face decal's alpha is linked to the BSDF Alpha input, so skin goes transparent. Unlink Alpha, set it to 1, and mix the decal over the skin color using its alpha as the factor (Mix node: Fac = decal alpha, Color1 = skin color, Color2 = decal color).
2. **Hair or accessories show the head through them**: alpha used as blended or hashed creates ghosting. Use a hard cut instead: Math node GREATER_THAN 0.5 into BSDF Alpha, with `surface_render_method = "DITHERED"`. Opaque hair hides the face, so do not make it fully opaque.
3. **Pale or washed-out colors**: area lights are too strong. About 2000 W per light works for a roughly 4–5 m model. 500 W is too dark at that scale, and 8000 W washes out.
4. **Unexpected color on the face**: check each accessory material by clearing its slot in the viewport, looking, then restoring it.
5. **No color in the viewport**: shading is Solid. Set it to Material Preview. Opening a .blend resets the shading.
6. **Textures missing after opening a file**: the .mtl points to an old absolute path. Re-point images to the OBJ's folder by filename.

## Checks
- Use a quick viewport or camera view with material shading to check. Render only when asked, because it is slow.
- Before changing a material, print its nodes and links; compare after the change.
- Back up original textures before replacing them.
