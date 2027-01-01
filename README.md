# blender-avatar-render

Claude Code plugin and skill for rendering and fixing Roblox avatars in Blender from an OBJ export.

- `skills/avatar-blender-render/SKILL.md`: when to use it and the fixes it covers (head alpha, hair cut-out, lighting, viewport).
- `scripts/fix_avatar_materials.py`: headless Blender script that applies those fixes and saves a .blend.

## Run the script

    python blender_cli.py script scripts/fix_avatar_materials.py -- <avatar>.obj <out>.blend [--light-w 2000]

Requires Blender 4.2 or newer (tested on 5.3). `blender_cli.py` is the wrapper from the original project; the command above runs the script directly with `blender -b --python`.
