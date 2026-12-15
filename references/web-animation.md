# Web 动态工程手册（真 WE Web 格式）

> 关键认知：动态壁纸不是“重做一张图”，而是**把静态稿拆层**，让其中 2–4 个可动元素动起来。所有层共享同一 2560×1440 坐标系与摆放坐标；`index.html` 只负责舞台缩放、层级、遮罩与动画。

## 1. 工程目录与命名

```
web3/whale-dream-03/
├─ index.html          # 入口（纯静态页面 + CSS + 少量 JS）
├─ base.png            # 已合成静态底（不含单独动的层）
├─ final.png           # 静态完整图（可选；供 mask 遮罩叠层用）
├─ hero.png            # 透明主体（若需单独动/呼吸）
├─ stars.png / star_primary.png / star_secondary.png
├─ twinkles.png        # 星尘
├─ fishA.png / fishB.png
├─ mask_wave.png       # 海浪/彩虹的遮罩（L 或 RGBA，与原图同尺寸）
├─ preview.jpg         # WE 预览（建议另存 720×720 检查裁切）
└─ project.json
```

- 目录名用 ASCII/连字符：`whale-cute-01`、`whale-aqua-02`、`whale-dream-03`。WE 的 `myprojects` 目录与 zip 内目录同名。
- 素材全部**相对路径**，禁止外链（离线壁纸/审核都要求自包含）；文件名小写 + 下划线一致，避免 404。
- 大图 PNG 优化：底图/主体尽量 RGBA 保留透明；图层用 PNG；预览 JPG。

## 2. 舞台（必须一模一样）

```html
<div id="stage">
  <img class="layer" src="base.png" .../>
  <!-- ... -->
</div>
<style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#080b16;}
#stage{position:fixed;left:50%;top:50%;width:2560px;height:1440px;overflow:hidden;
       transform:translate(-50%,-50%) scale(var(--s,0.5));transform-origin:50% 50%;}
.layer{position:absolute;left:0;top:0;width:2560px;height:1440px;pointer-events:none;user-select:none;}
img{display:block;pointer-events:none;user-select:none;-webkit-user-drag:none;}
.screen{mix-blend-mode:screen;}
.masked{-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;
        -webkit-mask-size:2560px 1440px;mask-size:2560px 1440px;
        -webkit-mask-position:0 0;mask-position:0 0;}
</style>
<script>
(function(){
  var stage = document.getElementById('stage');
  function fit(){
    var s = Math.max(window.innerWidth/2560, window.innerHeight/1440);
    stage.style.setProperty('--s', s.toFixed(4));
  }
  window.addEventListener('resize', fit); fit();
})();
</script>
```

- `max()` = **cover**：不黑边、不露底；代价是 16:9 完美，4:3/超宽会被裁边。主体与标题必须留在安全区。
- 不要用 `background-size: cover` 代替舞台缩放（子元素还要定位）；不要用 `transform: scale()` 加在 `body` 上。
- z-index 规范：`base < stars/glow < waves < hero < fish/front < bubbles < ripples < UI`。
- 记住：`img` 的高度必须按原图像素/比例写死或 100% 宽高；不要用 `object-fit` 改变层内坐标。

## 3. 拆层策略（按案例）

### 01（遮罩拆层，最省素材）
同一张 `final.png` 配合三张遮罩：
- `mask_rainbow.png`：彩虹区域；CSS `hue-rotate` 循环（`rbHue 16s linear infinite`）。
- `mask_rainbow_glow.png`：泛光；`mix-blend-mode: screen` + `filter: blur/saturate` + 呼吸 + 色相循环。
- `mask_waves.png`：海浪；`wavesWrap` 做音频驱动的 `translateY/scaleY` + `brightness/saturate`；`wavesShine`（screen + blur）跟同 transform、opacity 随音频。
- 独立 sprites：`sprite_hero.png`、`sprite_fish.png`、`sprite_food_*.png`、`sprite_blackhole.png`，用 `left/top/width/height` 摆成与静态稿相同位置。`rubber`（弹性微动）、`sway`（食物摇摆）、`holePulse`（黑洞呼吸）。
- 音频：`window.wallpaperRegisterAudioListener(cb)`；用 `tryAudio()` + `setInterval` 兜底，浏览器里用模拟节拍（`sin` + 脉冲）[见 01 `index.html`]。

### 02（对象层 + JS 生成气泡）
- `base.png`（无浪/无气泡/无主体的背景）；`mask_wave.png` + 两层 `.wave-slide`（同图 `final.png` 位移/透明度，`waveSlide 11s` 错开 5.5s）实现**右→左**；`sunGlow` 用 CSS `radial-gradient` 做（不用图）；`rays.png` 旋转 + 呼吸；`heroGroup > hero + bubble` 弹性；`bowl` bob；`jelly1/2` 浮；`cubes/top` 层；气泡容器 `#bubbleLayer` 由 JS 动态创建 `.bub`（随机 left/width/dur/delay/drift/rise），CSS 负责上升/放大/破开（`rise` 关键帧 78–100% 的 scale 1.22→1.7 + opacity 0 就是“破”）。
- 破泡的“啪”靠 scale 突变 + 淡出；不需要粒子系统。
- 气泡素材是独立 PNG（`bub_plain1-3` + 道具气泡）；`bottom:-80px` 从屏幕下方出发。

### 03（光/鱼/水线）
- `base.png` 为“无星、无鱼”的完整场景；`star_primary.png`、`star_secondary.png`（RGBA，`mix-blend-mode: screen`，呼吸）；`twinkles.png`（星尘，闪）；`fishA.png`/`fishB.png`（不同 seed，平移 + 轻微 Y）；`.ripwrap` 四个 `.rip` 椭圆扩散（CSS 纯 border，无图片，`rippleOut` 15s，错峰 3.2s）；`mix-blend-mode` 只用于星。
- 拆层出图（`make_web3.py`）：
  1. `build_serene(skip=("fish","planets"), out_name="_web3_base.png")` → base。
  2. 分别按原坐标生成 `star_primary/secondary.png`（screen 用）——可直接复用 `real_star_sprite`、`ripple_h`、`place`。
  3. 从同一套坐标计算 `above_mask`（人物 α × (1-椭圆水下 m)），把鱼层 alpha 乘 `1-above_mask`，生成 `fishA/B`；这样鱼不会游到水面以上的皮肤/脸上。
  4. 写 index.html + project.json，预览用最终静态缩 1280×720。
- 涟漪椭圆坐标：中心约 `(1550,880)`，容器 `rotate(26.5deg)`；主圈 560×420，副圈 420×310；`@keyframes rippleOut` 0%→scale .60/opacity 0，12% opacity .34，70% .14，100% scale 1.42/opacity 0。**不要 20 圈大亮圈**——会变“呼啦圈”，要低 alpha、细线、少圈。
- 鱼层运动：`fishA 44s ease-in-out infinite alternate` ±30px；`fishB 58s` 反相 + 延迟 -14s；层 `opacity .9`。不要速度太快，静水要慢。

## 4. 音频响应（WE 专属 API）

```js
var audioVals = null, hasAudio = false;
function tryAudio(){
  try{
    if (typeof window.wallpaperRegisterAudioListener === 'function'){
      window.wallpaperRegisterAudioListener(function(arr){ audioVals = arr; });
      hasAudio = true;
    }
  }catch(e){}
}
tryAudio(); setInterval(tryAudio, 1200);

function readAudio(){
  if (!audioVals || !audioVals.length) return null;
  var n = Math.min(28, audioVals.length), s = 0;
  for (var i=0;i<n;i++) s += audioVals[i];
  return Math.max(0, Math.min(1, (s/n) * 1.7));
}
```

- 普通浏览器 `readAudio()` 返回 null → 用模拟节拍兜底，保证页面在没有 WE 的环境也“会动”。
- 音频只驱动 1–2 个层（海浪 scale/brightness、光晕），不要所有东西跟着抖。
- `general.supportsaudioprocessing: true` 别忘了；WE 工程属性里也可以勾音频处理。
- 先用 `window.wallpaperRegisterAudioListener` 的原生回调；不要自己创建 `<audio>` 播放音乐（壁纸不该自带音轨）。

## 5. project.json

见 `templates/project.template.json`。本系列实测能用的字段：

```json
{
  "contentrating": "Everyone",
  "description": "作者：明风之月 & 大肥鱼（DeepSeek）\n\n...",
  "file": "index.html",
  "general": {
    "properties": {"schemecolor": {"order":0,"text":"ui_browse_properties_scheme_color","type":"color","value":"0 0 0"}},
    "supportsaudioprocessing": true
  },
  "preview": "preview.jpg",
  "ratingsex": "none",
  "ratingviolence": "none",
  "tags": ["Anime"],
  "title": "大肥鱼的可爱壁纸03~",
  "type": "web",
  "version": 6,
  "author": "明风之月 & 大肥鱼（DeepSeek）"
}
```

- WE 上传成功后编辑器会写回 `workshopid` 与 `workshopurl`（字符串）。**以 WE 写回的为准**；同步回源码/成品/zip。
- `description` 里换行用 `\n`；第一行写作者。`type` 用 `"web"`（小写；WE 也接受 `Web`，但现网工程 01–03 都是 `web`）。
- `version`：01/02 是 6；新建直接用 6。
- `preview`：先确保文件存在，否则编辑器发布会要求手动添加。

## 6. 校验流程

1. 本地服务器：`python -m http.server 8777`（在工程目录里），浏览器打开 `http://127.0.0.1:8777/`。
2. 截一张图，与静态稿（1600×900）叠加/并排对比：
   - 层是否对齐（元素偏移 = 拆层时缩放/摆放错）。
   - 颜色是否过亮/过暗（`mix-blend-mode` 在普通浏览器与 CEF 的差异）。
   - 遮罩大小/位置对不对（mask 必须是 2560×1440，不要缩成 720）。
   - 检查控制台（`browser_console` 或 DevTools）：404、JS 报错、语法错。
3. 等 2–5 秒再截一张，确认在动（鱼位置/星亮度/涟漪）。
4. 拷贝到真 WE `projects\myprojects\<slug>\`，用 `openWallpaper` 应用；看 WE 主界面右栏/桌面是否正常播放。真 WE 里再过一遍动效与音频（音频要在 WE 里才真正响应）。
5. 关闭本地 http.server；清理未用工程。

## 7. 性能 & 常见错误

- 图层尽量 < 10；不要对 2560×1440 大图做 `filter: blur()` 每帧（会卡）；静态 blur 尽量提前烘进 PNG。01 的 `rainbowGlowWrap img{filter:blur(14px)}` 是固定层，不是每帧新绘制，可以接受；别叠很多。
- `will-change: transform/opacity` 只给会动的层；不要全加。
- 图像模糊/半透明叠层要在 2560×1440 下检查，别只在 720p 预览看。
- `-webkit-mask-image` 和 `mask-image` 都写；mask 图用**等大的灰度/带 alpha PNG**。
- 有些 CSS 混合模式（`screen`、`overlay`）在 WE 的 CEF 版本里支持，但要实测；03 的 stars 用 `screen` 实测通过。若不行，改用普通 alpha 预乘的光晕 PNG。
- 不要引用外链字体/图片；字体用系统字体或转成描边/图片；标题文字若要动，尽量用图片 sprite 而不是实时文本。
- 如果 `index.html` 里同时有 `img.src` 与 CSS 背景引用，文件名大小写要完全一致（Windows 不敏感、发布后 CEF 也按 Windows，但习惯上写准）。
- 更新壁纸后：WE 需要重新加载工程；`myprojects` 里的文件同步后，编辑器/库可能要回到列表重选。发布前确保 `project.json` 的 `preview` 已换新。

## 8. 动效设计原则

- 2–4 个主运动就够；其他只做极轻微的呼吸/漂浮；不要所有元素同时动。
- 节奏：与主题一致（01 甜系可快一点；03 安静要慢、柔）。
- 运动方向要有整体叙事：02 上升/左扫；03 鱼游 + 涟漪向外扩散 + 星光呼吸。
- 音画关系：音频驱动最“大”的层（海浪/光），不要驱动文字/脸。
- 循环：确保动画无缝循环（错开负 delay，避免长尾不动/跳帧）。
- 不要用静态图糊弄“会动”：至少让 2 个不同性质的层真正动起来（形状/位移/光），并隔几秒截图确认。
