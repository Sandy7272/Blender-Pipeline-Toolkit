# Icons

The add-on currently uses Blender's **built-in icons** (e.g. `SHADERFX`,
`VIEWZOOM`, `MATERIAL`, `MODIFIER`) so it matches the native UI on every theme
and HiDPI display with zero maintenance.

To add **custom** icons, drop 32×32 (or 64×64 for HiDPI) PNGs here and load them
through a `bpy.utils.previews` collection during `register()`, then reference the
`icon_value=` in the panel draw calls.
