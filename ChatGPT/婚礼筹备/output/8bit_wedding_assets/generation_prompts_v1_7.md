# v1.7 图像生成记录

生成方式：Codex 内置 ImageGen；参考图仅用于人物、车辆与既有像素角色的视觉特征。生成源图使用纯绿色色键背景，随后移除色键、裁切、最近邻归一并写入透明 PNG 图集。

## 导师动作源图

Create a strict retro 8-bit pixel-art sprite sheet on one flat solid chroma-green background. Five equal-width cells in one horizontal row, no text and no grid: idle facing right; running right leg A; running right leg B; waving right arm pose A; waving pose B. The subject is the blond Dutch PhD supervisor at the far left of the reference photo: slim middle-aged white man, short sandy-blond hair, round glasses, friendly expression, light-blue rolled-sleeve button-up shirt, beige trousers, brown belt and shoes. Full body, coherent identity and proportions, hard pixel edges, small NES-like palette, no shadows or antialiasing. Do not create a jump frame.

## 宝宝巴士动作源图

Create a strict retro 8-bit pixel-art sprite sheet on one flat solid chroma-green background. Three equal-width horizontal cells, no text or grid. Cell 1: idle, a cute burgundy rounded baby-bus parked behind the wedding couple; bride and groom stand outside facing right without helmets; groom is in FIRE big form with white jacket, red trousers and long ponytail, bride wears white dress and veil. Cells 2-3: two distinct driving frames, the burgundy bus moves right, groom drives at the left front and bride sits beside him, both wear simple white helmets, neither wears sunglasses. Side view, wheels and body animate subtly between driving frames. Hard 8-bit pixels, compact palette, coherent character identity.

方向修订提示：保留三格与造型。静止格只镜像车辆并将车辆移至新人左侧，车辆车头朝右，新人不镜像；两个行驶格整体水平镜像，使车辆与乘员明确面向右侧。最终入库时又对两个行驶格执行确定性的逐像素镜像，以避免生成模型造成方向歧义。

## 求婚与相拥动作源图

Create a strict retro 8-bit pixel-art sprite sheet on one flat solid chroma-green background. Six equal-width horizontal cells, no text or grid. Groom always uses ordinary BIG black tuxedo form with bow tie, round glasses and long ponytail; bride wears white wedding dress and veil. (1) Couple face one another, groom at left holds a classic orange fire flower and bride's hand. (2) Groom kneels on one knee and holds one of bride's hands, eye contact. (3) Groom remains kneeling and presents a ring with both hands; bride shyly covers her mouth. (4) Both stand front-facing and happily toss pink/white petals. (5) They face each other and jointly hold a red heart in both hands. (6) They embrace; bride's face is in the foreground and a red heart floats above their heads. Full figures, clear silhouettes, hard pixel edges, small NES-style palette.

橙色烟花由确定性像素绘制脚本生成，没有使用额外的生成式图像提示词。
