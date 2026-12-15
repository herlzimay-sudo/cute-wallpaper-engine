# 真 Wallpaper Engine 发布到 Steam 创意工坊（逐屏实战）

> 这是整个流程最“物理”的一段：没有 API，只有原生 Windows UI。原则是**先看窗口、再点击、每几步截图**；坐标只是 2026-12 在 2560×1440、WE 2.9.23（编辑器）/库窗口下的实测值，换机器/分辨率/WE 版本必须重新定位。

## 0. 前置

- 真 WE 安装路径：`E:\SteamLibrary\steamapps\common\wallpaper_engine\`
- 工程目录：`projects\myprojects\<slug>\`（例：`whale-dream-03`），内含 `index.html`、素材、`preview.jpg`、`project.json`。
- `project.json` 先写好 `title`、`description`（第一行作者）、`file`、`preview`、`contentrating`、`tags`、`type`、`version`、`author`；否则发布表单会出现空标题/缺预览，多一步手填。
- WE 客户端与 Steam 已登录；上传需要能访问创意工坊。
- 若 WE 已打开：新拷入的工程通常会出现在库的最前面；没出现就重开 WE 或从编辑器「查看所有项目」里找。

## 1. 先应用测试（CLI）

```powershell
& "E:\SteamLibrary\steamapps\common\wallpaper_engine\wallpaper64.exe" -control openWallpaper `
  -file "E:\SteamLibrary\steamapps\common\wallpaper_engine\projects\myprojects\whale-dream-03\index.html"
```

等 2–3 秒，WE 主界面右侧/桌面出现壁纸；`config.json` 会写入当前壁纸路径。**先确认动态与画面正常再发布**，不然会白等上传。

## 2. 窗口：两个都叫 "Wallpaper UI"

```bash
python scripts/ui.py wins "Wallpaper"
# 例（2560×1440 桌面、WE 2.9.23 实测）：
# 329602 'Wallpaper UI' (663, 207, 2138, 1307)    ← 编辑器
# 983650 'Wallpaper UI' (887, 213, 2346, 1083)    ← 库
python scripts/ui.py focus 329602
python scripts/ui.py rect       # 确认 foreground 真的是它
```

- **必须每次点击前确认前景窗口**。这个会话里真的发生过：DSH/浏览器抢到前台，点击落在 DSH 窗口上，没点到 WE。用 `focus + rect + shot` 三连确认。
- `focus` 的 Alt 轻敲 + `SetForegroundWindow` 是小技巧；仍失败就 `ShowWindow(SW_RESTORE)` + 再点一次，或先点 WE 任务栏图标。
- 编辑器与库的 rect 都可能在启动/切换时变化；每次用 `wins` 取当前 rect 再换算坐标，不要硬编码历史坐标。

## 3. 打开编辑器（两条路）

**A. 从库选缩略图**：库窗口左侧网格第一格通常是最新工程（03 就排第一）；点缩略图 → 右侧「在编辑器中打开」→ 会开/复用编辑器窗口。缩略图可能是方图，只显示主体局部。
**B. 已经开了编辑器，看到欢迎弹窗**：`查看所有项目` → 对话框列出全部 `myprojects` 工程（00/01/02/03 四格）→ 点目标砖 → `确定`。
**C. 编辑器菜单**：`文件` → 打开/最近；或从编辑器切回库。

- 03 的实际流程：点库/误点开了编辑器欢迎页 → 点`查看所有项目` → 选 03 砖 → 确定 → 编辑器标题变为 `大肥鱼的可爱壁纸03~ - 壁纸编辑器`。
- 判定加载成功：编辑器左栏出现 `base.png / fishA.png / fishB.png / index.html / ...` 文件列表，中间预览是目标画面；标题栏带工程名。

## 4. 菜单 → 表单（坐标示例）

编辑器 rect `(663,207)-(2138,1307)`、桌面 2560×1440 时：

| 操作 | 绝对坐标示例 | 说明 |
|---|---|---|
| 创意工坊菜单 | `(852, 247)` | 菜单栏：文件 编辑 视图 创意工坊 帮助 |
| 发布到创意工坊 / Prepare for publishing | `(870, 348)` | 下拉菜单第一项附近；打开表单 |
| 发布按钮 | `(1762, ~790)` | 表单右下，位置随描述长短略变（用截图确认） |
| 复制创意工坊 URL | `(1400, 505)` | 上传成功后的链接框；点击后 `Get-Clipboard` |
| 关闭成功弹窗 | `(1890, 780)` | 成功页右下 |
| 描述输入框 | 表单中部 | 点一下 → Ctrl+A → Ctrl+V（用 `ui.py pastefile` 从 UTF-8 文件粘） |

> 坐标不是规范。**每一屏截一张**看按钮位置，再算坐标；`ui.py shot` 是全屏截图，保存后 `read_image` 看。

**表单核对（03）**：
- 标题：`大肥鱼的可爱壁纸03~`（来自 project.json；注意 `~`）
- 类型：`Anime (动漫)`
- 年龄分级：`大众级 (G)`（`contentrating: Everyone`）
- 可见性：`公开`
- 描述：第一行 `作者：明风之月 & 大肥鱼（DeepSeek）`，随后主题说明（中文）
- 预览图：`preview.jpg`（没有就点 `更改/导入文件` 选 `preview.jpg`；修改后要点`捕获预览`的话看 WE 版本）
- 主题颜色可留默认

**描述粘贴技巧**：
```powershell
# 把描述写入 UTF-8 文件（不要在 PowerShell 里手拼多行字符串）
python scripts/ui.py pastefile "E:\work\_desc_03.txt"
```
`ui.py pastefile` 先把文件内容以 UTF-8 读入再 `Set-Clipboard`，避免中文/换行/引号被 PowerShell 的 here-string 吃掉。粘贴前确保描述框已聚焦、先 Ctrl+A 全选。

## 5. 发布与等待

- 点`发布`后，后台窗口显示“正在上传到 Steam / 正在提交创意工坊项目…”。进度会 45% → 95%，每步都可能停十几秒；95% 后再等 5–20 秒才出现成功页。**不要连点、不要关窗口**。
- 成功页文字（03 实测）：
  > 上传成功。请注意，您的作品可能会暂时隐藏在审核队列中。遇到这种情况时，您无需进行任何操作，只需等待通过审核队列。
- 审核队列是正常流程（01/02/03 都进了队列）；审核期间工坊页可能暂时搜不到/不可见，不是失败。
- 上传耗时与素材大小有关；03 约 5.2MB zip，整段约 40–60 秒。

## 6. 拿到链接并回填

1. 成功页点`复制创意工坊 URL`（或类似字样）。
2. 在终端读剪贴板：
   ```bash
   python scripts/ui.py clipget
   # https://steamcommunity.com/sharedfiles/filedetails/?id=3856689156
   ```
   也可以直接查 WE 工程里 WE 已写回的：
   ```bash
   python -c "import json;print(json.load(open(r'E:\SteamLibrary\...\projects\myprojects\whale-dream-03\project.json',encoding='utf-8')).get('workshopid'))"
   ```
3. **同步**：WE 会把 `workshopid`/`workshopurl` 写进 `myprojects\...\project.json`。把它拷回：
   - 成品目录的 web 工程
   - 源码 `musedash-design\web3\whale-dream-03`
   - zip
   - README（工坊链接、状态“审核中”）
4. `preview.jpg` 在发布时使用；如后续改图，要重新出图/重新提交更新。

## 7. 后续更新 / 修正

- 修改源码工程 → 同步到 `myprojects`（**保留项目的 `workshopid`/`workshopurl`**）→ 编辑器重新加载/重新发布 → 选择更新现有工坊项（若弹窗；WE 会沿用 id）。不要删掉 `myprojects\whale-...`，否则项目身份可能丢。
- 发布前对照 `web-animation.md` 的校验；真 WE 的应用测试通过后，再上传新版本。
- 已发布项目的标题/描述/作者行如需变更，在表单/工坊页面更新（可能要重新审核）。

## 8. 发布 QA

- [ ] 真 WE 能应用、能循环、音频响应（若有）正常
- [ ] 标题/描述/作者/分级/可见性正确；描述 UTF-8 中文正常显示
- [ ] 预览图不是空/旧图
- [ ] 上传成功提示出现；URL 可复制；`workshopid` 写回所有副本
- [ ] 成品 PNG / 预览 / zip / README 全部同步这版
- [ ] ComfyUI / 本地 http.server 已关（释放资源）
- [ ] 工坊页审核期状态已记录（不是失败）
- [ ] （可选）在浏览器中打开工坊链接确认显示正常（审核中可能 404/不可见，正常）

## 9. 容易点错的坑（真实事故）

1. **点击落在 DSH/浏览器窗口**：先 `ui.py focus` 再截图确认；焦点被抢后不要盲点第二下。
2. **库/编辑器混淆**：两个标题都是 `Wallpaper UI`；以窗口 rect、左栏文件列表、标题栏工程名判断。
3. **欢迎弹窗挡住**：点`查看所有项目`，不要试图点空白。
4. **发布按钮位置漂移**：描述多行/字体导致表单高度变化，按钮 y 坐标会变；每次截图找按钮。
5. **上传中途截图/操作**：别点、别 Esc；等成功页。
6. **只更新了成品目录**：忘了同步真 WE `myprojects`，上传的还是旧版（反之亦然）。
7. **`author` 字段被当成 Steam 显示作者**：不是；描述第一行才是给别人看的署名（见 art-direction）。
8. **描述里的 `~` / 引号**：用文件粘贴，别在 PowerShell 命令行里手写；中文破折号/省略号可保留（UTF-8 文件即可）。
9. **预览 720×720**：工坊卡片会裁切，先检查脸/主体没被裁掉，再上传。
10. **分辨率/缩放**：桌面分辨率、WE 版本、窗口位置会变；坐标只是本次实测，必须按当前 rect 重新定位。
