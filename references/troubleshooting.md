# 故障排查表（Windows / 合成 / WE / 上传）

## 图像生成

| 现象 | 原因/处理 |
|---|---|
| 连不上 ComfyUI | `curl http://127.0.0.1:8188/`；看 `D:\ComfyUI-AKI\comfy-server.log`；启动命令 `python main.py --listen 127.0.0.1 --port 8188`；端口占用换端口并同步 `comfy_batch.py --server`。 |
| `/prompt` 返回 400 / node_errors | 看错误里节点 id 与字段；工作流必须是 API 格式；检查模型文件名、VAE、LoRA 是否存在；`--dry-run --save-workflow` 对比改后 JSON。 |
| `comfy_batch.py` 找不到文本节点 | 工作流里 sampler 的 positive/negative 经过很多中间节点或不是 CLIPTextEncode；用 `--positive-node/--negative-node` 指定；或确认导出的是 API 格式、连线未被绕过。 |
| 图一直在队列不动 / 超时 | 可能前面任务排队或模型太大；看 ComfyUI 控制台；增加 `--timeout`；先用小批量 1 张确认。 |
| 生成慢/显存满 | 用完停掉 ComfyUI（关进程/作业）；别一边生成一边跑大合成/视频；批量适当（4–8 张）而不是一次 30 张。 |
| 生成图带水印/文字 | 负向加强；选择时直接淘汰带字的图；不要指望后期修字；道具单独生成。 |

## 抠图 / 合成

| 现象 | 原因/处理 |
|---|---|
| 白袜/白蕾丝/高光被抠掉 | 用了 key 模式或全局亮度阈值。用**默认 flood**；用 `--clear-enclosed-white` 精确清封闭白洞；清完看暗底放大图。 |
| 腿间/腋下/杯子把手间仍白 | 白底被包围，flood 不会清；用 `--list-white` 找 bbox，再 `--clear-enclosed-white x0,y0,x1,y1`（bbox 必须完全落在框内）。千万别拿一个把袜面高光也罩住的大框。 |
| 人物边缘白边/锯齿 | 抠图缺羽化：`--feather 1.0`；去洞后清近白 fringe；合成前再轻微 MinFilter/GaussianBlur；缩小用 LANCZOS。 |
| 洞里/边缘有白色碎屑 | 清洞没带 fringe；将洞 mask MaxFilter(5)，删除近白 + 低色的邻近像素，再 alpha 羽化。 |
| 人物像贴纸 | 没做受光融合/影子/氛围；给人物加环境色与轮廓光；主体不要直接贴纯白底；加接触阴影/倒影。 |
| 白袜一大片纯白/过曝 | Add 高光太多/太强；减 `glz`、`rim`、`fish_acc`；降低 `add_blend` strength；把暖色调亮点换为源色；看 `sub` 冷光是否把袜面冲亮。 |
| 小腿中间莫名白块 | (1) 抠图腿间包围白底（bbox 清洞）；(2) 过曝高光/鱼光；(3) 图形高光落在腿间空隙。分别关掉 Add 层与查 alpha，定位后再改。 |
| Multiply 后太脏/太暗 | 降低 tint strength、提亮关键高光、保持皮肤暖色；Multiply 只作用于水下区域（用椭圆 mask），别全图压。 |
| 水线看起来是直线/突兀 | 03 要求“环绕臀部的圆形体积”：用椭圆盆地 + 同心涟漪（`composition.md` 第 3 节）；水线只在身体交会处显现；wet band 别太宽太亮。 |
| 星体太丑/太卡通 | 换写实 star sprite（核/暖内晕/冷外晕/细芒/细环）并加水面涟漪；不要给星加脸/厚环；降强度避免过曝。 |
| 标题压脸/太抢眼 | 移到负空间；降低对比/alpha（03 约 0.5 alpha）；缩小次要字；不要用纯白。 |
| 图片保存崩溃 | RGBA 不能存 JPEG：先 `.convert("RGB")`；JPEG `quality=90–92`；PNG 关闭不必需的元数据。 |
| `MinFilter` 报错 | 半径必须是正奇数；`GaussianBlur` 不限制；对大图先缩小处理更快。 |
| 程序很慢 | 2560×1440 上避免逐像素 Python 循环；用 numpy 向量化；连通域 BFS 只对 mask 跑；分阶段缓存。 |
| 2× 结果边缘发虚 | 用了双线性缩放或反复缩放；最终一次 LANCZOS 降采样；绘制坐标都乘 S。 |

## 编码 / 路径

| 现象 | 原因/处理 |
|---|---|
| 中文输出乱码 | 控制台 cp936 而已，文件本身如果是 UTF-8 就没问题；写文件 `encoding="utf-8"`；`PYTHONIOENCODING=utf-8`；读图看文件而不是只信 stdout。 |
| Git Bash 路径与 Python 路径不一致 | shell 用 `/e/...`；给 Python `os.path`/Win32 的路径用 `E:\...` 或 `r"E:\..."`；`ui.py shot` 传反斜杠路径。 |
| 字符串替换后语法错 | 多处 `replace` 误伤/重复 `]:`；改完 `python -c "import ast;ast.parse(...)"`；用 anchor assert 确保命中一次。 |
| 没有 tee | Git Bash 这里没 tee：用重定向到文件或用 Python 写文件。 |
| JSON 中文变 `\uXXXX` | `json.dump(..., ensure_ascii=False, indent=2)`。 |

## Web / WE

| 现象 | 原因/处理 |
|---|---|
| 浏览器里页面比静态稿亮/暗/错位 | 拆层时裁剪/坐标不一致；图层顺序错；`mix-blend-mode` 差异；用 1600×900 叠加对比；mask 必须 2560×1440。 |
| 图层缺图/404 | 文件名大小写/扩展名/路径；用 `ls` 核对；外链禁止；预览用 http.server 而非 file://（WE 允许 file://，但本地测试用 http 更稳）。 |
| 动画不动 | 浏览器 `prefers-reduced-motion`？没有；检查 keyframes 名/拼写、animation-delay 是否为巨大负数；是否被其他样式覆盖；对比隔 2 秒截图。 |
| 音效不响应 | 仅 WE 环境有 `wallpaperRegisterAudioListener`；`general.supportsaudioprocessing: true`；`tryAudio` 的定时器要跑；模拟节拍作为浏览器 fallback。 |
| 真 WE 里黑屏/白屏 | 缺素材/`index.html` 失效；WE 日志（`wallpaper_engine\log.log`）；换新工程先在浏览器测；检查 `project.json` 的 `file`。 |
| CEF 里 mask/blend 失效 | 试试都写 `-webkit-mask-*` + `mask-*`；换用预乘 alpha 的 PNG/预烘焙光效，别依赖复杂混合模式。 |
| 鼠标选中/拖拽干扰 | 统一 `pointer-events:none; user-select:none; -webkit-user-drag:none;`。 |
| 任务栏/多屏裁切 | cover 缩放导致；主体/标题留安全区；用 21:9、16:10 窗口分别看；不要改成 contain（会黑边）。 |
| 音频/动画耗 CPU | 降低图层/滤镜数量；不要每帧 blur 大图；`will-change` 只给活跃层；静态底图缓存。 |

## WE 原生 UI / 发布

| 现象 | 原因/处理 |
|---|---|
| 点击没反应/点到别的程序 | 焦点被抢（真实事故）：`ui.py focus` → `rect` 确认前台 → `shot` 看窗口 → 再点。每次只做一个动作。 |
| 分不清库与编辑器 | 两个窗口标题都是 `Wallpaper UI`；用 `wins` 的 hwnd/rect，看左栏是文件列表=编辑器、网格缩略图=库。 |
| 编辑器停在欢迎页 | 点`查看所有项目`→ 选中砖（00–03）→ `确定`；或从库缩略图“在编辑器中打开”。 |
| 找不到新工程 | WE 正在运行时不会总刷新；重开 WE 或编辑器里查找；确认拷进了 `projects\myprojects\`，目录里有 `project.json`。 |
| 发布表单缺预览/空标题 | `project.json` 字段没写好/文件名错；先在工程里补 preview 与 title；表单里可手动选图。 |
| 发布按钮点不到 | 描述多行让表单变高：截图重新算坐标；不要照抄旧坐标。 |
| 上传卡在 95% | 正常，等 5–20 秒；别关窗口/别重复点；看网络（Steam 上传慢）。 |
| 上传失败 | 网络/Steam 掉线/文件过大/路径问题；检查 WE 日志；重试前把 `myprojects` 里的项目补全（含 preview）；确保不是只拷贝了部分文件。 |
| 上传成功但工坊打不开/搜不到 | 审核队列（提示文字已说明）；等通过；不要反复重传。 |
| 找不到工坊 URL | 成功页点`复制创意工坊 URL`；`ui.py clipget`；或读 WE 工程 project.json 的 `workshopid/workshopurl`。 |
| 作者显示不对 | Steam 的作者=账号；描述第一行 & project.json `author` 才是内容署名；要改账号名只能在 Steam。 |
| 更新后工坊没变 | 改的是成品目录不是 `myprojects`；或 WE 需要重新加载/重新提交；确认 workshopid 未丢失。 |
| 剪贴板中文乱 | `ui.py pastefile` 用 UTF-8 文件；先点输入框再 Ctrl+A、Ctrl+V；PowerShell 输出编码设 UTF-8。 |

## 浏览器/工具

| 现象 | 原因/处理 |
|---|---|
| 浏览器截图看起来放大/裁切 | 窗口不是 16:9 时 cover 会裁边；用 16:9 视口或直接看 1600×900 成品；壁纸在 16:9 桌面是正确的。 |
| `ui.py` 在非 Windows 失败 | Win32 依赖；在 Windows 跑；Linux 用 xdotool/别的工具。 |
| 批量改文件脚本误覆盖 | 先 copy 备份；把合成脚本参数化；每次生成写到新 out 名；git/zip 留档。 |

## 发布前 30 秒急救检查

1. `project.json`：title / description 第一行作者 / preview / file / type / version / 分级。
2. 真 WE 里应用一次：能看到画面、循环、动效。
3. 工坊表单截图核对：标题、G、公开、描述、预览。
4. 上传等成功、复制 URL、回填 `workshopid`。
5. 成品 PNG/预览/zip/README 同步；关掉 ComfyUI 与本地 http.server。
