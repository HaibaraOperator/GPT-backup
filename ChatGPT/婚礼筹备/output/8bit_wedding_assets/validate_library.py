"""Validate atlas bounds, PNG existence, and individual-frame dimensions."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image


def validate(root: Path) -> tuple[int, int]:
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    frame_count = 0
    animation_count = 0
    for pack_name, pack_spec in manifest["packs"].items():
        directory = root / pack_spec["directory"]
        data = json.loads((directory / "atlas.json").read_text(encoding="utf-8"))
        atlas = Image.open(directory / data["meta"]["image"])
        assert atlas.mode == "RGBA", f"{pack_name}: atlas must be RGBA"
        for name, spec in data["frames"].items():
            f = spec["frame"]
            assert 0 <= f["x"] < atlas.width and 0 <= f["y"] < atlas.height
            assert f["x"] + f["w"] <= atlas.width
            assert f["y"] + f["h"] <= atlas.height
            individual = directory / "frames" / f"{name}.png"
            assert individual.exists(), f"missing {individual}"
            with Image.open(individual) as image:
                assert image.mode == "RGBA", f"{individual}: must be RGBA"
                assert image.size == (f["w"], f["h"]), f"{individual}: size mismatch"
            frame_count += 1
        for animation_name, animation in data.get("animations", {}).items():
            assert animation["frames"], f"{pack_name}/{animation_name}: empty animation"
            for frame_name in animation["frames"]:
                assert frame_name in data["frames"], f"{pack_name}/{animation_name}: unknown frame"
            animation_count += 1
    return frame_count, animation_count


if __name__ == "__main__":
    root = Path(__file__).parent
    frames, animations = validate(root)
    print(f"OK: {frames} frames and {animations} animations validated")
