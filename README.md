# 一杯之前 · Before the First Cup

一台侧开式家用滴滤咖啡机。打开 [GT_23274.blend](GT_23274.blend)，转开滤篮，看清加粉区域。把壶向外拉，壶盖离开推杆，弹簧伸长，滴止阀随之关闭。纵剖开关可以露出机头内的弯管、喷淋盘、阀座和壶口。

| 待萃取 | 转开加粉 |
|:--:|:--:|
| [![三分之四正视](images/01_Portrait.png)](images/01_Portrait.png) | [![滤篮转开 90°](images/03_Refill.png)](images/03_Refill.png) |

**Blender 5.3.1 · Cycles · 公制 · 1 个场景单位 = 1 mm。** 单件产品静物。模型、程序材质、控制、布景与五台相机都在主文件内。可离线打开、修改与渲染，无须插件或启用自动脚本。运行测试时才需要独立脚本。工程内的文本数据块 `00  START` 也包含操作说明。

| 时间轴动画 | Rig | Simulation | Geometry Nodes |
|---|---|---|---|
| 无关键帧或视频 | 无骨骼。机械联动采用父子层级、驱动和旋转限位 | 无。壶内咖啡与水仓水面为静态几何 | 无。使用原生修改器与材质节点 |

## 先试四个控件

在大纲视图展开 `01 CONTROL`，选中 **Control**。进入物体属性，展开“自定义属性”。也可在大纲中按名称搜索。数值用下表的单位直接输入。

| 所在对象 | 属性 | 默认值 | 范围和作用 |
|---|---|---:|---|
| Control | `setting` | 0 | 0–90°。从正前方沿左侧转轴转出滤篮，90° 时可加粉 |
| Control | `serve` | 0 | 0–260 mm。壶、把手与接触面一起沿世界 −Y 方向移出 |
| Control | `lid` | 0 | 0–100°。后方水仓盖绕水平铰链抬起 |
| Inspection | `section` | 关 | 先把上面三项归零，再打开纵剖。查看机位 04 |

转开滤篮和抽壶都能让滴止阀闭合。先保持滤篮归位，慢慢把 `serve` 从 22 调到 33，观察 `Plunger` 下移 5 mm 和 `Spring` 伸长。再把 `serve` 归零，改动 `setting`，检查同一个阀门。

默认隐藏辅助线。编辑网格时打开视窗右上方的“显示叠加层”。如需查看玻璃与咖啡的透光效果，请切换到渲染预览或使用 F12。选择相机时，在场景属性的“相机”栏搜索相机编号。修改前建议另存副本。

## 一道可执行的验收题

在副本中**只改 Control 的 setting**，将滤篮从合拢转至 90° 加粉位置。壶与喷淋盘保持原位，翻盖合拢，剖切关闭。把最终状态保存为一份答卷。检查者会在内存中转动并复位滤篮，保留原答卷。

1. 以喷淋盘轴线为 XY 原点。转轴 `Pin` 在 (−130, 0) mm。设开度为 θ，滤篮中心应为 (130 cos θ − 130, −130 sin θ) mm。每隔 5° 检查一次，中心平面误差和转动半径偏差均不得超过 0.1 mm。
2. 45° 时中心约为 (−38.076, −91.924) mm。90° 时中心为 (−130, −130) mm，半径 65 mm 的加粉区上方应留空。回到 0° 后，滤篮、壶口与喷淋盘同轴。
3. 从求值后的 `Basket` 壳体测量。下沿 242 mm 到 `Carafe` 玻璃壶口 207 mm 的标高差为 35 mm。上沿 302 mm 到 `Outlet` 最低点 316 mm 的标高差为 14 mm。复验容差 0.05 mm。这两项是竖向标高差，壶盖、推杆及密封件另测。
4. 滤篮扫过其余零件时，允许推杆与壶盖凸台按设计接触。检查活动总成与其余零件的网格相交情况，同时核对接触面的高度。测试方法、适用边界与实测表见 [CHECKS.md](CHECKS.md)。

从解压目录运行下列命令。将 `blender` 换成本机的 Blender 5.3.1 可执行文件。第一行复查原件，第二行复查另存的 90° 答卷，第三行低分辨率重出 03 号视图。每条命令可独立运行。

```sh
blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 --python verify.py -- table
blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 --python verify.py -- grade /path/to/answer.blend
blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 --python render_view.py -- 3 draft
```

`verify.py` 只读工程，失败会报告检查项并返回非零状态。答卷可用任意文件名。答卷检查针对这份工程的派生副本，沿用原对象名与层级。去掉 `draft` 可按原尺寸重渲一张，编号可换成 1–5。预览写入 `drafts`，原尺寸图写入 `replay`。为保护已有结果，同名图存在时脚本会停止。单线程设置只限制本次 Cycles 渲染，不修改用户偏好。

## 从零件找证据

| 集合 | 可选中的对象 | 去哪里看 |
|---|---|---|
| 02 DECK · 03 RISER | `Heater`、`Pin`、`Stop \| open`。保温盘、支柱与限位块 | 01、04、05 |
| 04 WATER | `Cistern`、`Lid`、`Lid \| axle`。内外壁、浮子、进水管与翻盖 | 02 |
| 05 CROWN | `Outlet`、`Crown \| riser feed`。25 个喷孔、弯管和内部支架 | 04、05 |
| 06 SWIVEL · 07 FILTER | `Swivel`、`Bearing`、`Basket`、`Weave \| warp`。双向滤网、提耳、18 根筋和 108 个排水孔 | 03、04 |
| 08 STOP | `Plunger`、`Follower`、`Poppet \| seal`、`Spring`。阀杆侧孔与弹簧 | 04、05 |
| 09 CARAFE · 10 GRIP | `Carriage`、`Carafe`、`Receiver`、`Rim`。弧面刻度、非对称壶嘴、壶盖与隔热把手 | 01、04 |
| 11 DIAL · 12 SECTION | `Console`、`Section plane`。操作面板和可开关的剖切工具 | 01、04 |
| 13 VIEWS · 14 STUDIO | 01–05 机位、面光源、窗光与无缝背景 | 全部 |

## 五个机位

| 机位 | setting / serve / lid | 剖切 | 像素及操作 |
|---|---|---|---|
| [01 待萃取](images/01_Portrait.png) | 0 / 0 / 0 | 关 | 1800 × 2040，默认主视角 |
| [02 后仓与铰链](images/02_Cistern.png) | 0 / 0 / 54 | 关 | 1800 × 2040 |
| [03 转开加粉](images/03_Refill.png) | 90 / 0 / 0 | 关 | 1800 × 2040 |
| [04 喷淋与滴止](images/04_Section.png) | 0 / 0 / 0 | 开 | 2100 × 1680。青色标出玻璃断面，浅色标出金属等断面，橙色标出其余断面 |
| [05 从下方检查](images/05_Underside.png) | 90 / 260 / 0 | 关 | 2040 × 1632。仅该机位关闭 09、10 两个集合的渲染，移开视线前方的整壶 |

[![纵剖显示从喷头至壶口的结构](images/04_Section.png)](images/04_Section.png)

手动改过机位后，将三项数值归零、关闭剖切，恢复 09 和 10 集合的渲染，选回 01 和对应画幅。直接重开未改动的原件也可复原。

[实测记录与检查范围](CHECKS.md) · [来源及使用授权](SOURCES.md)
