# 一杯之前 · 复验记录

**测试平台**　macOS 27.2.1，Apple Silicon，Blender 5.3.1，内置 Python 3.13.13。关闭自动脚本，使用出厂配置及 CPU 单线程渲染。下列命令在各自的测试目录中运行。命令中的 taskpolicy 仅设置 macOS 进程的后台优先级。跨平台写法见 [README.md](README.md)。

## 六项核对

| 核对项 | 在工程中检查 | 记录和判据 |
|---|---|---|
| 1. 对象与可打开性 | GT_23274.blend，场景 BEFORE THE FIRST CUP | 单件侧开家用滴滤咖啡机。异目录出厂配置打开，见 OPEN 和主视图复渲 |
| 2. 资源完整 | 材质输出、程序纹理、灯光、机位、驱动 | RESOURCES 和 OPEN 检查 29 个材质有效输出、外链路径与链接库。另用只含主文件的目录出图 |
| 3. 原生可编辑 | Control、Inspection、Swivel、Lid、Spring 和 Outlet | MODS、SECTION 与 SWEEP。可取消剖面、恢复参数和逐件修改。驱动均为简单表达式 |
| 4. 专家级细节 | 喷淋孔、微孔底托、提耳、双向金属网、18 根筋、弹簧、凸台、壶嘴、壶壁、轴套与止挡 | DETAIL、GEOMETRY、五个机位。两组 144 路滤网阵列保留实体化，叠加交叉环线。阀门根据滤篮和壶的相对位置联动 |
| 5. 可拆题与复核 | 滤篮 0–90°，回位对中，开口净空和分件扫掠 | 下方测量表、97 条竖直射线、195 个单轴测试位置、5 个组合姿态及故障副本。另可对新答卷独立评分 |
| 6. 来源和许可 | [SOURCES.md](SOURCES.md) | 逐类来源、生成方法、第三方依赖及训练、评测、加工与反向出题授权 |

## 从空目录复验原件

只放入 GT_23274.blend 和 verify.py。下方为实际命令与脚本打印的全部 CHECK 行。后表保留同一次运行的全部 ROW 行。省略 Blender 启动信息和机器的绝对文件路径。

```sh
/usr/sbin/taskpolicy -b /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 --python verify.py -- table
```

```text
CHECK Blender 5.3.1 | Python 3.13.13 | Darwin arm64
CHECK SHA256 bd5197044ae14d2e38f365272d4c33f5d68a667770789e8adf7156cf52f6c623
CHECK OPEN PASS | libraries 0 | external files 0 | automatic modules 0
CHECK DATA | objects 484 collections 14 materials 29 drivers 324 constraints 2
CHECK RESOURCES PASS | scenes 1 | linked shader outputs 29 | external images 0
CHECK MODS | ARRAY=9 BEVEL=293 BOOLEAN=94 SOLIDIFY=2 WEIGHTED_NORMAL=113
CHECK GEOMETRY PASS | closed product meshes 365 | vertices 376500 | triangles 750536
CHECK DETAIL PASS | spray 25 | filter 108 | side ports 4 | glass wall 3.48 mm | pin gap >= 0.227 mm
CHECK NEGATIVE PASS | 2 mm offset rejected, original restored
CHECK SECTION PASS | 6 cut surfaces and reset | y=-0.37 mm
CHECK ACCESS PASS | 97 clear vertical rays | radius 65 mm
CHECK AXIS PASS | 19 positions (step 5 deg) + reset | largest XY error 0.000023 mm
CHECK deg  0 | XY    0.0000    0.0000 | R 130.0000 | dz 35.0000 14.0000 | lift 5.0000 mm
CHECK deg 45 | XY  -38.0761  -91.9239 | R 130.0000 | dz 35.0000 14.0000 | lift 0.0000 mm
CHECK deg 90 | XY -130.0000 -130.0000 | R 130.0000 | dz 35.0000 14.0000 | lift 0.0000 mm
CHECK SWEEP PASS | Swivel | poses 100 | moving 85 fixed 313 | candidates 2660500 BVH 671 | unexpected hits 0
CHECK SWEEP PASS | Carriage | poses 65 | moving 44 fixed 354 | candidates 1012440 BVH 71 | unexpected hits 0
CHECK SWEEP PASS | Lid | poses 30 | moving 8 fixed 390 | candidates 93600 BVH 72 | unexpected hits 0
CHECK PASS | controls restored | source file unchanged
```

另一次以保存的界面配置载入主文件。默认选中 Control，属性区在物体页，三项归零。01 号主视角和默认画幅均随文件保存。

```text
REOPEN BEFORE THE FIRST CUP   /   一杯之前 active Control texts ['00  START   /   一杯之前']
CONTROL [('setting', 0.0), ('serve', 0.0), ('lid', 0.0)]
PROPS OBJECT
VIEW SOLID MATERIAL ORTHO 715.0 False
CAMERA 01   Portrait   /   待萃取 1800 2040 28
REOPEN PASS | fresh folder, UI, selected control, no autoexec failure, no linked paths
```

**坐标取法**　使用依赖图求值后的世界坐标。以滤篮和喷淋盘的包围盒中点测 XY，以玻璃壶在 101.1 mm 高度的内外环平均值求轴线，避开不对称壶嘴。另与 Pin、Tip、Rim 和 Basket axis 的位置交叉检查。玻璃壁厚取同一截面。底部高度差和顶部高度差使用网格实际极值。

**表头**　phase 为合拢、转动或回零。deg 为角度。其后为中心 X、Y，半径，下方和上方标高差，推杆底面高度，升程，以及 XY 欧氏误差。长度均为毫米。-0.000000 表示舍入到六位小数的零值。

```text
ROW phase,deg,x_mm,y_mm,r_mm,lower_mm,upper_mm,follower_mm,lift_mm,xy_error_mm,result
ROW home,0,0.000000,0.000000,130.000000,35.000000,14.000000,232.000000,5.000000,0.000000,PASS
ROW sweep,5,-0.494705,-11.330247,129.999984,35.000000,14.000000,232.000000,5.000000,0.000016,PASS
ROW sweep,10,-1.975006,-22.574263,129.999986,35.000000,14.000000,231.699783,4.699783,0.000014,PASS
ROW sweep,15,-4.429649,-33.646473,129.999993,35.000000,14.000000,227.000000,0.000000,0.000007,PASS
ROW sweep,20,-7.839958,-44.462616,130.000000,35.000000,14.000000,227.000000,0.000000,0.000003,PASS
ROW sweep,25,-12.179993,-54.940376,129.999996,35.000000,14.000000,227.000000,0.000000,0.000005,PASS
ROW sweep,30,-17.416702,-65.000000,129.999996,35.000000,14.000000,227.000000,0.000000,0.000005,PASS
ROW sweep,35,-23.510246,-74.564941,129.999993,35.000000,14.000000,227.000000,0.000000,0.000013,PASS
ROW sweep,40,-30.414230,-83.562386,129.999992,35.000000,14.000000,227.000000,0.000000,0.000009,PASS
ROW sweep,45,-38.076134,-91.923882,129.999989,35.000000,14.000000,227.000000,0.000000,0.000015,PASS
ROW sweep,50,-46.437607,-99.585777,130.000002,35.000000,14.000000,227.000000,0.000000,0.000004,PASS
ROW sweep,55,-55.435074,-106.489769,129.999997,35.000000,14.000000,227.000000,0.000000,0.000011,PASS
ROW sweep,60,-65.000008,-112.583305,129.999999,35.000000,14.000000,227.000000,0.000000,0.000008,PASS
ROW sweep,65,-75.059631,-117.820015,130.000000,35.000000,14.000000,227.000000,0.000000,0.000006,PASS
ROW sweep,70,-85.537384,-122.160042,130.000000,35.000000,14.000000,227.000000,0.000000,0.000003,PASS
ROW sweep,75,-96.353516,-125.570358,130.000003,35.000000,14.000000,227.000000,0.000000,0.000009,PASS
ROW sweep,80,-107.425735,-128.024994,129.999986,35.000000,14.000000,227.000000,0.000000,0.000014,PASS
ROW sweep,85,-118.669762,-129.505310,129.999999,35.000000,14.000000,227.000000,0.000000,0.000008,PASS
ROW sweep,90,-130.000000,-130.000000,130.000000,35.000000,14.000000,227.000000,0.000000,0.000000,PASS
ROW reset,0,0.000000,0.000000,130.000000,35.000000,14.000000,232.000000,5.000000,0.000000,PASS
```

## 运动与剖面

- 主检查按 5° 记录 19 个位置和一次复位，另将滤篮加密至每 1° 并加 9 个阀门过渡位置，共 100 个。最大误差取全部 100 个位置。转到 90° 时，从中心和三圈共 97 个点沿 +Z 方向检查，起点标高 302.1 mm，射线长 183 mm。
- 其余轴各自从零位开始。取壶全程 260 mm，采样 65 个位置。翻盖全程 100°，采样 30 个位置。另测五组开度、取壶和翻盖组合，检查坐标、标高、升程与弹簧缩放。
- 在完整显示模式取求值后的产品网格与曲线三角面。缓存局部形状，在各姿态更新世界变换和弹簧缩放。从活动总成对其余部件先做包围盒排除，再对候选对进行三角面 BVH 相交检查。取壶时同步更新推杆一侧。灯光、摄影背景和刀具不计入。
- 接触对有独立约束。壶底和加热盘工作面同为 42 mm。合盖密封面不得低于仓口密封圈。阀门接触由半径 9 mm 的推杆底面和外径 48 mm 的环形凸台形成。设滤篮轴线和壶轴线的水平距离为 d，升程为 max(0, min(5, (33 − d) × 5 / 11)) mm。检查接触面高度、斜坡轮廓、密封垫和弹簧缩放。阀门离开凸台后关闭。
- 剖面位于世界 y = −0.37 mm。核对喷淋盘、滤篮、滤网底、推杆、玻璃壶、凸台六处切面及恢复状态。前侧附件和密集滤丝在剖视中临时隐藏，可随开关恢复。
- 365 个网格是默认状态下可见产品网格的单件封闭性检查数，排除了曲线、刀具、相机和摄影布景。三角面数来自修改器求值后。上述相交测试用于离散姿态的跨总成核验。未对连续角度、所有多轴组合、固定装配内部过盈或液体流动做物理证明。

## 验收题的对照实验

在隔离目录中，从原件另存五份临时答卷，使用同一 verify.py 中的 grade 函数读取。正确副本仅把 setting 设为 90。另四份分别保持合拢、横移枢轴 2 mm、错误地移动壶 13 mm、仅平移滤篮顶点 1.5 mm。临时答卷没有打包。原件复验时另有可直接复跑的 2 mm 负例。验收新答卷的方法见 README。

```text
CONTROL answer90 ACCEPTED
CONTROL unchanged REJECTED FAIL: saved settings
CONTROL changed_pin REJECTED FAIL: pivot and spindle
CONTROL wrong_slide REJECTED FAIL: saved settings
CONTROL moved_geometry REJECTED FAIL: basket centre XY
CONTROL suite PASS | one correct + four altered | source unchanged
```

正确副本还单独运行了以下命令。命令末尾为测试时的临时答卷路径，复验时换成自己另存的答卷路径。

```sh
/usr/sbin/taskpolicy -b /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 --python verify.py -- grade ../paper/answer90.blend
```

```text
CHECK ACCESS PASS | 97 clear vertical rays | radius 65 mm
CHECK AXIS PASS | 19 positions (step 5 deg) + reset | largest XY error 0.000016 mm
CHECK deg  0 | XY    0.0000    0.0000 | R 130.0000 | dz 35.0000 14.0000 | lift 5.0000 mm
CHECK deg 45 | XY  -38.0761  -91.9239 | R 130.0000 | dz 35.0000 14.0000 | lift 0.0000 mm
CHECK deg 90 | XY -130.0000 -130.0000 | R 130.0000 | dz 35.0000 14.0000 | lift 0.0000 mm
CHECK SWEEP PASS | Swivel | poses 19 | moving 85 fixed 313 | candidates 505495 BVH 128 | unexpected hits 0
CHECK ANSWER PASS | 90 deg saved, 19 positions and reset rechecked | file unchanged
```

## 出图与主视角复渲

将主文件和 render_view.py 放入另一空目录。使用下列命令逐张渲染，末尾的编号依次取 1 至 5。保留每次的 RENDER 与 SAVED 行。RENDER 各列为机位、画幅、比例、采样上限、三个参数及剖切开关。

```sh
/usr/sbin/taskpolicy -b /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 --python render_view.py -- 1
```

```text
RENDER 01_Portrait 1800 2040 100 percent 28 samples 0 0 0 False
SAVED 01_Portrait.png 3672559 bytes
RENDER 02_Cistern 1800 2040 100 percent 28 samples 0 0 54 False
SAVED 02_Cistern.png 3668971 bytes
RENDER 03_Refill 1800 2040 100 percent 28 samples 90 0 0 False
SAVED 03_Refill.png 3899713 bytes
RENDER 04_Section 2100 1680 100 percent 28 samples 0 0 0 True
SAVED 04_Section.png 3415084 bytes
RENDER 05_Underside 2040 1632 100 percent 28 samples 90 260 0 False
SAVED 05_Underside.png 3197908 bytes
```

再建一个只含主文件的目录。直接渲染默认机位，不调用随包出图脚本。

```sh
/usr/sbin/taskpolicy -b /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --threads 1 -noaudio --python-exit-code 1 GT_23274.blend -o //Portrait -F PNG -f 1
```

将两张原尺寸主图解码为 RGB，按行比较 1800 × 2040 × 3 个 8 位通道值。图 01 像素摘要为 `edbf0f46f2f1676eb28b73c3ac32725be6f9703a661af48417343dc05424e4f8`。全部 RGB 通道逐值相同。PNG 内含渲染耗时等元数据，文件摘要可能不同。此项记录来自同一台机器上的两个独立 Blender 进程。换用不同处理器或降噪器时，允许出现细微像素差异。

```text
REPEAT | RGB identical True | max abs 0 | mean abs 0.00000000 | changed channels 0 of 11016000
REPEAT | RGB SHA256 edbf0f46f2f1676eb28b73c3ac32725be6f9703a661af48417343dc05424e4f8
```

## 原件与脚本摘要

```sh
/usr/bin/shasum -a 256 GT_23274.blend verify.py render_view.py
```

```text
bd5197044ae14d2e38f365272d4c33f5d68a667770789e8adf7156cf52f6c623  GT_23274.blend
85a55fb39b9d246ce0f105c01295b0ebf4ec48d24a151afe9591fa7b90e15738  verify.py
6a36214bcd0ce96c40b8863c1b1e258b49bdd736ea29bf8598ee065ac1b23bcc  render_view.py
```
