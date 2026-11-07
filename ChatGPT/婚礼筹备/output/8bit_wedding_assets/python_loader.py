"""Small dependency-light loader for the 8-bit wedding sprite library.

Example:
    from pathlib import Path
    from python_loader import SpriteLibrary

    library = SpriteLibrary(Path(__file__).parent)
    groom = library.pack("characters")
    frame = groom.frame("groom_small_idle", scale=4)
    frame.save("groom_idle_preview.png")
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

from PIL import Image


class SpriteAtlas:
    def __init__(self, pack_directory: Path):
        self.directory = Path(pack_directory)
        self.data = json.loads((self.directory / "atlas.json").read_text(encoding="utf-8"))
        self.image = Image.open(self.directory / self.data["meta"]["image"]).convert("RGBA")

    @property
    def frame_names(self) -> tuple[str, ...]:
        return tuple(self.data["frames"])

    @property
    def animation_names(self) -> tuple[str, ...]:
        return tuple(self.data.get("animations", {}))

    def frame(self, name: str, scale: int = 1, flip_x: bool = False) -> Image.Image:
        """Return one detached RGBA frame, optionally flipped and integer-scaled."""
        spec = self.data["frames"][name]["frame"]
        image = self.image.crop(
            (spec["x"], spec["y"], spec["x"] + spec["w"], spec["y"] + spec["h"])
        )
        if flip_x:
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if scale != 1:
            if not isinstance(scale, int) or scale < 1:
                raise ValueError("Pixel-art scale must be a positive integer")
            image = image.resize(
                (image.width * scale, image.height * scale), Image.Resampling.NEAREST
            )
        return image

    def animation(self, name: str) -> list[tuple[Image.Image, int]]:
        """Return [(frame_image, duration_ms), ...] for an animation."""
        animation = self.data["animations"][name]
        result = []
        for frame_name in animation["frames"]:
            duration = self.data["frames"][frame_name].get("duration_ms", 100)
            result.append((self.frame(frame_name), duration))
        return result

    def animation_frames(
        self, name: str, scale: int = 1, flip_x: bool = False
    ) -> Iterator[tuple[Image.Image, int]]:
        """Yield animation frames without exposing atlas coordinates."""
        animation = self.data["animations"][name]
        for frame_name in animation["frames"]:
            duration = self.data["frames"][frame_name].get("duration_ms", 100)
            yield self.frame(frame_name, scale=scale, flip_x=flip_x), duration


class SpriteLibrary:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.manifest = json.loads((self.root / "manifest.json").read_text(encoding="utf-8"))
        self._cache: dict[str, SpriteAtlas] = {}

    @property
    def pack_names(self) -> tuple[str, ...]:
        return tuple(self.manifest["packs"])

    def pack(self, name: str) -> SpriteAtlas:
        if name not in self._cache:
            relative = self.manifest["packs"][name]["directory"]
            self._cache[name] = SpriteAtlas(self.root / relative)
        return self._cache[name]


if __name__ == "__main__":
    library = SpriteLibrary(Path(__file__).parent)
    print("packs:", ", ".join(library.pack_names))
    for pack_name in library.pack_names:
        atlas = library.pack(pack_name)
        print(f"{pack_name}: {len(atlas.frame_names)} frames, {len(atlas.animation_names)} animations")
