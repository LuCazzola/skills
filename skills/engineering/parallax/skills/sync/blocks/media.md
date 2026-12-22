# `media`: a clip or picture that code produced

| Key | What it holds |
|---|---|
| `src` | the file, from `docs/parallax/pages/` (mp4 or webm; svg, png, jpg, webp or gif) |
| `script` | the repository script that makes it |
| `inputs` | opt.: the files the script reads |
| `caption` | what the reader sees, in words |

The rules for such a file are in `../SKILL.md`, "Clips and pictures from code".

```parallax
kind: media
src: user-guide/walk.mp4
script: scripts/render_walk.py
inputs: [configs/walk.yaml]
caption: One cycle of the walk, seen from the side.
```
