# ComfyUI 素材生成（01/02/03 实战口径）

## 0. 这台机器上的已知环境

- ComfyUI：`D:\ComfyUI-AKI\`；启动：
  ```bash
  cd /d/ComfyUI-AKI
  ./python/python.exe main.py --listen 127.0.0.1 --port 8188
  ```
  日志：`D:\ComfyUI-AKI\comfy-server.log`。闲下来就停掉（释放显存）。
- 模型：**WAI Illustrious**（SDXL/Illustrious 系），实测参数 **steps 28、CFG 6.0、sampler `euler_ancestral`、scheduler `normal`**。批量 4–8 张/次，选完后重新生成。
- 本系列生成的是**白底角色/道具素材**，后续全部由 Pillow 合成；不要让模型直接画海水、星空、标题字、UI——这些必须由代码/图形保证可控。
- 导出格式：ComfyUI 菜单 **Export (API)** 得到 API-format JSON（`{"3": {"class_type": ...}}`）；UI-format（`{"nodes": [...]}`）不能直接给 `comfy_batch.py`。新 ComfyUI 在设置里开 dev mode options 才会看到该菜单项。

## 1. 批跑 API 脚本

```bash
# 1) 先把 API 工作流 + prompt 列表准备好
python scripts/comfy_batch.py --workflow wai.api.json --prompts-file prompts.txt \
  --negative "lowres, bad anatomy, bad hands, extra digits, missing fingers, fused fingers, text, watermark, signature, username, logo, blurry" \
  --count 4 --seed-base 1000 --out raw/hero --prefix hero --batch-size 1

# 2) 先验证节点识别/改值对不对（不联网）
python scripts/comfy_batch.py --workflow wai.api.json --prompt "1girl, white background" \
  --count 2 --dry-run --save-workflow --out raw/_dry

# 3) 结束/失败：脚本会打印 HTTP 错误与 node_errors；检查工作流里 KSampler 的
#    positive/negative 是否直连/可追溯到 CLIPTextEncode，否则用 --positive-node 6 指定。
```

脚本做的事：沿 sampler 的 `positive/negative` 链接回溯 `CLIPTextEncode` 并替换文本；改采样器 `seed/noise_seed`；改 `SaveImage` 的 `filename_prefix`；提交 `/prompt`；轮询 `/history`；用 `/view` 下载输出。只用标准库。

**注意**：若工作流里有多个采样器/多个 `CLIPTextEncode`（refiner、风格节点等），脚本会把同一 prompt 写到所有正/负文本节点；不确定时先 `--dry-run --save-workflow` 看改后的 JSON。

## 2. 提示词结构（可直接照抄，按主题替换方括号）

**质量与画风**
```
masterpiece, best quality, high resolution, anime illustration, clean lineart, soft cel shading,
[palette: pastel pink / aqua / deep night blue], cute, dreamy
```
**角色**
```
1girl, [whale maid archetype: long navy-blue hair, whale tail, maid headdress, white frilled apron / mature tall sister],
[expression: gentle smile / eyes closed / side glance], slender, detailed hair
```
**姿态/构图**
```
[01] two girls, standing close, ... full body
[02] sitting on a giant tilted soda cup, leaning, full body
[03] top-down view, lying on stomach, back view, face turned to the side, one hand resting under head,
     other arm reaching forward, hair spread out, full body
```
**服装与道具**
```
white frilled maid outfit, thighhighs, white stockings; props: [onigiri, macaron, strawberry, pudding, lollipop, dango]
```
**背景（只为抠图）**
```
white background, simple background, no background elements, isolated
```
**光线**
```
soft lighting, rim light, [warm/cool] glow, no harsh shadow
```
**03 的避坑**：只生成**纯白底角色**；**不要**让模型画“水面 / 水线 / 星空 / 镜像 / 标题字 / UI”——水线是后期用几何椭圆 + 蒙版画出来的（`TH=26.5°`、`ECX/ECY=1980/1140`、`ERU/ERV=800/600`），星空/鱼群/标题由代码生成。模型只管角色和少量道具。

**负向（常备）**
```
lowres, bad anatomy, bad hands, extra digits, missing fingers, fused fingers, extra arms, extra legs,
wrong proportions, cropped, out of frame, text, watermark, signature, username, logo, ugly, blurry,
jpeg artifacts, white background artifacts, simple background with patterns
```
（白底需要保留时不要把 `white background` 放负向；想避免残留阴影可加 `shadow` 但可能损失体积感，自己权衡。）

## 3. 三张的素材清单（按实际工程）

### 01 SWEET BEAT!
- 主角：鲸鱼女仆；配角：粉发少女（两位均白底抠图）。
- 道具贴纸：草莓、马卡龙、饭团、布丁、棒棒糖、团子/甜甜圈（独立 sprite，白底单物）。
- 彩虹、海浪、文字、黑洞口、心形高光等：**代码生成**（`compose_golden.py`）。
- 抠好的 sprites 进入 WE：`sprite_hero.png`、`sprite_fish.png`、`sprite_food_*.png`、`sprite_blackhole.png`，另有 `mask_rainbow*.png`、`mask_waves.png`（从终稿 `final.png` 拆出的遮罩）。

### 02 AQUA POP!
- 主角：鲸鱼女仆（白底）；大泡泡、倾倒大汽水杯、大碗、冰块、水母、柠檬太阳、大浪、气泡母题（饭团/小马/螃蟹/耳机/墨镜）。
- 实际生成/裁切素材（工程 `whale-aqua-02`）：`hero.png`、`bubble.png`、`bowl.png`、`bub_plain1-3.png`、`bub_onigiri/pony/crab/headphones/sunglasses.png`、`jelly1/2.png`、`cubes.png`、`rays.png`、`top.png`、`mask_wave.png`、`base.png`、`final.png`。
- 太阳/水面/字/水花/光晕：代码（`compose_aqua.py`）。`jelly1/2` 是**无脸水母**（不要表情）。

### 03 DREAM POP!
- 角色：俯视背影修长御姐（四轮候选 `assets_dream4/top_i..l.png`，选用 `top_l`）。
- 抠图清理链：`top_l.png → top_l_clean.png → top_l_clean2.png → top_l_clean3.png → top_l_clean4.png`
  - clean：单连通域 + 去浅蓝水纹；
  - clean2：MinFilter(5)+GaussianBlur 收边；
  - clean3：清掉**腿间封闭白底**（bbox 完全包含法，见抠图章节）；
  - clean4：alpha 轻模糊 + 阈值，修顺洞边。
- 其他全部代码：水面、星云、写实星（`real_star_sprite`）、水下正片叠底、Add 高光（`pale / rim_all / glz / dots / eye / sub`）、鱼群（`fish_layer`）、水线椭圆盆地 + 涟漪、标题。
- 不需要：行星、灯笼、气泡、Zzz、徽章、月脸、卡通脸——最后都删了。

## 4. 选择与迭代经验

1. **不要一张定生死**：每次 4–8 张，先看缩略图定构图，再看 100% 看脸/手/袜/发丝。
2. **先构图后精修**：先挑“姿态/构图对”的，白边、杂毛、手指等后期清；不要为了局部完美选一张构图不对的。
3. **03 俯视最难**：明确写 `top-down view, lying on stomach, back view, face turned to the side, one hand under head, other arm reaching forward`；若模型画成站姿/半身，直接换 seed，不要在错误构图上硬修。多轮候选（`top_i..l`）是正常的。
4. **白袜/白服装**：白底生成后**不要用全局白阈值抠图**；用 flood，否则白袜、白蕾丝会出洞。保留源图，方便回头重新抠。
5. **道具单物化**：饭团/小马/螃蟹等各自单独生成、单独裁切，才能做独立浮动/破泡动画；不要一张“道具堆叠图”再分。
6. **文字/水印**：prompt 里反复强调 `no text, no watermark`；图中若出现文字贴纸，宁可不选，避免去字修图。
7. **模型画不好的空间关系用代码**：水线、镜像、倒影、光的颜色、星体形状、缩放和位置都在 Pillow/Web 里做。模型只负责角色和道具的“像”。03 的“写实星”是代码生成，不是模型画——所以最后能精准换掉丑行星。
8. **保存路径**：生成原始候选到 `assets_dream4/`、`assets_aqua*/` 等；不要覆盖原始图；裁切/清理产物另存带版本名。

## 5. 生成前的自检

- [ ] 工作流是 API-format；模型/步数/CFG/sampler 正确（WAI：28 / 6.0 / euler_ancestral / normal）
- [ ] prompt 里明确白底、单/双人、全身、姿势；道具独立生成
- [ ] 分辨率适合全身（SDXL 类建议竖图，如 832×1216 / 896×1152；不要一味 1024²）
- [ ] 负向覆盖坏手/多指/文字/水印
- [ ] `comfy_batch.py --dry-run` 通过；ComfyUI 端口 8188 可访问
- [ ] 准备足够的输出目录与前缀，不覆盖历史候选
