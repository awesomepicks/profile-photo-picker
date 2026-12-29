#!/usr/bin/env python3
"""Measure sharpness, brightness and face size for a few photos of one person.

Usage:
  python3 check_photos.py "a.jpg@0.30,0.12,0.70,0.68" "b.jpg@0.25,0.10,0.72,0.70"

The four numbers after @ are the face box: left, top, right, bottom, each from
0 to 1 as a share of the photo's width or height. Photos are only read. Nothing
is written, changed or sent anywhere.
"""
import json
import sys

from PIL import Image, ImageOps

GRID = 64
MIN_SHARPNESS = 0.1
MIN_BRIGHTNESS = 100
MIN_FACE_WIDTH = 200


def sharpness(face):
    """Fine detail compared with contrast, so a dark photo is not called blurry."""
    small = face.resize((GRID, GRID), Image.BOX)
    p = list(small.tobytes())
    contrast = variance(p)
    if contrast == 0:
        return 0.0
    edges = [
        p[i - 1] + p[i + 1] + p[i - GRID] + p[i + GRID] - 4 * p[i]
        for y in range(1, GRID - 1)
        for i in range(y * GRID + 1, y * GRID + GRID - 1)
    ]
    return variance(edges) / contrast


def variance(values):
    mean = sum(values) / len(values)
    return sum((v - mean) ** 2 for v in values) / len(values)


def brightness(face):
    """The level 95% of the face stays under. An average would punish dark skin."""
    counts = face.histogram()
    target, seen = sum(counts) * 0.95, 0
    for level, n in enumerate(counts):
        seen += n
        if seen >= target:
            return level


def check(arg):
    path, _, numbers = arg.rpartition("@")
    try:
        left, top, right, bottom = (float(n) for n in numbers.split(","))
        valid = bool(path) and 0 <= left < right <= 1 and 0 <= top < bottom <= 1
    except ValueError:
        valid = False
    if not valid:
        raise ValueError("write it as photo.jpg@left,top,right,bottom with numbers from 0 to 1")
    photo = ImageOps.exif_transpose(Image.open(path)).convert("L")
    w, h = photo.size
    face = photo.crop((round(left * w), round(top * h), round(right * w), round(bottom * h)))
    result = {
        "photo": path,
        "sharpness": round(sharpness(face), 3),
        "brightness": brightness(face),
        "face_width_px": face.width,
    }
    result["problems"] = [
        name
        for failed, name in (
            (result["sharpness"] < MIN_SHARPNESS, "blurry"),
            (result["brightness"] < MIN_BRIGHTNESS, "too dark"),
            (face.width < MIN_FACE_WIDTH, "face too small"),
        )
        if failed
    ]
    return result


def main(args):
    if not args:
        sys.exit(__doc__)
    results = []
    for arg in args:
        try:
            results.append(check(arg))
        except (OSError, ValueError) as error:
            results.append({"photo": arg.rpartition("@")[0] or arg, "error": str(error)})
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
