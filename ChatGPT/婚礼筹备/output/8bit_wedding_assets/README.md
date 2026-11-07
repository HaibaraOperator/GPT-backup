# 8-bit 婚礼互动素材库

本目录包含五套可以直接由 Python/Pillow、Pygame、Arcade、Pyglet 或其他 2D 引擎调用的 RGBA 像素素材。

## 目录

- `enemies/`：蘑菇怪、乌龟、食人花、库巴及动画帧。
- `scenes/`：经典图块、金币与岩浆动画、经典管道、婚礼地点地标、五国国旗，以及飞机、亚欧地图、高铁、小花猫、椰树、博士帽、热气球亲吻和独立红心素材。
- `items/`：经典蘑菇、火焰花和攻击火焰动画。
- `characters/`：新郎小型/大型/红白火焰型动作，新娘大号动作，双人并肩动作与亲吻帧，新郎+粉色羊驼、双人+花猫动作，以及导师、宝宝巴士、求婚和相拥动画。
- `event_animations/`：独立旗杆、可下降旗面、新郎抱杆/沿杆下降帧、独立红心与橙色烟花动画。
- `catalog/`：场景、道具与怪物的稳定编号目录（角色素材不编号）。

每个素材包均包含：

- `frames/*.png`：独立透明 PNG，便于直接读取。
- `*_atlas.png`：紧凑 Sprite Sheet。
- `atlas.json`：帧坐标、尺寸、底部中心锚点、时长和动画序列。
- `*_preview_*.png`：仅用于肉眼检查的整数倍预览图。

## Python 调用

```python
from pathlib import Path
from python_loader import SpriteLibrary

root = Path("output/8bit_wedding_assets")
library = SpriteLibrary(root)

characters = library.pack("characters")
idle = characters.frame("groom_small_idle", scale=4)
walk = characters.animation("groom_small_walk")

# 程序需要朝左时进行水平翻转，无需保存重复素材。
left_idle = characters.frame("groom_small_idle", scale=4, flip_x=True)
```

所有放大操作应使用整数倍与最近邻插值。Pygame 中可使用 `pygame.transform.scale`；不要使用平滑缩放。

素材基于用户提供的经典参考图和定制婚礼元素制作，按个人、非商业婚礼互动项目整理。

## 素材编号与地图编辑器

- `catalog/materials_catalog.png`：可直接查看的 36 项素材编号表，右下角标注原始尺寸。
- `catalog/materials_catalog.json`：包含帧、动画、尺寸、16×32 网格占用、背景重叠属性和左下锚点信息。
- `catalog/materials_catalog.csv`：便于打印或在表格中检查的映射表。

在工作区根目录运行测试版地图编辑器：

```bash
python3 map_editor/map_editor_test_v0_1.py
```

新增背景保持和 010–015 相同的规则：素材编号为 023–029，位于背景层，允许与前景素材重叠，并与地图使用同一摄像机滚动。

旅行补充素材使用稳定追加编号 030–036：

- `030` 新郎乘坐 787（256×96，背景层）；
- `031` 亚欧大陆世界地图（160×96，背景层）；
- `032` 新郎新娘乘坐高铁（256×96，背景层）；
- `033` 侧面小花猫（32×32，前景层）；
- `034` 椰树（64×128，背景层，与 003 管道同尺寸）；
- `035` 博士帽（32×32，前景层）；
- `036` 热气球亲吻新人（160×160，背景层）。
- `037` 红色爱心（32×32，前景层，从亲吻素材中独立分离）。
- `038` 红色爱心（64×64，前景层，最近邻像素放大）。
- `039` 红色爱心（96×96，前景层，最近邻像素放大）。

角色动作帧不进入地图编号表，可从 `characters/atlas.json` 读取 `groom_alpaca_*` 与 `wedding_pair_cat_*`。两组陪伴动物均按 16 像素视觉高度制作。

## v1.7 剧情动作扩展

- 导师：`mentor_idle`、左右双帧跑动及双帧挥手；左右跑动帧是严格镜像，无跳跃帧。
- 宝宝巴士：`wedding_baby_bus_idle` 与双帧 `wedding_baby_bus_drive`，画布为 160×64。
- 求婚：`wedding_proposal` 按献花、单膝牵手、举戒指、撒花四帧顺序播放，画布为 96×64。
- 相拥：`couple_embrace` 包含捧心对视与拥抱两帧，画布为 96×64。
- 烟花：`firework_orange_burst` 依次使用 32×32、64×64、96×96 三种橙金色球状爆炸帧。

这批角色与剧情素材不加入地图素材编号表，运行时应通过动画名称读取；烟花位于 `event_animations` 包。

旗杆完整动画建议将 `flagpole_static` 固定在世界坐标中，只改变 `flag_cloth` 的纵坐标；新郎离杆后复用跑动帧，角色中心进入城堡黑门后停止绘制角色。
