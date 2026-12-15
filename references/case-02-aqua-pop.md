# 02 · AQUA POP!（大肥鱼的可爱壁纸02~）

- 创意工坊 id：`3856461667`
- 源工程：`musedash-design/web2/whale-aqua-02/`
- 构图脚本：`musedash-design/compose_aqua.py`；动态拆层：`make_web2.py`
- 真 WE 工程：`projects/myprojects/whale-aqua-02/`
- 预览：`assets/preview-02.jpg`；WE preview 720×720

## 1. 画面公式（中心英雄 + 大道具 + 周边母题）

- **鲸鱼女仆娘**坐在一个**倾倒的巨型汽水杯**里（整套主体倾斜约 **-18°**），被一颗弹性**大泡泡**包住；杯口有柠檬片/气泡；杯底落到一个装满冰块的**大碗**。
- 下方/四周：**大碗 + 冰块**、**无脸水母 ×2**、柠檬太阳、放射光线、水花/气泡。
- 母题气泡：`饭团 / 小马 / 螃蟹 / 耳机 / 墨镜`，外加 plain 气泡，从下往上升起并破开。
- 背后：**大浪从右向左**席卷、渐隐、重现；右/左上方留出标题空间。
- 标题：`AQUA` / `POP!` 错落、分色、倾斜（Title 大字形），主次分明；贴纸式气泡道具与字互不遮挡。
- 情绪：清凉、汽水、弹跳、透明感。

## 2. 配色（compose_aqua.py）

```
INK 18,50,64 | TEAL 24,104,122 | AQUA 108,226,230 | CYAN 92,208,236 | SKY 186,236,255
LEMON 255,226,122 | LIME 164,232,148 | CORAL 255,124,166 | ROSE 255,172,200
LAV 190,176,255 | NAVY 22,62,86 | MINT 160,240,230
```

- 大面积青蓝/水蓝（60%）+ 奶白/柠檬太阳暖对比（30%）+ 珊瑚粉/薰衣草母题（10%）。
- 深青/NAVY 用于描边、眼镜、结构阴影；保持“甜而不脏”。

## 3. 静态合成（compose_aqua.py）

- 同一套 `design_lib` 的 S=2、`make_bg`、`draw_sun`、`draw_halftone`、贴纸白描边+投影；椭圆/气泡/水花用代码绘制。
- 生成/裁切素材：`hero.png`（坐姿鲸鱼女仆）、`bubble.png`（透明大泡泡，带高光）、`bowl.png`、`jelly1/2.png`（无脸水母）、`bub_onigiri/pony/crab/headphones/sunglasses.png`、`bub_plain1-3.png`；背景/太阳/水花/标题/光线为代码绘制。
- 输出 `base.png`（不含会动的元素）、`final.png`（完整静态）与 `mask_wave.png`（大浪遮罩）→ 供网页拆层。
- 检查：主体 -18° 后不裁出安全区；大泡泡透明区域的边缘/高光不能被误认为白块；标题不压脸；底部碗/冰块有接触阴影。

## 4. 动态工程（whale-aqua-02）

文件：`base.png`、`final.png`、`mask_wave.png`、`hero.png`、`top.png`、`bowl.png`、`bubble.png`、`jelly1.png`、`jelly2.png`、`cubes.png`、`rays.png`、`bub_*.png`、`index.html`、`project.json`、`preview.*`。

图层与动效（CSS/JS 分工）：
- `#base`（z1）；`.waveMask`（z2，`mask_wave.png`）里两个 `.wave-slide`（同一 `final.png`，`waveSlide 11s linear infinite`，第二个延迟 -5.5s）：**右→左**滑动，透明度 0→.9→.35→0，形成大浪扫过再渐隐。
- `#sunGlow`（z3）：**纯 CSS radial-gradient 圆形光晕**（中心在 1280,720，1520px 圆），`screen` + `sunPulse 4.6s`；不占图片。
- `#raysWrap`（z4，`rays.png`）：`raysSpin 48s` 旋转 + `raysPulse 5.4s`；`screen` + opacity .5。
- `#heroGroup`（z8，整体轻摆 `sway 6.4s`）内有 `#hero`（rubber 弹性）与 `#bubble`（elastic 弹性，3.9s）；`#bowl`（z9，`bowlBob 7.4s` 上下 4px）；`#jelly1/2`（z10，`jellyFloat` 6.6/7.9s，上下 24px + 旋转 ±2° + scaleY 1.05）；`#cubes`（z11）/`#top`（z12）。
- `#bubbleLayer`（z20）：JS 创建 **18 个** `.bub`，从 kinds 列表循环；随机 `left`、`width`（plain 60–160，其它 132–202，onigiri 180–250）、`--dur`（12–23s）、`--delay`（负随机，避免同时出现）、`--drift`（±85px）、`--rise`（-880 ~ -1560px）、气泡内 img 的 `--sway`（2.6–5.4s）；CSS `rise` keyframes 末段 `scale 1.22→1.7` + opacity 0 模拟**破开**；`bubSway` 让每个气泡左右轻摆。
- 舞台：固定 2560×1440 + `--s = max(innerWidth/2560, innerHeight/1440)`；`.layer` 同坐标系；`overflow:hidden`。

**为什么这样做**
- 大浪/泡泡/水母等“形状固定的层”用独立透明 PNG，才能做弹性/浮动；大浪复用 `final.png`，可见区域由 mask 控制，省一张巨大素材。
- 气泡数量多但每个很轻（div+img + CSS transform），比 canvas 粒子简单，WE CEF 友好。
- 气泡破开用 scale 突增+淡出即可；“上升+破”的节奏比数量更重要（随机延迟错开）。

## 5. 项目信息

`project.json`（实测节选）：
```json
{
  "title": "大肥鱼的可爱壁纸02~",
  "description": "作者：明风之月 & 大肥鱼（DeepSeek）\n\nAQUA POP! 海洋苏打主题动态壁纸：……",
  "author": "明风之月 & 大肥鱼（DeepSeek）",
  "file": "index.html", "type": "web", "version": 6,
  "contentrating": "Everyone", "ratingsex": "none", "ratingviolence": "none",
  "tags": ["Anime"], "preview": "preview.jpg",
  "workshopid": "3856461667"
}
```

## 6. 可复用要点 / 本轮教训

1. **倾斜构图**要用整体 group 旋转（`-18°` 左右），不要逐元素各转一个角，否则关系会散；检查所有边不裁出画面。
2. 透明大泡泡需要柔和边缘 + 高光带，否则在蓝底上看不见或像实心圆。
3. 从 02 起把**作者行写进描述第一行**与 `author`（修正 01 的遗漏）；工坊展示的作者仍是上传账号。
4. 无脸水母保留“没有表情”的设定，不要加眼睛嘴巴——那会破坏梦幻感。
5. 海浪的遮罩层必须和 `final.png` 同尺寸、同坐标；滑动的两个层产生“连续浪”，透明度循环避免跳帧。
6. 标题字与气泡可能打架：调节气泡 `left/rise` 避开标题区，或让标题压在最上层（但不要遮角色脸）。
7. 预览 720×720 要检查裁切：中央主体与泡泡是否完整；必要时重出预览。
8. 发布仍走真 WE 编辑器 → 上传（见 `publishing.md`）。
