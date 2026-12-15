---
name: cute-wallpaper-engine
description: 大肥鱼的可爱壁纸 · Wallpaper Engine 动态壁纸全流程（主力三张 01/02/03 完整案例）：ComfyUI 生成角色素材 → 白底抠图与清理 → Pillow 2K 海报合成（正片叠底/添加双层高光/镜面水线/贴纸标题）→ Wallpaper Engine Web 动态分层（遮罩、音频响应、气泡、海浪、鱼群、涟漪）→ 真 WE 编辑器发布 Steam 创意工坊与更新。适用于二次元可爱风 2560×1440 动态壁纸、拆层动画、project.json、批量上传与系列化发布。
license: MIT
---

# 大肥鱼的可爱壁纸 · Wallpaper Engine 全流程

> 这份 skill 把 **00–03 号**作品（主力三张：**01 SWEET BEAT! / 02 AQUA POP! / 03 DREAM POP!**）从头到尾怎么做的，压成可复用流程。
> 配套脚本在 `scripts/`，网页模板在 `templates/`，三张拆解在 `references/case-*.md`，审美/构图/字体在 `references/art-direction.md`，发布踩坑在 `references/publishing.md`。
> 默认目标：**真 Wallpaper Engine（Steam）Web 项目 → 真 WE 编辑器发布到创意工坊**，不是第三方注入器。

---

## 0. 什么时候用、最后交付什么

**适用**：做 2560×1440 可爱/艺术风动态壁纸；把 AI 角色图做成海报；给静态图拆层加动效；写 WE `project.json`；在真 WE 里走发布；系列化上新（00→03 那种）。

**最终交付包**（每张壁纸都应齐）：

| 交付物 | 说明 |
|---|---|
| `DREAM_POP_03.png` 等 | 2560×1440 最终静态稿 |
| `*_preview.jpg` / `preview.jpg` | 1600×900 校验预览 + WE 用 720×720 / 16:9 缩略图 |
| `web3/whale-dream-03/` | 完整 Web 工程：`index.html`、`base.png`、图层素材、`preview.jpg`、`project.json` |
| `projects/myprojects/whale-dream-03/` | 真 WE 工程目录（与 web 工程同步） |
| `大肥鱼的可爱壁纸03~.zip` | 分发/备份（建议包含 `README.md`） |
| `README.md` | 标题、作者、主题、动态说明、工坊链接、日期 |
| 创意工坊链接 | 上传成功后回填 `workshopid` / `workshopurl` |

**署名约定**（本系列）：
- 00：`大肥鱼（DeepSeek）`（纯代码手搓纪念版）
- 01 起：`作者：明风之月 & 大肥鱼（DeepSeek）`，从 02 起写在**描述第一行**与 `author` 字段里。
- **Steam 页面的“作者”永远是上传账号**，WE 的 `author` 只是工程元数据；人类署名务必放进描述/标题可见处。

---

## 1. 环境与路径（先按本机修改）

| 作用 | 本系列实测值（示例） | 备注 |
|---|---|---|
| 工作区 | `E:\主项目工作区\` | 建议每张壁纸一个 `<主题>-pop\` 成品目录 |
| 源/构图脚本 | `E:\主项目工作区\musedash-design\` | `compose_golden.py` / `compose_aqua.py` / `compose_serene.py` |
| ComfyUI | `D:\ComfyUI-AKI\python\python.exe main.py --listen 127.0.0.1 --port 8188` | 日志 `D:\ComfyUI-AKI\comfy-server.log` |
| 模型 | WAI Illustrious（SDXL 系），28 步，CFG 6.0，`euler_ancestral` + `normal` | 批 4–8 张选；生成完可停掉 ComfyUI 释放显存 |
| Wallpaper Engine | `E:\SteamLibrary\steamapps\common\wallpaper_engine\` | `projects\myprojects\<slug>\`；`wallpaper64.exe` |
| 字体 | `C:\Windows\Fonts\`：`impact.ttf`、`ariblk.ttf`、`comicbd.ttf`、`msyhbd.ttc`、`georgiai.ttf`（03 衬线斜体） | 字体是视觉资产，标题别用默认字体 |
| Python | Pillow + numpy；不需要 cv2/scipy | 本系列全部用 `Image.alpha_composite` + numpy 混合；本 skill 脚本同样只用 Pillow+numpy |

**工具调用要点**
- shell 是 Git Bash 风格（`/e/...`），Python 里用 Windows 路径（`E:\...`）或 `os.path`；给 Win32 截图/剪切板脚本传**反斜杠 Windows 路径**。
- 没有 `tee`，用 **python heredoc 做字符串替换**时要小心 `]:`、引号、转义；改完立即 `python -c "import ast; ast.parse(...)"`。
- 中文字符串统一 `open(..., encoding="utf-8")` / `json.dump(..., ensure_ascii=False)`；控制台乱码不代表文件错。
- 用 `PYTHONIOENCODING=utf-8` 或直接看文件/截图，不要和 PowerShell 的默认编码较劲。

**本 skill 自带脚本**
| 文件 | 用途 |
|---|---|
| `scripts/comfy_batch.py` | 用 ComfyUI API（API 格式工作流）批量换 prompt/seed 生成、轮询 `/history`、从 `/view` 拉图 |
| `scripts/cutout.py` | 白底抠图（默认 flood 保留角色内部白色细节）、连通域过滤、按框清除封闭白洞、边缘羽化、暗底 QA 预览 |
| `scripts/pil_helpers.py` | `radial_sprite`、`brushed_ellipse`、`brushed_stroke`、`add/screen/multiply`、`text_sprite`、`gradient`、`make_preview` |
| `scripts/ui.py` | Win32 点击/拖动/按键/贴文本/看剪贴板/窗口枚举/聚焦 + 全屏截图（发布 WE 用） |
| `templates/index.template.html` | 2560×1440 固定舞台 + cover 缩放 + 图层/遮罩/气泡/音频响应/涟漪的通用 Web 模板 |
| `templates/project.template.json` | WE Web 工程元数据模板（含署名行） |

---

## 2. 七步流程（按顺序，每步留证据）

### 2.0 立项：先定“这一张要让人记住什么”

- 写 5 行 brief：**主题名 / 3 个画面母题 / 主色调 5 色 / 主体占比 / 动效 2–4 个**。
- 系列化原则：每张都要有**同一系列识别**（2560×1440、大肥鱼角色、标题字体层级、“~”的标题结尾、Anime / Everyone），但**构图与情绪要差开**：
  - 01：双人 + 彩虹 + 甜食，热闹甜粉（**SWEET BEAT!**）
  - 02：大汽水杯 + 巨泡泡 + 海浪，清爽苏打（**AQUA POP!**）
  - 03：俯视镜湖 + 星光鱼 + 低对比衬线字，安静沉醉（**DREAM POP!**）
- 构图先手画/文字摆位：主体落在 1/3 线上还是对角线？标题从哪里切进负空间？哪里留暗部？
- **不要先堆细节**。先确认 2560×1440 缩到 25% 时还能读出：主体、主题字、1 个最亮的视觉焦点。

> 深入：`references/art-direction.md`

### 2.1 AI 素材生成（ComfyUI）

1. 启动 ComfyUI（`D:\ComfyUI-AKI\python\python.exe main.py --listen 127.0.0.1 --port 8188`），确认 `/` 或 `/queue` 能开。
2. 在 ComfyUI 里搭好 WAI Illustrious 工作流：步数 28、CFG 6.0、`euler_ancestral`、`normal`；**导出 API 格式**（`Export (API)`，一个 dict，不是 UI 的 `nodes` 数组）。
3. 准备**白底/浅底角色图**：`white background, simple background, full body` 等约束对抠图友好；主体与道具分开生成、分开裁切，方便做贴纸和浮动层。
4. 批 4–8 张，按“脸/手/比例/构图/白边残留”挑，不将就；挑中后裁切、镜像、清边、必要时补生成局部。
5. 用 `scripts/comfy_batch.py` 把 prompt 列表 + seed 批跑起来：
   ```bash
   python scripts/comfy_batch.py --workflow wai_illustrious.api.json \
     --prompts-file prompts.txt --negative "lowres, bad anatomy, text, watermark, signature" \
     --count 4 --seed-base 1000 --out raw --prefix hero
   # 先离线验证：加 --dry-run；查看 --save-workflow
   ```
6. 生成完停掉 ComfyUI，别让它吃显存；保存原始候选（`assets*`）和最终选用编号。

**本系列实例**：
- 01：主角/配角 + 彩虹 + 甜甜圈/马卡龙/草莓等食物贴纸；
- 02：鲸鱼女仆 + 大泡泡 + 碗 + 无脸水母 + 冰块 + 螃蟹/小马/耳机/墨镜/饭团气泡；
- 03：俯视背影修长御姐，反复 `top_i..l` 四次候选，最终用 `top_l`；侧脸/枕手臂/伸臂；白袜高光与腿间白底是后期大坑。
- 03 复盘：**“水线”这种几何/空间关系必须用版式与蒙版写死**，不要指望模型每次都画对。

> 深入：`references/comfyui-prompts.md`

### 2.2 抠图与清理

**推荐顺序**
1. 先 `--list-white` 看白色连通域（背景最大、袜/蕾丝/眼睛高光、封闭白洞全在里面）。
2. 默认 **flood** 抠图：只把**与画布边缘连通**的白色变透明；这样白袜、蕾丝、高光都能留下。
3. 要是角色内部有“被包围的白洞”（例如小腿之间透出的白背景），用 `--clear-enclosed-white x0,y0,x1,y1`：它只删**bbox 完全落在框内**的白色连通域。**先看清 bbox，框要大过白洞、但不能罩到旁边的袜面高光**。
4. 连通域过滤：`--keep-largest`（当背景/碎片多）或 `--min-area`；再 `--feather 0.9`（边缘柔化/去锯齿）。
5. 用 `--preview` 生成暗底图，放大手脚/头发/袜口看白边、缺口、硬边；必要时 `--mode key`（全部白变透明）但要更仔细核对白袜与高光。
6. 多视角裁切保留源 PNG；构图时再缩放。

```bash
python scripts/cutout.py raw.png cut.png --preview cut_on_dark.jpg
python scripts/cutout.py raw.png cut.png --list-white
python scripts/cutout.py raw.png cut.png --clear-enclosed-white 930,600,1200,780
python scripts/cutout.py raw.png cut.png --mode key --keep-largest
```

**03 的教训（务必看）**：
- 背景白色连通域里有 `area=10462` 的高光块和 `area=6366` 的腿间白洞；**只按面积/亮度或中心点选会误删袜面高光**，做出一个“腿上破洞”。用**bbox 完全包含**筛选 + 看 bbox 才不会错（腿间白洞 `(945,635,1187,751)`，旁边高光 bbox 更靠左/上，不被框住）。
- 去洞后要把洞边的近白碎屑一并清掉再羽化，否则裤腿/袜边锯齿很显眼。
- 03 后期把腿间白洞清掉后，人物小腿间透出的是深水底色（这是要的效果），不是漏图。

> 深入：`references/case-03-dream-pop.md`、`scripts/cutout.py` 顶部说明

### 2.3 静态稿合成（Pillow，2× 超采样）

- 画布：`S=2`、`W,H=2560,1440`，在 5120×2880 上画，最后 `resize((2560,1440), LANCZOS)`。
- **背景**：渐变 + 星云/散景/光斑/星点/纹理；不要纯色。
- **主体**：透明底抠图缩放、旋转、镜像；先定影子/接地，再放主体；给主体单独的“角色光”（背景色影响）而不是贴纸感。
- **文字**：标题用重字形字体（Impact/Arial Black/Comic 系做 01/02；Georgia italic 做 03），逐字上色/错落/描边/投影；标题一定落在负空间，且**不要抢过主体的第一眼**（03 用低对比 `(152,150,202,134)`）。
- **贴纸**：白描边 + 投影 + 轻微旋转，只放 4–7 个主副母题；每个贴纸都要有“为什么在这”。
- **光与气氛**：
  - 主光：大面积冷/暖渐变 + 主体轮廓光；
  - 氛围：雾带、气泡、halftone 点、云雾；
  - 03 的**两层添加高光**：先用源色大面积揉匀铺淡色底（`brushed_ellipse`，大 blur），再点缀小高光/发丝/肩胛/腰窝/裙褶/袜面/眼高光；别在第一步就撒亮点。
  - 03 的**水下处理**：水线是**环绕臀部的圆形盆地**；水下人物区域用正片叠底叠深水色（`tint_blend_rgba(..., mode="multiply")` 或合成到背景），再加湿边、焦散、涟漪；上半身保持暖肤与夜色融合。**不要用一条斜直线切人物**。
  - 03 的**鱼光映身**：在人物身上用添加层（Linear Dodge）铺淡青色底 + 青/金点缀，对应下方鱼群位置；鱼群自身另层发光。
  - 03 的**星体**：右上主星 + 左下副星 + 远处三星；热白核心、暖内晕、冷外晕、细星芒、细光环、水面细分涟漪；**不再用带脸/卡通环的行星**。
- **质感润色**：轻微噪点/颗粒、暗角（vignette）、对比与饱和度检查；别过曝（白袜最容易糊成一块白）。
- **保存**：`out/07_dream_pop.png` → 复制到成品目录；另存 1600×900 预览。
- **可复现**：合成脚本写成一个 `build(skip=(), out_name=...)` 函数；调参用参数/常量，别手工改图。`skip` 用于拆层出透明素材（动态工程直接复用同一套坐标）。

**常备工具箱**：`scripts/pil_helpers.py`；复杂特效参考本仓库外 `musedash-design/design_lib.py` 的 `make_bg / draw_sun / draw_halftone / ...` 以及 `compose_serene.py` 的 `real_star_sprite / fish_layer / ripple_h`。

> 深入：`references/art-direction.md`、`references/composition.md`

### 2.4 动态工程（真 WE Web 格式）

**核心原则**：先有静态整图；再把**需要动的**元素拆成透明层（同一 2560×1440 坐标系、同一套摆放坐标），`index.html` 只做：舞台缩放 + 层级 + CSS/JS 动效。

1. **拆层**：`base.png`（不含要被单独动画的部分） + `hero.png` / `fishA.png` / `fishB.png` / `stars.png` / `twinkles.png` / `mask_*.png` / `bubble_*.png` 等；`final.png` 是静态完整图，配合 mask 可以让海浪/彩虹局部动。
2. **舞台**：固定 2560×1440，JS 设 `--s = max(innerWidth/2560, innerHeight/1440)`，`transform: translate(-50%,-50%) scale(var(--s))`，`transform-origin: 50% 50%`，`overflow:hidden`（cover，不留黑边）。
3. **动效**（按发行风格选，2–4 个就够）：
   - 01：彩虹色相循环、彩虹泛光、海浪音频响应（`window.wallpaperRegisterAudioListener` + 模拟节拍兜底）、角色橡皮微动、食物摇摆、指尖黑洞呼吸；
   - 02：气泡上升 + 破开（JS 生成 + CSS keyframes，`--dur/--delay/--drift/--rise` 变量）、巨浪右→左滑动渐隐、太阳呼吸、水母漂浮、角色/泡泡弹性；
   - 03：两群鱼以不同速度游动（`fishA/fishB` 平移）、臀部水线圆形涟漪扩散（4 个 `.rip` 椭圆 keyframes，错峰）、写实星光呼吸、星尘闪烁。
4. **性能**：图层 ≤ 10；只动 `transform/opacity`；大图 `will-change`；避免每帧画 canvas；`mix-blend-mode: screen` 只给光效层。
5. **音频**：`tryAudio()` 里注册 `wallpaperRegisterAudioListener`，失败/超时回落模拟节拍；WE 里生效，普通浏览器里也好看。
6. **校验**：
   - 本地起 `python -m http.server 8777`，浏览器打开，截图对比静态稿（层级/位置/颜色/遮罩有没有错）；
   - 看控制台无错误；看动画是否实际在动（间隔截图或肉眼）；
   - **必须再拷贝到真 WE `projects\myprojects\<slug>\` 用 WE 跑一遍**（CEF 与普通浏览器对 mask/blend 表现可能不同）。
7. **project.json**：见 `templates/project.template.json`。常用字段：`title`、`description`（作者第一行）、`file: "index.html"`、`type: "web"`、`version: 6`、`preview: "preview.jpg"`、`contentrating: "Everyone"`、`ratingsex/ratingviolence: "none"`、`tags: ["Anime"]`、`general.properties.schemecolor`、`general.supportsaudioprocessing: true`、`author`。上传成功后会多出 `workshopid` / `workshopurl`。

> 深入：`references/web-animation.md`、`templates/index.template.html`

### 2.5 真 WE 安装、测试、发布（最容易翻车的一段）

1. 拷贝工程：`musedash-design\webN\whale-...` → 成品目录 → 真 WE `projects\myprojects\whale-...`（目录名英文/连字符）。
2. 应用测试：
   ```powershell
   & "E:\SteamLibrary\steamapps\common\wallpaper_engine\wallpaper64.exe" -control openWallpaper -file "E:\SteamLibrary\steamapps\common\wallpaper_engine\projects\myprojects\whale-dream-03\index.html"
   ```
   等 3 秒，WE 主界面右栏会显示当前壁纸；确认动效/音频/贴图都正常。
3. 打开**编辑器**：WE 库点新缩略图 → 打开编辑器；或者已开编辑器时 `文件→…` 选工程。**WE 库和编辑器的标题都叫 `Wallpaper UI`**，先用 `scripts/ui.py wins Wallpaper` 看 hwnd/rect，别点错窗口。
4. 发布：`创意工坊` 菜单 → `发布到创意工坊`（或 Prepare for publishing）→ 核对标题/类型/年龄分级（G）/可见性（公开）/描述 → 必要时粘描述（UTF-8 文件 + `ui.py pastefile`）→ `发布`。
5. 等进度：上传会走 45%→95%→“上传成功…可能暂时在审核队列中，无需操作，等待通过即可”，期间**不要连点**；>= 40 秒很正常。
6. 复制链接：弹窗里点“复制创意工坊 URL”，`python scripts/ui.py clipget` 读取；也可读 WE 工程 `project.json` 的 `workshopid/workshopurl` 确认。
7. 回填同步：把 WE 里更新后的 `project.json` 同步回成品目录、源码 web 目录、zip；README 写链接；标题/描述/作者行复核。
8. 更新：以后改同一个 WE 工程重新发布，应保持同一 `workshopid`；不要删 `myprojects/whale-...`。

> **发布坐标 & 踩坑（必须读）**：`references/publishing.md`。里面有 03 的完整 UI 流程、窗口位置/坐标示例、foreground 被抢、欢迎弹窗、复制 URL 等实战记录。

### 2.6 收尾与交付

- 检查清单：静态 PNG / 预览 / Web 工程 / WE 工程 / zip / README / 创意工坊链接 / project.json（含 workshopid）/ 署名第一行 / 停止 ComfyUI / 关闭验证用 http.server。
- 复盘：把这次新踩的坑写回 `references/troubleshooting.md`，系列下一张直接规避。

---

## 3. 质量门（全部通过才算完）

**设计与静态**
- [ ] 2560×1440；缩到 25% 仍能读出主体 + 标题 + 1 个最亮焦点
- [ ] 标题与作者行正确（01/02/03 是“大肥鱼的可爱壁纸NN~”，注意 00 用的是繁体“可愛壁紙”）
- [ ] 白袜/蕾丝/高光没有被抠图误食；腿间/腋下等封闭区域无白底残留
- [ ] 人物肢体自然、脸/手无崩；眼睛高光是柔和圆光+小亮点（不要十字星）
- [ ] 高光分两层：先铺淡色，再点缀；肤色/袜面不过曝
- [ ] 03 水线是环绕臀部的圆形盆地（弧线+同心涟漪），不是斜直线
- [ ] 03 星体是写实星光（无脸、无卡通环）；鱼群数量/亮度够但不抢主体
- [ ] 贴纸有白描边+投影、数量克制；文字不压主体脸
- [ ] Multiply 的水下融合自然；Add 光来自源色

**动态 Web**
- [ ] 2560×1440 舞台 cover 缩放（不同窗口比例无黑边/裁切正确）
- [ ] 图层同坐标系、无错位；蒙版/混合模式在真 WE 里正常
- [ ] 2–4 个动效，节奏克制、不抢主体；无闪烁/不跳变
- [ ] 普通浏览器 + 真 WE 都看过；控制台无错误
- [ ] 鼠标锁/滚动条/选中/拖拽已禁用

**WE 与工坊**
- [ ] `project.json` 各字段齐全；标题/描述/作者正确；`file` 指向 index.html
- [ ] 真 WE 能加载、能播放、能循环
- [ ] 上传成功提示出现；URL 已复制；`workshopid/workshopurl` 写回所有副本
- [ ] zip 与 README 已更新
- [ ] 记住：**作品在审核队列期间可能暂时搜不到**，不是失败

---

## 4. 三张主力案例速查

| | 01 SWEET BEAT! | 02 AQUA POP! | 03 DREAM POP! |
|---|---|---|---|
| 标题 | 大肥鱼的可爱壁纸01~ | 大肥鱼的可爱壁纸02~ | 大肥鱼的可爱壁纸03~ |
| 情绪/母题 | 双人、彩虹、甜食、粉 | 鲸鱼女仆坐倾倒大汽水杯、巨泡泡、冰碗、柠檬太阳、无脸水母、大浪 | 俯视修长背影、一手枕头一手前伸、圆形水线、写实星、星光鱼群、低对比字 |
| 构图公式 | 双主角 + 彩虹拱 + 漂浮甜食；粉蓝柔光海浪 | 中心英雄 + 巨大泡泡 + 底部碗/冰块 + 四角母题（水母/海浪/太阳） | 对角线（左上头/臂→右下腿脚）；主体塞满；大负空间给星与标题 |
| 关键技法 | 贴纸白描边+投影；彩虹/海浪遮罩层；音频驱动 | 倾斜 -18°；弹泡泡；贴纸气泡上升破开；右侧→左大浪 | 2× 超采样；Multiply 水下；Add 双层高光；椭圆水线；鱼光映身；写实 star sprite |
| 动效 | 彩虹色相/泛光、海浪音频、橡皮微动、食物摇摆、黑洞呼吸 | 气泡升/破、巨浪滑、太阳呼吸、水母浮、弹性 | 双鱼群游、圆形涟漪扩散、星光呼吸、星尘闪 |
| 源工程 | `web/whale-cute-01`；`compose_golden.py`；`make_web.py` | `web2/whale-aqua-02`；`compose_aqua.py`；`make_web2.py` | `web3/whale-dream-03`；`compose_serene.py`；`make_web3.py` |
| 工坊 id | 3856450382 | 3856461667 | 3856689156 |
| 拆解 | [case-01](references/case-01-sweet-beat.md) | [case-02](references/case-02-aqua-pop.md) | [case-03](references/case-03-dream-pop.md) |

**00 号附录**（纯代码/图形手搓、无扩散模型的纪念版，id `3856471600`，标题保留繁体“大肥鱼的可愛壁紙00~”）：见 [case-00](references/case-00-handdrawn.md)。它证明同一套 Web 发布链路连“不生成图”也能用，并作为 01 的对照收藏。

四张预览见 `assets/preview-sheet.jpg`（2×2：00/01/02/03）。

---

## 5. 高频翻车清单（先看这个）

1. **抠图误删白袜/高光**：不要按亮度全局删白；用 flood；封闭白洞用 `--clear-enclosed-white` 且先看 bbox。
2. **白边/贴纸感**：抠图边缘羽化 + 人物颜色受背景光影响 + 接触阴影；不要直接把白底图贴上去。
3. **高光过曝**：03 的白袜变成一条白色块，是 Add 层太猛/太多；先降 Add 强度与数量，再加轮廓光，整体宁暗勿爆。
4. **水线画错**：03 一开始是斜直线切人物 → 用户明确要求“水线环绕臀部做出圆形体积”。改成椭圆盆地 + 同心环 + 涟漪；**水是空间关系，不是一条直线**。
5. **行星丑**：03 的带脸/卡通环行星全删，换写实星光（核心/内晕/外晕/细星芒/细光环），加水面涟漪；**不写实就删掉，不要硬修**。
6. **人物小腿间白块**：除了 Add 过曝，也要查抠图里被包围的白底；两者都要处理后看暗底放大图。
7. **WE 窗口点错**：库和编辑器都叫 `Wallpaper UI`；每次动作前 `ui.py wins` + `focus` + 截图；foreground 可能被其他 App 抢走，导致点击落在别的窗口（真的发生过）。
8. **上传中连点/误关**：等“上传成功”再操作；复制 URL 可能要多点一次按钮；以 `project.json` 的 `workshopid` 为准。
9. **作者署名**：Steam 的作者=上传账号；把 `明风之月 & 大肥鱼（DeepSeek）` 放进描述第一行 + `author` 字段；01 就漏了描述里的作者行，02/03 才修正。
10. **图片/预览模式**：Pillow `RGBA` 存 JPG 会抛 `cannot write mode RGBA as JPEG`，先 `.convert("RGB")`。
11. **`--list-white` 的坐标是原图坐标**；裁切/缩放后要换算，不要拿另一个分辨率下的 bbox。
12. **Windows/Git Bash/编码**：路径、UTF-8、无 tee、PowerShell 输出编码；`--dry-run` 先跑通再连服务器。
13. **ComfyUI 常驻**：生成后没人用就停掉，别占着显存；启动日志看 `comfy-server.log`。
14. **别过拟合旧图**：每次根据用户最新反馈改，不要抱着上一版权重不放；改完展示成品再继续。
15. **审核队列**：上传成功≠立刻公开；提示“暂时在审核队列”属正常，等通过。

---

## 6. 使用/安装这份 skill

- DSH：把本目录（含 `SKILL.md`）复制/符号链接到用户技能根，例如：
  - `~/.dsh/skills/cute-wallpaper-engine/`（本机全局）
  - 或当前项目 `.dsh/skills/cute-wallpaper-engine/`
  - 或在 DSH「技能中心 → 导入」选本仓库 zip；技能名 `cute-wallpaper-engine`，建议勿改名以免触发冲突。
- 其它 Agent Skills 运行时：把本目录作为 skill 放到你的 skills 目录，入口是 `SKILL.md`（YAML frontmatter 里 `name`/`description` 必须非空）。
- 需要本机有：Windows（发布/自动化部分）、Python + Pillow + numpy、ComfyUI（生成部分可选）、真正的 Wallpaper Engine（Steam）。不需要 Docker/GPU 才能看模板；生成素材要 ComfyUI。
- 许可：MIT；署名与案例来源见仓库 `README.md` 与 `LICENSE`。案例图片（01/02/03/00 预览）仅作流程示例；自行发布时遵守你所用模型与素材的许可。

> 先读 `README.md` 看效果图与快速开始；做新的一张时，从第 2.0 步重新走，不要复制上一张的调色板硬套。
