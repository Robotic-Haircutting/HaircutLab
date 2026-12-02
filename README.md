# HaircutLab：理发机器人设计拆解

一个网页，把两套系统的设计从整体逐层拆到细节，讲清原理：
- **TeleHairing 遥操作系统**（`~/gitHub/RoboticHaircutting/TeleHairing`）。AprilTag 立方体固定在操作端，理发师手持手机移动；现场画面由机器人端的反馈摄像头经腾讯会议传回（论文图 1 的 Feedback camera），不经过位姿链路。
- **RoboHairSim 仿真器**（`~/gitHub/RoboticHaircutting/RoboHairSim`）

只讲原理（怎么工作、为什么这样设计、代码在哪），不展示实验结果。

仓库位置：`~/gitHub/RoboticHaircutting/HaircutLab`（`~/Desktop/web/HaircutLab` 是指向这里的链接）。

## 在线查看

GitHub Pages：<https://hzd0731.github.io/HaircutLab/>（纯静态页面，不需要服务器）。

## 本地打开

```bash
cd ~/gitHub/RoboticHaircutting/HaircutLab && python3 -m http.server 8765   # 然后进 http://127.0.0.1:8765/
# 或者：python3 ~/Desktop/web/serve.py（~/Desktop/web/HaircutLab 是指向这里的链接）
```

需要联网（Three.js 从 jsDelivr CDN 加载）。

## 页面结构

- 顶部切换两个系统。右边固定是 3D 场景，跟着当前选中的部分转镜头、高亮零件；左上角是显示开关。
- 左边最上面是框架按钮：第一行是系统的各个部分（加「总览」），选中某个部分后下面多一行它的子项。按钮下面直接是这一部分的内容：操作控件（遥操作、正运动学、仿真执行回放）、说明、照片、设计图或原理小实验。
  - 设计图：架构图、流程图、状态机、时序图、表格（个人版里更多）。
  - 原理小实验：动作平滑（限幅 / 低通 / 死区）、标签丢失后重新对齐、剪切判据、刀路规划与补剪、环形导轨、四层覆盖。
  - 3D 实验：用手机遥操作（拖动板子 = 移动手机，右下角小窗显示操作端）、安全边界、UR10e 正运动学、RoboHairSim 执行回放（三种安装方式）。
  - 个人版的公式用 KaTeX 排版：公式块用 `formula`，行内公式写在 `$...$` 里；公开版没有公式。
- 控制台里可以用 `hcSelect('s_raster')` 直接跳到某个节点。

## 两个版本

- `index.html`：**公开版**（GitHub Pages 上的就是它），**英文**。是给别人看的交互空间，只讲系统框架和每个部分是做什么的（22 个节点），不写实现细节，也不写数学公式。
- `index_math.html`：**个人版**，完整的设计拆解（80 个节点：控制周期、参数、代码位置……）和公式（KaTeX 排版），只留在本地，不进仓库。
- 两版同源：内容只改 `index_math.html`。详细节点在 `<<DETAIL_NODES` 段里，公开版的节点和简介在 `<<PUBLIC_NODES` 段里（`P(...)`）。公开版节点直接用英文写。改完运行 `python3 build_public.py` 生成 `index.html`：删掉详细节点、换上公开节点，界面文字按 `i18n_en.py` 的中英对照表翻成英文（也只留本地）；生成结果里只要还有中文、公式或实现细节，脚本就报错退出。界面上加了新的中文文字，要在 `i18n_en.py` 里补翻译。脚本会去掉公式块、按对照表把含公式的句子换成文字；只要生成结果里还残留 TeX、KaTeX 或公式块，就报错退出、不写文件。源文件里含公式的句子改了，要同步更新脚本里的对照表（脚本会提示找不到哪一句）。`build_public.py` 也只留在本地。

## 文件

| 文件 | 说明 |
|---|---|
| `index.html` | 公开版页面，由 `build_public.py` 生成，不要直接改 |
| `index_math.html`（不进仓库） | 个人版（带公式），也是源文件。内容在开头的 `N(...)` 节点表里 |
| `build_public.py`（不进仓库） | 从个人版生成公开版（英文），并检查没有残留中文、公式和实现细节 |
| `i18n_en.py`（不进仓库） | 公开版界面文字的中英对照表 |
| `build_assets.py` | 从源数据生成 `assets/`，只用 Python 标准库 |
| `assets/head.stl`、`support.stl`、`tagcube.stl`、`hull.json` | 头模、头托、AprilTag 立方体、凸包（遥操作场景） |
| `assets/holder/*.stl` | RoboHairSim 真机验证用的推子夹具 SH_V5 本体和盖板（STEP 转的 STL） |
| `assets/photos/*.jpg` | TeleHairing 论文图 1、图 2（从 Zotero 里的 PDF 用 Ghostscript 渲染后裁剪）；仿真器真机验证的照片（SH_V5、实验室布局，sips 缩到 1400 px） |
| `assets/sim/hairs.json` | 2200 根导向发丝（12 节点）、区域、5 mm 时保留的节点数 |
| `assets/sim/toolpaths_{back,left}.json` | 分段执行、5 mm 的理想刀路 |
| `assets/sim/task_<安装>_<区域>.json` | 6 条演示轨迹：3 种安装 × 后脑 / 左侧（分段、5 mm） |

## 数据来源

- 论文图：Zotero 条目 JCKP4MZI（`~/Zotero/storage/NG7B4ZGF/TeleHairing.pdf`）第 3、6 页。
- 推子夹具和照片：`RoboticHaircutting/Clipper/Design`（SH_V5 STEP 原件）、`Simulation/HairSim/real_robot_archive/sessions/20261104_lab_ur10e`（STEP 转出的 STL、实测尺寸、照片）、`RoboticHaircutting/Modeling/models/ur10e_clipper_adapter*`；推子改装固件 `RoboticHaircutting/Clipper/esp32_general`、`esp32_ufo`。
- 遥操作：`RoboHairSim/data/HeadScan.stl`、`Modeling/head_model/HeadScan_convex_hull.json`、`Modeling/models/` 里的头托和立方体。
- 仿真器：`RoboHairSim/data/dataset/`（scene/hairs.csv、hair_nodes.csv、robot.json；results/toolpaths、trajectories、hair_coverage.csv）。
- 原理内容：读 TeleHairing 和 RoboHairSim 的代码整理（2026-11-29），以代码为准。

源数据更新后运行 `python3 ~/gitHub/RoboticHaircutting/HaircutLab/build_assets.py`。

## 验证过的事

- 仿真回放用 UR5e 标准 DH + `T_world_base · Rz(π) · FK(q) · T_ee_tcp(0.045 m)` 复现数据集里记录的刀尖位置，三种安装的误差都在 1e-6 mm 级。MATLAB `universalUR5e` 的底座比标准 DH 多转 180°。导轨的底座要按角度连续计算：T = Trans(0.6,0,0)·Rz(θ)·Trans(0.6,0,0)·Rz(π)，滑动时会出现不在站位表里的角度。

## 和论文 / README 不一致、按代码写的地方

- `TeleHairing/docs/Introduction` 原来写「手机由支架固定」，已在 2026-11-29 改成「AprilTag 固定不动，操作者手持手机移动」（index.html、Communication/end-to-end-communication.html 各一处）；「对准模特头上的 AprilTag」改成「对准固定在操作端桌上的 AprilTag」（按论文图 1）。
- 操作端的 AprilTag 按论文图 1 画成立在桌上的单个标签（白色支架）；Modeling 里的五面立方体只在原理卡里提到。

- TeleHairing 有 4 种部署模式（local_udp / local_tcp / cloud_tcp / cloud_udp），不是 3 种。
- 0.05 m/s、15°/s 只在 `clamp_mode = velocity` 时生效；legacy 是每样本 1 mm、0.5°。
- 跟踪丢失按序号判（client_seq 跳 ≥ 6），不是按时间。
- ZOH / FOH / LPF 只在离线实验里，运行时管线是 限幅 → 低通 → 死区。
- 实验室调节器配置：r_tip 0.08 m、d_stop 0、release_step 0.1 m。
- RoboHairSim：τ_l 在发布版里不是单独参数（并进了 1 mm 安全间隙）；「整条执行」只是消融选项；遥操作还有 Z / X 翻滚键。

## 已知限制

- 遥操作场景按论文图 1 布置（机械臂和头模同一张桌，三脚架反馈摄像头），距离是估的；UR10e 按 DH 搭的简化外形；末端推子只画了示意外形（TeleHairing 实际打印的转接件没有模型文件，不展示、不臆造），刀尖偏移是示意值；调节器演示里操作者的轨迹是生成的。
- 遥操作演示的安全边界沿用实验室配置：包络球半径 0.08 m、球心在法兰前 0.064 m、d_stop 0，所以推子前端最近也离凸包约 4 cm，碰不到头皮；只管推子，不管机械臂其他连杆（和真实调节器一致）。
- 仿真器的推子是按 TCP 尺寸做的方块模型（原 STL 有 30 万面）。回放里每根头发「什么时候被剪」是按推子第一次经过到发根 15 mm 内估的；「最后剪了哪些」严格按数据集的链覆盖结果。
- 仿真器的平台、支柱是为了放在地板上画的，仿真里没有这些东西；导轨安装时的躯干 / 肩部碰撞模型没有画出来。

## 数据和图片的来源与许可

- 头模扫描、发根和 RoboHairSim 基准数据集（`assets/head.stl`、`assets/hull.json`、`assets/sim/`）来自 RoboHairSim（<https://github.com/Robotic-Haircutting/RoboHairSim>），按 CC BY-NC 4.0 许可，仅限非商业用途。
- `assets/photos/telehairing_fig*.jpg` 取自 TeleHairing 论文（预印本，2026-10-08）的图 1、图 2。
- 实验室照片已去掉 EXIF（含 GPS），由 `build_assets.py` 处理。
