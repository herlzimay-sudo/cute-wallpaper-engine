# cute-wallpaper-engine

**大肥鱼的可爱壁纸 · Wallpaper Engine 动态壁纸全流程 Skill**
把「AI 角色生成 → 白底抠图 → 2K 海报合成 → 真 WE Web 动态拆层 → 真 WE 编辑器发布 Steam 创意工坊」做成一个可复用的 skill。

![preview-sheet](assets/preview-sheet.jpg)

| | |
|---|---|
| **01 · SWEET BEAT!** | [预览](assets/preview-01.jpg) · 工坊 id `3856450382` |
| **02 · AQUA POP!** | [预览](assets/preview-02.jpg) · 工坊 id `3856461667` |
| **03 · DREAM POP!** | [预览](assets/preview-03.jpg) · 工坊 id `3856689156` |
| 00 · 手搓纪念版（附录） | [预览](assets/preview-00.jpg) · 工坊 id `3856471600` |

> 主力三张是 01 / 02 / 03；00 是“不生成图、纯代码手搓”的前史对照，收录在附录。
> 创意工坊页面（审核通过后可见）：`https://steamcommunity.com/sharedfiles/filedetails/?id=<workshopid>`

## 这个 skill 能帮你做什么

- 给一张**新的**可爱/艺术风 2560×1440 壁纸：从 brief、构图、ComfyUI 生成、抠图、Pillow 合成、标题/贴纸/光效，到 Web 工程，一步步都有清单与脚本。
- 把现有静态稿**拆层加动效**：固定舞台、cover 缩放、遮罩、屏幕混合、音频响应、气泡上升破开、海浪左右扫、鱼群游动、圆形涟漪扩散、星光呼吸。
- 生成**真 Wallpaper Engine** Web 工程并通过其原生编辑器**发布/更新 Steam 创意工坊**，包括 `project.json`、标题/描述/作者行、上传后回填 `workshopid`。
- 避开这个系列真实踩过的坑：抠图误删白袜高光、腿间封闭白底、Add 高光过曝、水线画成斜直线、卡通行星、WE 双窗口点错、上传中途连点等。

## 仓库结构

```text
cute-wallpaper-engine/
├─ SKILL.md                      # ★ 入口：何时用、环境、七步流程、质量门、案例速查、翻车清单
├─ README.md                     # 本文件
├─ LICENSE                       # MIT
├─ references/
│  ├─ art-direction.md           # 系列识别、配色、字体、构图、贴纸与光效审美
│  ├─ comfyui-prompts.md         # ComfyUI 工作流/参数、prompt 结构、素材批跑
│  ├─ composition.md             # Pillow 2× 合成、Multiply/Add、水面/倒影/星体/鱼群做法
│  ├─ web-animation.md           # WE Web 舞台、拆层、CSS/JS 动效、音频 API、排查
│  ├─ publishing.md              # 真 WE 编辑器发布工坊的逐屏流程与 UI 自动化坑
│  ├─ troubleshooting.md         # Windows/编码/抠图/WE/上传故障表
│  ├─ case-01-sweet-beat.md      # 01 完整拆解
│  ├─ case-02-aqua-pop.md        # 02 完整拆解
│  ├─ case-03-dream-pop.md       # 03 完整拆解（含最后几轮修改的教训）
│  └─ case-00-handdrawn.md       # 00 附录
├─ scripts/
│  ├─ cutout.py                  # 白底抠图 + 连通域 + 按框清除封闭白洞 + 羽化 + QA 预览
│  ├─ comfy_batch.py             # ComfyUI API 批量生成（换 prompt/seed、轮询、下载）
│  ├─ pil_helpers.py             # 光斑/笔触/Add/Screen/Multiply/文字/渐变/预览小工具
│  └─ ui.py                      # Win32 点击/按键/剪贴板/窗口/截图（发布 WE 用）
├─ templates/
│  ├─ index.template.html        # 2560×1440 cover 舞台 + 图层 + 遮罩 + 气泡 + 音频 + 涟漪
│  └─ project.template.json      # WE Web project.json 模板（含署名行）
└─ assets/                       # 4 张预览 + 2×2 预览拼图
```

## 快速开始

1. **安装 skill**
   - DSH：把整个目录放到 `~/.dsh/skills/cute-wallpaper-engine/`（或项目 `.dsh/skills/`），或在「技能中心 → 导入」里选本仓库 zip；技能名 `cute-wallpaper-engine`。
   - 其它 Agent Skills 运行时：把本目录加入 skills 根，入口 `SKILL.md`。
2. **改路径**：新建一张时，按 `SKILL.md` 第 1 节把工作区、ComfyUI、Wallpaper Engine、字体路径换成你的。
3. **按流程走**：`SKILL.md` 第 2 节的 2.0 → 2.6；每一阶段都有质量门（第 3 节）。
4. **用脚本**（路径按你的环境改）：
   ```bash
   # ComfyUI 批量：先导出 API 格式工作流；--dry-run 先离线验证
   python scripts/comfy_batch.py --workflow wai.api.json --prompts-file prompts.txt \
       --negative "lowres, bad anatomy, text, watermark" --count 4 --seed-base 1000 \
       --out raw --prefix hero

   # 白底抠图：先看白色连通域，再决定封洞框
   python scripts/cutout.py raw.png cut.png --list-white
   python scripts/cutout.py raw.png cut.png --preview _cut_on_dark.jpg

   # 发布：窗口枚举 / 聚焦 / 点击 / 粘描述 / 截图 / 读剪贴板
   python scripts/ui.py wins "Wallpaper"
   python scripts/ui.py focus 329602
   python scripts/ui.py shot "E:\\work\\we_pub.png"
   python scripts/ui.py clipget
   ```
5. **看案例**：想抄思路直接读 `references/case-01-sweet-beat.md`、`case-02-aqua-pop.md`、`case-03-dream-pop.md`；想抄动画读 `templates/index.template.html` 与 `references/web-animation.md`。

## 环境要求

- **Windows 11**（真 WE 自动化与 `scripts/ui.py` 需要；纯合成/网页在别的 OS 也能跑思路）。
- Python 3.10+，`Pillow`、`numpy`（脚本只用这两个库，不需要 OpenCV/SciPy）。
- ComfyUI（生成素材用；SDXL/Illustrious 类模型，本系列用 WAI Illustrious，28 步、CFG 6.0、`euler_ancestral` + `normal`）。
- 真正的 Steam 版 **Wallpaper Engine**（`Wallpaper Engine` 编辑器 + 创意工坊账号）。
- 字体：`C:\Windows\Fonts\` 下的 Impact / Arial Black / Comic / 微软雅黑 / Georgia Italic 等。

## 三个案例一句话

- **01 SWEET BEAT!**：两个角色 + 彩虹 + 甜食贴纸的甜粉海报。亮点是**遮罩拆层**：同一张 `final.png` 通过 `mask_rainbow / mask_rainbow_glow / mask_waves` 拆成三个会动的层，再加音频响应与 7 个 sprite。
- **02 AQUA POP!**：鲸鱼女仆坐在倾倒的大汽水杯里，被巨泡泡包住，底下冰碗；柠檬太阳、无脸水母、**18 个气泡从下往上升起并破开**，两条大浪从右往左滑。亮点是**气泡 JS + CSS 变量**与“右→左巨浪渐隐重现”。
- **03 DREAM POP!**：俯视趴在水面上的修长背影，一手枕头、一手前伸；水线是**环绕臀部的圆形盆地**，臀腿以**正片叠底**沉入深水；**添加层分两步**（淡色底→点缀高光）；星体是**写实星光**；水下**星光鱼群**游动，其冷光**映在她身上**；标题是低对比 Georgia 斜体；动效为鱼群游动、圆形涟漪扩散、星光呼吸、星尘闪烁。

更详细的逐张拆解与“为什么这么改”见 `references/`。

## 来源与署名

- 系列作品：**大肥鱼的可爱壁纸 00–03**，作者 **明风之月 & 大肥鱼（DeepSeek）**（00 号署名为大肥鱼（DeepSeek））。
- 创意工坊：
  - 00：`3856471600`
  - 01：`3856450382`
  - 02：`3856461667`
  - 03：`3856689156`
- 本 skill 是这些作品制作过程的复盘与再封装；预览图来自对应作品，仅作为流程示例；作品与图片权利归原作者所有，随附 **MIT** 许可（见 `LICENSE`）。
- 注意：**Steam 工坊页面的作者始终是上传账号**；本系列在 02/03 的 `project.json` 里写了 `author` 并在**描述第一行**写明「作者：明风之月 & 大肥鱼（DeepSeek）」，这是内容署名，不会改变 Steam 账号显示。

## License

[MIT](LICENSE) © 2026 明风之月 & 大肥鱼（DeepSeek）
