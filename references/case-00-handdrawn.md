# 00 · 手搓纪念版（附录，不算“主力三张”）

- 工坊 id：`3856471600`
- 标题：`大肥鱼的可愛壁紙00~（AI原生手搓纪念版）`（注意：这代标题用**繁体**“可愛壁紙”，后续 01–03 用简体“可爱壁纸”）
- 作者：`大肥鱼（DeepSeek）`（**没有**人类署名；01 起才出现“明风之月 & 大肥鱼”）
- 源工程：`E:\主项目工作区\whale-cute-00\`（`index.html`、`preview.png`、`preview.jpg`、`project.json`、`README.md`）；zip `大肥鱼的可愛壁紙00~（AI原生手搓纪念版）.zip`
- 真 WE 工程：`projects/myprojects/whale-cute-00/`

## 怎么做的

- **完全不使用扩散模型**：整张壁画是手写 **SVG**（`viewBox="0 0 1600 1000"`，`preserveAspectRatio="xMidYMid slice"` 全屏铺满）。
- 代码画：背景粉/紫/薄荷渐变 + 白色径向 glow、两个 Q 版女孩（粉发 / 紫发、连帽衫、裙、泡泡）、糖果/星星/云朵/泡泡/彩带、底部舞台、可爱标题等。
- 动画全是 **SVG 元素 + CSS keyframes**：
  - `.bob`（上下浮动，4.4/5.6/3.8s 错开）、`.sway`（摇摆 ±2.5°）、`.twinkle`（星闪 opacity .35↔1、scale .82↔1.1）、`.spin/.rev`（42/64s 旋转）、`.eq rect`（均衡器柱 scaleY .3↔1，各错延迟）、`.drift`（泡泡/小物向上飘 150px + 旋转 + 淡出，9/11/10s）、`.pop`（2.2s 弹性）、`.pulse`（呼吸）。
- 画布比例 1600×1000（16:10）；`slice` 铺满；预览 1280×800；WE 工程只有 `index.html`、`preview.*`、`project.json`，非常轻。
- 描述：`作者：大肥鱼（DeepSeek）\n\n本系列第0代，纯AI代码/图形手搓、无扩散模型外挂，大班文艺汇演画风，与01号对照收藏，见证驯化史`。

## 它的作用

1. **系列起点/对照**：展示“没有生成模型也能用同一 WE Web 流水线”的底线版本，01 是“驯化后”的对照。
2. **证明 Web 发布链路**：00 的成功上传说明真 WE 工程/工坊流程与素材大小/生成方式无关；01/02/03 的发布步骤由此复用。
3. **命名/署名分叉**：00 的繁体标题与助手单独署名 vs 01–03 的简体与双署名——更新系列时若要不破坏连续性，不要改旧标题（除非明确要改并重新审核）。
4. **SVG 动画技巧可复用**：轻量、无位图、代码可读；适合“纯手搓”小作品或加载页；但不如位图海报有设计感/画质。

## 可直接照抄的轻量动效清单

```css
@keyframes bob { 0%,100%{transform:translateY(0);} 50%{transform:translateY(-15px);} }
@keyframes sway { 0%,100%{transform:rotate(-2.5deg);} 50%{transform:rotate(2.5deg);} }
@keyframes twinkle { from{opacity:.35;transform:scale(.82);} to{opacity:1;transform:scale(1.1);} }
@keyframes spin { to{transform:rotate(360deg);} }
@keyframes eq { 0%,100%{transform:scaleY(.3);} 50%{transform:scaleY(1);} }
@keyframes drift { 0%{transform:translate(0,0) rotate(0);opacity:0;} 15%{opacity:1;}
                   75%{opacity:.9;} 100%{transform:translate(26px,-150px) rotate(24deg);opacity:0;} }
```

- 记得 `transform-box: fill-box; transform-origin: center;`，否则 SVG 元素旋转/缩放轴不对。
- 错开 `animation-delay` 负值，让循环看起来不是齐步走；每个元素时长略有差异（3.8–5.6s）。
- 占满窗口用 `preserveAspectRatio="xMidYMid slice"`；16:10 画布在 16:9 屏幕会裁一点，主体需留在中间安全区。

## 发布

沿用同一套 WE 真编辑器流程（见 `references/publishing.md`）；创意工坊可见性公开、Anime、Everyone。
