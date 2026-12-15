# 01 · SWEET BEAT!（大肥鱼的可爱壁纸01~）

- 创意工坊 id：`3856450382`
- 源工程：`musedash-design/web/whale-cute-01/`
- 构图脚本：`musedash-design/compose_golden.py`；动态拆层：`make_web.py`
- 真 WE 工程：`projects/myprojects/whale-cute-01/`
- 预览：`assets/preview-01.jpg`；WE preview 720×720

## 1. 画面公式

- 甜粉奶油底 + **双人主角**：深蓝发鲸鱼女仆娘（主角）与粉发少女，表情/姿态甜系；大占画面，贴纸式白描边。
- 彩虹拱/丝带作为贯穿线，把两个人连起来；指间/黑洞口、鱼、食物贴纸围绕两人漂浮。
- 食物贴纸：团子（dango）、马卡龙、草莓、饭团、棒棒糖、布丁——各自独立生成、白底抠图、白描边 + 软投影 + 轻微旋转。
- 底部粉蓝柔光海浪，配 halftone 点与柔焦光斑，营造“大班文艺汇演/偶像舞台”的甜度。
- 大字 `SWEET BEAT!` 为画面第一标题，`大肥鱼的可爱壁纸01~` 是工坊标题；标题与小角标/贴纸层级分清。

## 2. 配色（design_lib.py）

`CREAM 255,246,236` / `PINK 255,175,213` / `HOTPINK 255,105,180` / `LAV 205,180,255` / `MINT 168,240,222` / `SKY 183,228,255` / `BUTTER 255,226,122` / `CYAN 126,240,230` / `PEACH 255,214,193` / `GOLD 218,162,70` / `INK 58,34,64`。
大面积奶油粉 + 蓝/薄荷/薰衣草，HOTPINK/BUTTER 只做强调。

## 3. 静态合成

- `design_lib.py` 提供 `S=2`、`make_bg` 渐变+径向 glow、`draw_sun`、`draw_halftone` 等。
- `compose_golden.py` 里生成：背景、彩虹（多层弧+高光）、海浪、halftone、光斑、标题、贴纸白描边/投影、角色与食物摆放；`S=2` 绘制后 LANCZOS 缩到 2560×1440。
- 成品 `out/…png` → 复制到 `whale-cute-01`（web 工程产物名视 make_web.py 而定）。

## 4. 动态拆层（最省素材的一种套路）

`whale-cute-01/` 实际文件：
`base.png`、`final.png`、`mask_rainbow.png`、`mask_rainbow_glow.png`、`mask_waves.png`、`sprite_blackhole.png`、`sprite_fish.png`、`sprite_food_dango.png`、`sprite_food_lollipop.png`、`sprite_food_macaron.png`、`sprite_food_onigiri.png`、`sprite_food_pudding.png`、`sprite_food_strawberry.png`、`sprite_hero.png`、`layout.json`、`index.html`、`project.json`。

**关键：同一张 `final.png` + 三张遮罩拆出会动的层**，不需要把每个元素都重画/重导出：
- `#rainbowWrap`（mask_rainbow）：`rbHue 16s linear infinite`，做色相循环。
- `#rainbowGlowWrap`（mask_rainbow_glow，`mix-blend-mode:screen`，`filter:blur(14px) saturate(1.7) brightness(1.18)`）：`glowPulse 4.6s` + `glowHue 16s`，让彩虹泛光呼吸。
- `#wavesWrap`（mask_waves）：JS 音频驱动 `translateY/scaleY/brightness/saturate`。
- `#wavesShine`（同一 mask_waves，screen + blur）：跟随同 transform，opacity 随音频；高光海浪。
- 独立 sprite 层：`sprite_hero`（rubber 弹性微动）、`sprite_fish`（rubber，不同延迟）、6 个 `sprite_food_*`（sway 摇摆，不同 `--dur/--delay`）、`sprite_blackhole`（holePulse 呼吸缩放+旋转+增亮）。
- `.sprite` 用 `left/top/width/height` 内联定位；`layout.json` 保存布局坐标（便于复用/调整）。

**音频**：
- `window.wallpaperRegisterAudioListener` 回调里取平均振幅，`amp` 平滑（`amp += (a-amp)*0.12`）；无 WE API 时用模拟节拍（`sin` + 尖峰）驱动，浏览器也动。
- 音频只驱动海浪 + shine + 改变黑洞 pulse duration；其他靠 CSS keyframes 循环。

## 5. 工程与发布

- `project.json`：title `大肥鱼的可爱壁纸01~`；type web；version 6；contentrating Everyone；tags Anime；workshopid `3856450382`。
- **注意**：01 的 description 没有作者行、project.json 也没有 `author` 字段；02 起才统一为 `作者：明风之月 & 大肥鱼（DeepSeek）`。若更新 01，可以顺手补（但需重新走发布/审核）。
- 舞台封面缩放、坐标写法见 `references/web-animation.md`。

## 6. 可复用要点

1. **遮罩拆层**比全元素独立导出省很多；尤其适合彩虹、海浪、光效这类“形状复杂但不换位置”的区域。
2. **音频响应 + 模拟节拍兜底**是动态壁纸的“活起来”利器；但只驱动 1–2 层。
3. **弹性/摇摆微动**让静态贴纸不僵：幅度必须小（scale ±0.5–1%、旋转 ±2°），不要像果冻乱晃。
4. **贴纸有白描边+投影**= 甜系贴纸感；数量控制（6 个食物 + 1 鱼 + 1 黑洞），主体仍最大最亮。
5. 标题与角色争第一眼的问题：01 的字很抢，但仍让两个角色的脸是焦点；这是 01 甜系风格可接受的。
6. 发布前真 WE 试听/试看；创意工坊可能进审核队列。
