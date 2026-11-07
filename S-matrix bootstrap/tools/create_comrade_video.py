from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


WIDTH = 1920
HEIGHT = 1080
SLIDE_SECONDS = 4.0
FPS = 12
WORK_DIR = Path("output/comrade_video_work")
SLIDE_DIR = WORK_DIR / "slides"
OUTPUT = Path("output/战友温馨回忆合集_16x9.mp4")
VIDEO_ONLY_OUTPUT = Path("output/战友温馨回忆合集_16x9_video_only.mp4")
FINAL_OUTPUT = Path("output/战友温馨回忆合集_16x9_配乐版.mp4")
PERSON_DIR = Path("/Users/zhi-zhenwang/Library/CloudStorage/Dropbox/战友照片")
GROUP_DIR = Path("/Users/zhi-zhenwang/Library/CloudStorage/Dropbox/视频照片")
FONT_REGULAR = "/System/Library/Fonts/PingFang.ttc"
FONT_FALLBACK = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
FONT_TITLE = "/System/Library/Fonts/Supplemental/Songti.ttc"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".webp"}
AUDIO_TRACKS = [
    Path("/Users/zhi-zhenwang/Library/CloudStorage/Dropbox/战友照片/十送红军-刀郎.云朵#9Ym6.mp3"),
    Path("/Users/zhi-zhenwang/Library/CloudStorage/Dropbox/战友照片/驼铃-刀郎#1dzK.mp3"),
    Path("/Users/zhi-zhenwang/Library/CloudStorage/Dropbox/战友照片/兄弟抱一下-庞龙#1qJcp.mp3"),
    Path("/Users/zhi-zhenwang/Library/CloudStorage/Dropbox/战友照片/军中绿花-小曾#9wCW.mp3"),
]
FIXED_FIRST = ["邓宜元", "周文华", "周克明", "叶年胜", "何政模", "徐建国", "罗文钊"]
PINYIN_KEYS = {
    "陈土容": "chen tu rong",
    "陈乐忠": "chen le zhong",
    "沈华": "shen hua",
    "肖植河": "xiao zhi he",
    "毕伟雄": "bi wei xiong",
    "罗文钊": "luo wen zhao",
    "李国锋": "li guo feng",
    "周作金": "zhou zuo jin",
    "张小平": "zhang xiao ping",
    "梁宗军": "liang zong jun",
    "周文华": "zhou wen hua",
    "叶年胜": "ye nian sheng",
    "周延": "zhou yan",
    "肖新佑": "xiao xin you",
    "黄伟民": "huang wei min",
    "张永登": "zhang yong deng",
    "沈国发": "shen guo fa",
    "杨建江": "yang jian jiang",
    "刘永红": "liu yong hong",
    "邬品武": "wu pin wu",
    "周承强": "zhou cheng qiang",
    "胡承柱": "hu cheng zhu",
    "徐庆红": "xu qing hong",
    "何政模": "he zheng mo",
    "葛中和": "ge zhong he",
    "刘国用": "liu guo yong",
    "徐县昌": "xu xian chang",
    "池伟东": "chi wei dong",
    "林朝海": "lin chao hai",
    "徐小明": "xu xiao ming",
    "伍湘军": "wu xiang jun",
    "谭小波": "tan xiao bo",
    "梁宗凡": "liang zong fan",
    "黄誓昭": "huang shi zhao",
    "唐军": "tang jun",
    "谢朝豪": "xie chao hao",
    "黄贵雄": "huang gui xiong",
    "梁雪友": "liang xue you",
    "王文中": "wang wen zhong",
    "谭绍强": "tan shao qiang",
    "徐建国": "xu jian guo",
    "黎健明": "li jian ming",
    "邹才明": "zou cai ming",
    "杨专": "yang zhuan",
    "郑文平": "zheng wen ping",
    "罗冬生": "luo dong sheng",
    "邓志传": "deng zhi chuan",
    "刘耿军": "liu geng jun",
    "陈文波": "chen wen bo",
    "黄定青": "huang ding qing",
    "许培东": "xu pei dong",
    "欧全主": "ou quan zhu",
    "罗湘提": "luo xiang ti",
    "谭和平": "tan he ping",
    "江志明": "jiang zhi ming",
    "李琪": "li qi",
    "李海东": "li hai dong",
    "张长华": "zhang chang hua",
    "吕监洪": "lv jian hong",
    "江永彬": "jiang yong bin",
    "邓世发": "deng shi fa",
    "万旭东": "wan xu dong",
    "邓宜元": "deng yi yuan",
    "袁志光": "yuan zhi guang",
    "何辉强": "he hui qiang",
    "阳艳明": "yang yan ming",
    "赖先明": "lai xian ming",
    "周克明": "zhou ke ming",
}


@dataclass(frozen=True)
class Slide:
    path: Path
    title: str
    kind: str
    subtitle: str = ""


def image_files(folder: Path) -> list[Path]:
    return sorted(
        [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS],
        key=lambda p: p.name.casefold(),
    )


def person_name(path: Path) -> str:
    name = path.stem.strip()
    name = re.sub(r"\d+$", "", name).strip()
    return name


def is_named_person(path: Path) -> bool:
    name = person_name(path)
    return bool(name) and not name.startswith("照片")


def load_font(size: int, fallback: bool = False) -> ImageFont.FreeTypeFont:
    font_path = FONT_FALLBACK if fallback else FONT_REGULAR
    return ImageFont.truetype(font_path, size=size)


def load_title_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_TITLE, size=size)


def fit_text(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int) -> ImageFont.FreeTypeFont:
    size = start_size
    while size > 24:
        font = load_font(size)
        box = draw.textbbox((0, 0), text, font=font)
        if box[2] - box[0] <= max_width:
            return font
        size -= 2
    return load_font(size)


def cover_resize(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    return ImageOps.fit(img, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))


def contain_resize(img: Image.Image, max_size: tuple[int, int]) -> Image.Image:
    copy = img.copy()
    copy.thumbnail(max_size, Image.Resampling.LANCZOS)
    return copy


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask


def paste_shadow(base: Image.Image, fg: Image.Image, xy: tuple[int, int], radius: int = 28) -> None:
    x, y = xy
    shadow = Image.new("RGBA", (fg.width + radius * 4, fg.height + radius * 4), (0, 0, 0, 0))
    mask = Image.new("L", fg.size, 210)
    shadow.paste((0, 0, 0, 150), (radius * 2, radius * 2), mask)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(shadow, (x - radius * 2, y - radius))
    base.alpha_composite(fg, xy)


def render_slide(slide: Slide, index: int, total: int, output: Path) -> None:
    with Image.open(slide.path) as raw:
        img = ImageOps.exif_transpose(raw).convert("RGB")

    if slide.kind == "person" and slide.title == "叶年胜":
        img = ImageOps.grayscale(img).convert("RGB")

    bg = cover_resize(img, (WIDTH, HEIGHT)).filter(ImageFilter.GaussianBlur(32))
    tint = Image.new("RGB", (WIDTH, HEIGHT), (244, 229, 207))
    bg = Image.blend(bg, tint, 0.18).convert("RGBA")
    shade = Image.new("RGBA", (WIDTH, HEIGHT), (34, 24, 18, 78))
    bg.alpha_composite(shade)

    if slide.kind == "title":
        max_size = (WIDTH - 80, HEIGHT - 80)
        top_margin = 40
        bottom_margin = 40
    elif slide.kind == "person":
        max_size = (WIDTH - 170, HEIGHT - 145)
        top_margin = 36
        bottom_margin = 112
    else:
        max_size = (WIDTH - 28, HEIGHT - (150 if slide.title else 42))
        top_margin = 22
        bottom_margin = 128 if slide.title else 20

    framed = contain_resize(img, max_size)
    framed_rgba = framed.convert("RGBA")
    mask = rounded_mask(framed_rgba.size, 24)
    clipped = Image.new("RGBA", framed_rgba.size, (0, 0, 0, 0))
    clipped.paste(framed_rgba, (0, 0), mask)
    border = Image.new("RGBA", (framed_rgba.width + 8, framed_rgba.height + 8), (255, 255, 255, 232))
    border_mask = rounded_mask(border.size, 28)
    border.putalpha(border_mask)
    bx = (WIDTH - border.width) // 2
    by = top_margin + max(0, (HEIGHT - top_margin - bottom_margin - border.height) // 2)
    paste_shadow(bg, border, (bx, by), radius=18)
    bg.alpha_composite(clipped, (bx + 4, by + 4))

    draw = ImageDraw.Draw(bg)
    if slide.kind == "title":
        title_font = load_title_font(178)
        while title_font.getbbox(slide.title)[2] - title_font.getbbox(slide.title)[0] > WIDTH - 180:
            title_font = load_title_font(title_font.size - 4)
        sub_font = load_font(42)
        subtitle = "那些并肩同行的日子"
        title_box = draw.textbbox((0, 0), slide.title, font=title_font, stroke_width=6)
        title_x = (WIDTH - (title_box[2] - title_box[0])) / 2
        title_y = HEIGHT / 2 - 140
        draw.text(
            (title_x, title_y),
            slide.title,
            font=title_font,
            fill=(224, 170, 45, 255),
            stroke_width=7,
            stroke_fill=(255, 255, 245, 255),
        )
        for text, font, y in [(subtitle, sub_font, title_y + 205)]:
            box = draw.textbbox((0, 0), text, font=font)
            draw.text(((WIDTH - (box[2] - box[0])) / 2, y), text, font=font, fill=(255, 250, 242, 255))
    elif slide.kind == "person":
        name_font = fit_text(draw, slide.title, WIDTH - 260, 64)
        label_font = load_font(28)
        label = "战友"
        name_box = draw.textbbox((0, 0), slide.title, font=name_font)
        label_box = draw.textbbox((0, 0), label, font=label_font)
        y = HEIGHT - 118
        panel_w = max(380, name_box[2] - name_box[0] + 230)
        px0 = (WIDTH - panel_w) / 2
        draw.rounded_rectangle((px0, y - 18, px0 + panel_w, y + 88), radius=30, fill=(72, 47, 30, 155))
        draw.text((px0 + 54, y + 20), label, font=label_font, fill=(238, 214, 178, 255))
        draw.text((px0 + 128, y + 4), slide.title, font=name_font, fill=(255, 252, 246, 255))
    elif slide.kind == "group" and slide.title:
        label_font = fit_text(draw, slide.title, WIDTH - 180, 58)
        y = HEIGHT - 105
        label_box = draw.textbbox((0, 0), slide.title, font=label_font)
        panel_w = label_box[2] - label_box[0] + 180
        px0 = (WIDTH - panel_w) / 2
        draw.rounded_rectangle((px0, y - 22, px0 + panel_w, y + 76), radius=30, fill=(72, 47, 30, 145))
        title_box = draw.textbbox((0, 0), slide.title, font=label_font)
        draw.text(((WIDTH - (title_box[2] - title_box[0])) / 2, y), slide.title, font=label_font, fill=(255, 252, 246, 255))

    progress = f"{index:02d}/{total:02d}"
    progress_font = load_font(24)
    draw.text((WIDTH - 150, HEIGHT - 48), progress, font=progress_font, fill=(255, 248, 236, 150))
    output.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(output, quality=95)


def build_timeline() -> list[Slide]:
    people_by_name: dict[str, Slide] = {}
    stray_groups: list[Slide] = []
    for path in image_files(PERSON_DIR):
        stem = path.stem
        if stem == "照片 094":
            people_by_name["王文中"] = Slide(path, "王文中", "person")
        elif stem in {"照片 096", "王文中", "王文中2"}:
            continue
        elif is_named_person(path):
            people_by_name[person_name(path)] = Slide(path, person_name(path), "person")
        else:
            stray_groups.append(Slide(path, "", "group"))

    group_slides: list[Slide] = []
    photo_215: Slide | None = None
    for path in image_files(GROUP_DIR):
        if path.stem == "照片 215":
            photo_215 = Slide(path, "", "group")
        elif path.stem == "照片 403":
            group_slides.append(Slide(path, "战友家属", "group"))
        else:
            group_slides.append(Slide(path, "", "group"))
    groups = group_slides + stray_groups

    fixed = [people_by_name.pop(name) for name in FIXED_FIRST if name in people_by_name]
    remaining = sorted(
        people_by_name.values(),
        key=lambda slide: (PINYIN_KEYS.get(slide.title, slide.title), slide.title),
    )
    people = fixed + remaining

    title_image = photo_215.path if photo_215 else (groups[0].path if groups else people[0].path)
    timeline = [Slide(title_image, "战友情深", "title")]
    timeline.extend(fixed)
    if photo_215:
        timeline.append(photo_215)
    rest_people = people[len(fixed):]
    group_i = 0
    chunk = 7
    for i, person in enumerate(rest_people, 1):
        timeline.append(person)
        if i % chunk == 0 and group_i < len(groups):
            timeline.append(groups[group_i])
            group_i += 1
    timeline.extend(groups[group_i:])
    return timeline


def main() -> int:
    if not PERSON_DIR.exists() or not GROUP_DIR.exists():
        raise SystemExit("Photo folders are missing.")

    shutil.rmtree(WORK_DIR, ignore_errors=True)
    SLIDE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    timeline = build_timeline()
    manifest = {
        "width": WIDTH,
        "height": HEIGHT,
        "fps": FPS,
        "seconds_per_slide": SLIDE_SECONDS,
        "output": str(VIDEO_ONLY_OUTPUT.resolve()),
        "slides": [],
    }
    total = len(timeline)
    for i, slide in enumerate(timeline, 1):
        out = SLIDE_DIR / f"slide_{i:04d}.jpg"
        render_slide(slide, i, total, out)
        manifest["slides"].append(
            {
                "image": str(out.resolve()),
                "source": str(slide.path),
                "title": slide.title,
                "kind": slide.kind,
            }
        )
        if i % 20 == 0 or i == total:
            print(f"Rendered {i}/{total} slides", flush=True)

    manifest_path = WORK_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    swift = Path("tools/encode_slides.swift").resolve()
    encoder = WORK_DIR / "encode_slides"
    subprocess.run(["xcrun", "swiftc", str(swift), "-o", str(encoder.resolve())], check=True)
    cmd = [
        str(encoder.resolve()),
        str(manifest_path.resolve()),
        str(VIDEO_ONLY_OUTPUT.resolve()),
    ]
    subprocess.run(cmd, check=True)
    audio_muxer = Path("tools/mux_audio.swift").resolve()
    muxer = WORK_DIR / "mux_audio"
    subprocess.run(["xcrun", "swiftc", str(audio_muxer), "-o", str(muxer.resolve())], check=True)
    subprocess.run(
        [
            str(muxer.resolve()),
            str(VIDEO_ONLY_OUTPUT.resolve()),
            str(FINAL_OUTPUT.resolve()),
            *[str(path) for path in AUDIO_TRACKS],
        ],
        check=True,
    )
    shutil.copy2(FINAL_OUTPUT, OUTPUT)
    print(f"Created {FINAL_OUTPUT.resolve()}")
    print(f"Also updated {OUTPUT.resolve()}")
    print(f"Slides: {total}, duration: {math.ceil(total * SLIDE_SECONDS)} seconds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
