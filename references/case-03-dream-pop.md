# 03 · DREAM POP!（大肥鱼的可爱壁纸03~）

- 创意工坊 id：`3856689156`（上传成功时处于审核队列）
- 源工程：`musedash-design/web3/whale-dream-03/`
- 静态合成：`musedash-design/compose_serene.py`；动态拆层：`make_web3.py`
- 素材：`assets_dream4/top_i..l.png`（选用 `top_l`）+ `assets_dream4_cut/top_l_clean*.png`
- 成品：`dream-pop/DREAM_POP_03.png`、`DREAM_POP_03_preview.jpg`、zip `大肥鱼的可爱壁纸03~.zip`
- 真 WE 工程：`projects/myprojects/whale-dream-03/`
- 预览：`assets/preview-03.jpg`

## 1. Brief 与最终画面

**情绪**：俯视镜湖、安静沉醉、星月甜梦。**构图**：人物趴在水面，从左上（头/肩/枕在头下的手）沿对角线延伸到右下（臀/腿/脚），几乎塞满两个角；只露**侧脸**，另一只手臂慵懒伸向前方。**修长御姐**形态的鲸鱼女仆。
**水**：水线不是斜直线，而是**环绕臀部的圆形盆地**；臀/裙/腿/脚沉入水下，以**正片叠底**叠深水蓝绿；上半身暖肤融进夜色。
**母题**：写实星（右上主星、左下副星、右上小远星）、星云、云雾带、暗淡星光鱼群、鱼群冷光**映在她身上**、极低对比衬线标题 `Dream Pop!` 与小 `03`。
**明确删掉**：环形行星/月牙行星（及其脸）、灯笼、气泡、Zzz、徽章、可爱表情、月脸、卡通行星脸。

## 2. 素材生成与抠图链

- 四轮候选 `assets_dream4/top_i..l.png`；用 `top_l`（俯视背面/侧脸）。
- 清理链：
  1. `top_l.png → top_l_clean.png`：单连通域 + 去浅蓝水纹。
  2. `→ top_l_clean2.png`：MinFilter(5) + GaussianBlur(1) 收边。
  3. `→ top_l_clean3.png`：清**小腿之间被包围的白底**。
  4. `→ top_l_clean4.png`：alpha 轻模糊（GaussianBlur 1.15）+ 阈值（<26→0，>238→255，中间线性）+ 0.55 blur，边更顺。
- **腿间白块（真实坑）**：
  - `top_l_clean2.png` 里白色连通域：`area=10462 bbox=(888,542,1136,686)` 是**上方腿袜面高光**；`area=6366 bbox=(945,635,1187,751)` 才是**腿间白洞**；另有 `area=987 bbox=(1048,728,1116,760)` 小碎块。
  - 第一次只按“面积大的白块”删，删掉了腿袜高光 → 人物腿上一个透明大洞（发现后回退重做）。
  - 正确做法：先打印连通域 bbox/中心，选**bbox 完全落在腿间区域**的连通域；不清任何高光。对应 `scripts/cutout.py --list-white` + `--clear-enclosed-white 930,600,1200,780`。
- 黑色/浅蓝水纹残留要清；边缘羽化后才不会出现锯齿黑边（`top_l_clean4`）。

## 3. 静态合成（compose_serene.py）

- 画布 2560×1440（S=2 绘制后缩回）。底：夜水渐变 + 星云 + 星点 + 雾带（`mist_ribbon`）。
- 人物：`top_l_clean4.png` 缩放 **2.15**，中心摆到 **(1320,760)**。
- **圆形水线盆地**（关键几何）：
  - `TH=26.5°`，`ECX,ECY=1980,1140`，`ERU,ERV=800,600`；`uu/vv` 投影 → `q`、`phi`；
  - `thr=1+0.028 sin(5φ+0.7)+0.016 sin(9φ+0.2)+0.009 sin(13φ+1.1)`（水线轻微起伏，但整体是圆的）；
  - `m_raw=clip((thr-q)/0.050+0.5,0,1)**1.15`（1=水下：臀、腿、脚）；`dist=(q-thr)*620`。
  - 水下：`sub` 区域叠 `tint (0.34,0.52,0.76)`（multiply，约 0.76） + 深色 0.18；保留水下高光/腿形。
  - 湿边：`wet` 在 `|dist|<15` 内侧，Add 冷白低 alpha；`above` 内有效。
  - 水线弧：沿椭圆边界采样 1440 点，找出与人物轮廓相交的连续弧段；画断续 `wlA/wlB` 冷白波光线 + 小高光；不在人体处不画整圈。
  - 同心涟漪：围绕臀部中心 `(1550,880)` 的 4–5 圈大椭圆（alpha 18–58，宽 2）；截掉 `above` 区域（`alpha *= 1-above_frac`）；再在弧段端点附近画 4 圈小同心椭圆 + 柔光。
  - 水下焦散：`m_raw` 内 Add 很低 alpha 的 caustics 光条/环。
- **Add 高光**（先淡后亮、源色）：
  - `pale`：大范围 brushed_ellipse（暖/薰衣草/冷青，blur 44）→ `add_on(...,0.78)`；
  - `fish_base`：鱼光淡青底（大范围，blur 34）→ `add_on(...,0.94)`；
  - `rim_all`：方向轮廓光 → 0.86；
  - `glz`：小范围椭圆/stroke（含白袜、肩胛、腰窝、裙褶、脚背等）→ 1.0；
  - `dots`：小点；`eye`：眼睛柔光 + 小白点（圆光，**无十字星**，约 0.6）；
  - `sub`：水下冷光（0.5）；`fish_acc` + `fdots`：鱼光点缀（青/金小笔触与点，1.0）。
  - 所有 hero 层乘 `a_np`；水下层/鱼光乘 `(0.45+0.55*clip((y-600)/650))`，头少、下身多。
  - **过曝修正**：白袜/腿侧过亮时降 Add；03 最后还删掉了小腿中间的白色块（两处来源：腿间包围白底 + 高光/鱼光过曝；都要处理）。
- **鱼群**：
  - `fish_layer(77)` 120 条 + `fish_layer(999)` 121 条；前景鱼用 `above_for_fish=1-above_frac` 遮罩，避免游到水面以上的皮肤/脸上。
  - 下方加群 50 条：中心 `(1500,1000)(1720,1090)(1950,1200)(1310,860)(2160,1300)(1560,930)` 附近；`glow=True` 加小光晕。
  - 水中柔和鱼光 bloom（screen，0.6）；数量多但整体暗、小（长 10–26px，alpha 64–118），不抢主体。
- **写实星体**（`real_star_sprite`，替代卡通行星）：
  - 核 R×0.075 白、内晕 R×0.26 暖、外晕 R×0.78 冷（指数 1.25）、faint 1/(1+(r/1.8R)²)；4 条细星芒（水平 3.1R/amp .40，垂直 2.3R/.26，45°/135° 1.1R/.10）；细光环 r≈.95R（.035）。
  - `ripple_h` 小位移 + 条带，GaussianBlur(1.0–1.1)，`screen_on2`：主星 (2070,335) R=215 strength .82；副星 (470,1075) R=150 strength .68；远星 (2405,860) R=72 strength .55；各带同心椭圆涟漪（低 alpha）。
- **标题**：Georgia italic（`C:\Windows\Fonts\georgiai.ttf`），颜色约 `(152,150,202,134)`，位置 `(2130,780)`；小 `03`；无描边、无强光；几乎融进夜色。
- 其他：星点/星尘、云雾；不放过曝的白色。
- 输出 `out/07_dream_pop.png`；拷到 `dream-pop/DREAM_POP_03.png`；1600×900 预览。

## 4. 动态工程（whale-dream-03）

- 文件：`base.png`（skip fish/planets）、`star_primary.png`、`star_secondary.png`、`twinkles.png`、`fishA.png`、`fishB.png`、`index.html`、`project.json`、`preview.jpg`。
- `make_web3.py`：
  1. `build_serene(skip=("fish","planets"), out_name="_web3_base.png")` → base（保留人物/水线/高光/标题/雾）。
  2. 用 `real_star_sprite`/`ripple_h` 按同坐标生成主/副星透明层（`mix-blend-mode: screen`，呼吸动画）；星尘层。
  3. 用同一套椭圆参数算 `above`（人物 α ×(1-m_raw)），`1-above` 乘到鱼层 alpha 上：`fishA`（seed 77）、`fishB`（seed 999 + 下方群带 glow）；这样鱼不会盖住水面以上皮肤。
  4. 复制上一版静态稿出 `preview.jpg`（1280×720）。
- `index.html`：
  - 舞台 2560×1440 cover；`base` z1；`fishA/fishB` 用 `fishDriftA/B` 缓慢平移（42/56s alternate，±30px，opacity .9）；`twinkles` 5.6s 闪；`star_primary/secondary` 屏幕混合 + 呼吸（7.6/11.5s，scale 1→1.035）；`.ripwrap` 在 `(1550,880)` 旋转 26.5°，4 个主 `.rip`（560×420）+ `alt` 组 3 个（420×310，中心 `(1320,790)`），`rippleOut 15s`，错峰；低 alpha 细线（不要呼啦圈）。
  - CSS 里无外链；全部本地图。
- 校验：`python -m http.server 8777` 浏览器截图对比；真 WE `openWallpaper -file` 应用测试；控制台无错误。

## 5. 项目信息

```json
{
  "title": "大肥鱼的可爱壁纸03~",
  "description": "作者：明风之月 & 大肥鱼（DeepSeek）\n\nDREAM POP! —— 俯视镜湖：……",
  "author": "明风之月 & 大肥鱼（DeepSeek）",
  "type": "web", "version": 5/6, "file": "index.html",
  "contentrating": "Everyone", "tags": ["Anime"], "preview": "preview.jpg",
  "workshopid": "3856689156"
}
```

（03 最初 project.json 的 `type` 写成了 `"Web"`、`version` 5，WE 接受并发布；为与 01/02 一致，建议后续统一 `"web"` + `6`。）

## 6. 这一张学到的（尤其给下一张）

1. **用户会看图说话**：水线、行星、白块、鱼光、动态都是看图后具体指出的；每次改一处，重出图+预览+展示；不要一口气大改全部。
2. **水是空间关系**：水线绕臀部做圆，不是直线；椭圆 mask + 同心涟漪 + wet band + caustic 才能有“体积”。
3. **星体要写实**：带脸/卡通环的行星删掉，用真实星光的核/晕/芒/环；不够写实就删，不要硬修。
4. **Add 高光很猛**：先淡后亮、少而准；白袜/腿侧过曝是典型事故；鱼光也要克制（映身不是照亮整个下身）。
5. **抠图白洞 vs 高光**：先看连通域 bbox，再决定删哪一个；删完看暗底放大图；腿间等封闭白底要专门清。
6. **鱼群要藏好**：前景鱼不能盖住水面以上的脸/背/手；`above_for_fish` 遮罩；背景鱼不要跑到标题上。
7. **动效少而慢**：静水的动态要慢；涟漪不要太多太亮；星光只呼吸，不闪瞎。
8. **WE 双窗口与焦点**是真实事故；每次 `wins/focus/rect/shot`，别盲点。
9. **上传等待**：50 秒以上正常；成功页复制 URL、同步 project.json/zip/README；审核队列不是失败。
10. **交付整理**：静态/预览/web/WE/zip/README 全部同版本；ComfyUI、本地 server 收尾关掉。
