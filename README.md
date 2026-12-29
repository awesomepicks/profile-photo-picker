# Profile Photo Picker

An agent skill that looks at a few photos of the same person and picks the one that works best as a profile picture.

It checks two things. A small Python script measures blur, light and face size. The agent then looks at what numbers miss: head angle, glare on glasses, shadows and what's in the background.

## What you get

| Photo | Sharp | Light | Face size | Note |
|---|---|---|---|---|
| 2 | 0.31 | 182 | 640 px | Level head, plain wall. **Use this one** |
| 1 | 0.27 | 74 | 590 px | Too dark, could be brightened |
| 3 | 0.05 | 160 | 610 px | Blurry, skip it |

If none of them work, it tells you what to change in the next shot.

## Install

Copy this folder into the skills folder of your agent. For Claude Code that is `~/.claude/skills/profile-photo-picker`.

The script needs Python 3 and Pillow:

```bash
python3 -m pip install Pillow
```

Then ask something like "Which of these should I use for LinkedIn?" and attach the photos.

## Use the script on its own

```bash
python3 scripts/check_photos.py "a.jpg@0.30,0.12,0.70,0.68" "b.jpg@0.25,0.10,0.72,0.70"
```

The four numbers are the face box: left, top, right and bottom, each from 0 to 1. A rough box is fine. The script only reads the photos. It doesn't save, change or upload anything.

## Limits

- It doesn't find the face for you. The agent does that by looking.
- HEIC photos from an iPhone need to be saved as JPG or PNG first.
- Very slight softness can pass the blur check.

## License

[MIT-0](LICENSE)
