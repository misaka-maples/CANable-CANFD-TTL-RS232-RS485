# CANable-CANFD-TTL-RS232-RS485（隔离型四合一调试器）

> **[Rev C 低成本隔离版](revC/README.md)**：独立首件方案，适配 **CA-IS3721HS** 和励至 **IB0505S-2W**，保留 10P 和常驻串口。隔离器方向、电源脚位与 B.2 不兼容。制板请使用 [Rev C 制造文件](revC/fab/)；交互焊接地图 [`soldering_map/`](soldering_map/index.html) 已支持直接切换 **Rev C（双面 92 件）**（亦可离线打开 [`revC/placement.html`](revC/placement.html)）。未实测，先看[供电限制和首件检查](revC/REVIEW.md)。

> **[Rev B.2 首件试制版](revB/README.md)**：10P 串口常驻使能，共用一个 CH340C，一次只接一种串口。顶面 SW4 仅控制 CAN / RS485 终端。稳压隔离电源、新外壳、制造包和[复审清单](revB/REVIEW.md)均在 `revB/`；交互焊接地图 [`soldering_map/`](soldering_map/index.html) 已全面支持 **Rev C / Rev B.2（默认） / 第一版 Rev A（含返修打卡）三版本切换**。以下根目录 EDA 工程、外壳和 Gerber 仍为第一版原版存档，制板请使用 `revB/fab/` 或 `revC/fab/`。

基于立创开源硬件平台 `aperxman` 原版设计的二次升级版本：单 Type-C 正反插同时使用（`SL2.1A` USB Hub 分线）、主控升级为 **STM32G431 CAN-FD**（向下兼容经典 CAN 2.0）、全隔离电源与高速数字信号隔离，并集成了 **CAN-FD / TTL / RS232 / RS485** 四合一接口与工业级防护。

![PCB Layout Preview](docs/pcb_layout.png)

---

## 核心特性与硬件升级

1. **单 Type-C 正反插同时使用（USB Hub 分线）**
   - 板载 **`SL2.1A`**（`U38`，SOP-16）USB 2.0 Hub 芯片，将单个 16P Type-C 接口（`J1`）稳定扩展为两路 USB：
     - 一路接入 **`STM32G431`**（原 `STM32F042` 升级），实现高速 **CAN-FD / CAN 2.0**；
     - 一路接入 **`CH340C`**（`U27`，内置晶振），实现 **TTL / RS232 / RS485** 串口复用。
   - 无论 Type-C 正插反插均可同时识别两路设备，无需翻面或插拔切换。

2. **CAN-FD 升级与向下兼容性**
   - 主控采用 **`STM32G431C8T6`** 或引脚/外设完全兼容的 **`STM32G431CBT6`**（`U5`，LQFP-48，128KB Flash 常比 C8T6 更划算）；
   - CAN 收发器升级为 **`TJA1051T/3/1J`**（`U4`，SOIC-8，带 `/3` VIO 电平引脚）；
   - **完全向下兼容传统 CAN 2.0A/2.0B**（标准帧/扩展帧、`candleLight` / `slcan` 固件均可正常通信）。

3. **全电源 + 高速数字信号电气隔离**
   - **电源隔离**：采用 **`B0505S-1W`**（`U37`，SIP-4 直插）5V 转 5V 隔离 DC-DC 模块，与主控侧/总线侧 `GND` / `AGND` 严格隔离；
   - **信号隔离**：采用 2 颗高速 150Mbps 双向数字隔离器（`U8, U35`，**`CA-IS3722HS`（`C428879`）** 或 **`ADUM1201CRZ`（`C660261`）**，窄体 SOIC-8 150mil，1+1 反向通道：`2=VOA, 3=VIB, 6=VOB, 7=VIA`；⚠️ 严禁使用信号脚方向全反的 `CA-IS3721HS`），配合 PCB 完整隔离槽设计；
   - **总线防护**：总线侧配备 `SMBJ36A` 单向 TVS、`PESD1CAN`、`ESDSLC5V0T2-TP` / `PESD5V0S2BT` ESD 防护以及 `0.5A 30V` 1206 自恢复保险丝。

4. **四合一接口输出（3.5mm 10P 插拔接线端子 `CN7`）**
   - CAN-FD（`CANH` / `CANL`，板载 120Ω 终端电阻 `R45`）
   - RS485（`485A` / `485B`，`SP485EEN-L/TR`）
   - RS232（`232_TX` / `232_RX`，`SP3232EEN-L/TR`）
   - 1.8V / 3.3V TTL（`TXS0102DCUR` 自动双向电平转换）

---

## PCB 制造参数

- **板层与尺寸**：2 层 FR-4，`80 × 49.5 mm`，板厚 `1.6 mm`
- **制造检查**：已完成人工差分/晶振精调布线与双面铺铜重建，**0 飞线（0 ratlines）**、**0 严格 DRC 错误**、**0 隔离槽违规**
- **表面工艺推荐**：沉金（ENIG）或有铅/无铅喷锡均可（VSON-8 与 LQFP-48 推荐沉金更易拖焊）
- **下单文件**：直接使用根目录的 `CANable_CANFD_PCB1_Gerber.zip` 即可投板（如在嘉立创下单，亦可直接在嘉立创 EDA 专业版中打开本工程）。

---

## 仓库文件说明

| 文件 / 目录 | 说明 |
|---|---|
| `CANable-TTL-RS232-RS485.eprj3` | 嘉立创 EDA 专业版工程索引文件（`.eprj3` 格式） |
| `sch/Schematic1/` | 完整原理图源文件（`P1.esch2` 与 `Schematic1.ecfg`） |
| `pcb/PCB1.epcb2` | 已完成优化与 DRC 校验的主板 PCB 源文件 |
| `pcb/外壳挡板.epcb2` | 配套外壳挡板 PCB 源文件 |
| `CANable_CANFD_PCB1_Gerber.zip` | 已导出的制板 Gerber 压缩包，可直接发给 PCB 厂打样 |
| `CANable_CANFD_BOM.csv` | 去重整理后的单板 BOM 清单（CSV 格式） |
| `CANable_CANFD_BOM_已下单报价单.xlsx` | **最终已下单配单报价表**（5 整套含备品 + 运费 ¥236，含实际采纳的 `STM32G431CBT6` / `CA-IS3721HS` 等平替型号与单价） |
| `enclosure/` | **3D 打印参数化外壳工程**（上下盖 `.STEP` / `.STL`、整机装配体 `.STEP`、`build123d` 建模脚本及 4 视角预览图） |
| `soldering_map/` | **交互式 1:1 PCB 三版本焊接位置图与电气通断对照工具**（支持 **Rev C** 顶 79 + 底 13 / 73 网、**Rev B.2** 顶 77 + 底 8 / 72 网与 **第一版 Rev A** 返修视图，含 1:1 放大封装引脚图及多板持久化） |
| `docs/pcb_layout.png` | 主板 PCB 2D 布局布线预览图 |
| `eprj3-intro.md` | 嘉立创 EDA 专业版 `.eprj3` 目录结构参考说明 |

---

## 3D 打印外壳（`enclosure/`）

使用 `build123d` 根据 `pcb/PCB1.epcb2` 精确坐标参数化生成（已通过 `trimesh` 水密闭合检测及零干涉布尔体积校验，可直接用于 FDM / 光固化 3D 打印或导入 SolidWorks / Fusion360）：

![3D Enclosure Preview](enclosure/preview_enclosure.png)

- **外壳尺寸**：`85.1 × 54.6 × 19.3 mm`（壁厚 `2.2 mm`，凹凸止口咬合，内部预留底部焊脚净空 `2.5 mm` 与顶部 `11.2 mm` 空间避让 `B0505S-1W`）
- **接口与开窗**：
  - 左侧 `J1` Type-C 穿口 + 粗插头沉台凹槽；
  - 右上顶面 `CN7` 10P 直针插拔端子窗口（`10.2 × 36.6 mm`），并在顶面精确对齐 3.5mm 间距凹刻 **`CANL / CANH / 485A / 485B / 232R / 232T / AGND / TTLR / TTLT / GND`** 引脚丝印；
  - 4 颗 LED 导光孔（`UART` / `CAN`）与左下角 SWD 调试窗口（`3V3 / DIO / CLK / GND`）。
- **组装紧固件**：**4 颗 `M3 × 14 mm` 或 `M3 × 16 mm` 沉头螺丝**（穿过底部沉头孔与 PCB 四角 `K1–K4` 自攻锁入上盖）。
- **核心文件**：`enclosure/CANable_CANFD_Top.stl`、`enclosure/CANable_CANFD_Bottom.stl`、`enclosure/CANable_CANFD_Assembly.step`、`enclosure/generate_enclosure.py`。

---

## 交互式焊接位置图与电气通断对照（`soldering_map/`）

基于 `revC/eda/pcb/PCB1.epcb2`（Rev C）、`revB/eda/pcb/PCB1.epcb2`（Rev B.2）与原版 `pcb/PCB1.epcb2`（第一版 Rev A）真实坐标与 IPC-D-356A 网络表生成的 1:1 三版本交互式装配与排障辅助工具（零外部网络依赖）：

- **三硬件版本 & 正反面镜像视角切换**：支持一键切换 **Rev C**（顶面 `79` + 底面 `13` 必焊，`IB0505S-2W`、`U39` 缓升开关与底面 `R55–R59` 预载、`CA-IS3721HS` 重布）、**Rev B.2**（顶面 `77` + 底面 `8` 必焊，`TMR 0511`、`SW4`、`TP1`）以及 **第一版 Rev A**（含 6 项交互式返修与上电检查清单）。底面自动切换为左右水平镜像翻板视角。
- **1:1 同向放大封装引脚图 & 万用表通断点位**：选中任意器件在下方自动绘制与当前板面一致朝向的放大封装引脚定义图，并在主图高亮直连其它元件与精确引脚位置（Rev C 覆盖 **73 条网络**、Rev B.2 **72 条网络**、Rev A **70 条网络**）。
- **多板进度管理与操作历史**：支持新建多块电路板独立记录进度，并附带最近操作时间戳历史日志（可点击历史位号直接回跳定位）。
- **两种使用方式**：
  - **离线直接使用**：直接用浏览器打开 `soldering_map/index.html`（进度自动保存在浏览器 `localStorage`）。
  - **局域网持久化部署**：运行零依赖 Python 3 服务，自动将多板进度与历史原子落盘到 `soldering_map/data/progress.json`，重启/断电/跨设备均不丢失：
    ```bash
    python3 soldering_map/server.py --port 18765
    ```
    如需作为 Linux `systemd` 后台服务开机自启，可参考 `soldering_map/pcb-soldering-map.service.example`。

---

## 采购与焊接关键注意事项（必看）

1. **严禁焊接 `DNP` 隔离旁路电阻（`R48–R53`）**
   - `R48–R53`（0603 `0Ω`）仅是原电路预留给**非隔离版**短接电源和信号地用的；**制作隔离版时这 6 颗电阻绝对禁止焊接**，否则会直接击穿/短接前后级隔离！
2. **关于可选外置晶振（`X3`、`C51`、`C52`）**
   - CANable 2.0 固件默认使用 `STM32G431` 内部 HSI 时钟即可稳定工作；`X3`（8MHz 3225 4P 无源晶振）及 `C51/C52`（22pF 0402）为**可选焊件，不焊也可正常使用**。
3. **极易买错/发错的芯片与封装核对清单**
   - `U5`（主控）：**`STM32G431CBT6`** 与 `STM32G431C8T6` 引脚和固件完全兼容，通常 `CBT6` 价格更低且 Flash 翻倍（128KB），建议优先采购 `CBT6`。
   - `U4`（CAN 收发器）：必须购买带 **`/3` 后缀**的 **`TJA1051T/3/1J`**（SOIC-8，5 脚为 3.3V VIO 供电脚），不可用不带 `/3` 的普通 `TJA1051T`。
   - `U8, U35`（数字隔离器）：必须购买 **`CA-IS3722HS`（立创 `C428879`）** 或原装 **`ADUM1201CRZ`（`C660261`）**（窄体 SOIC-8 150mil，`2=VOA, 3=VIB, 6=VOB, 7=VIA`）；🚨 **严禁买成 `CA-IS3721HS`**（`3721` 的 2/3/6/7 信号输入输出方向与 `ADUM1201` 完全相反，焊上无法通信），亦勿买同向两路（`3720`）。
   - `U32, U33`（单路与门）：封装必须为 **`SC-88A / SOT-353`**（如 `74HC1G08GW`、`SN74LVC1G08DCKR`、`MC74HC1G08DFT1GH`），切勿发成更大的 SOT-23-5。
   - `U24`（电平转换）：必须为 **`TXS0102DCUR`**（`US8 / VSSOP-8`，`2.0×2.3mm`），不可发 `DQER` / `YZPR` 等封装；手工焊接建议涂助焊剂拖焊。
   - `U20`（RS232）：必须为**窄体 SOP-16（3.9mm 宽）**（如 `SP3232EEN-L/TR`、`MAX3232ESE`），勿发宽体。
   - `U17, U22`（3.3V LDO）：任意标准脚位 `SOT-23-5` 3.3V LDO 均可（`1=VIN, 2=GND, 3=EN, 5=VOUT`，如 `ME6211C33M5G-N`、`RT9013-33GB`、`TCS2019-3.3`）。
   - `J1`（Type-C 母座）：严格按 **`TYPE-C-31-M-12`**（16P 沉板贴片）采购，确保定位柱匹配。
   - `CN7`（端子）：`3.5mm` 间距 `10P` **直针（180°）公母一整套**。

---

## 调试与固件烧录指南

- **串口通道（`CH340C`）**：免刷固件，焊好后插上 Type-C 即可直接识别为串口设备（TTL / RS232 / RS485 自动合流）。
- **`STM32G431` 实测引脚定义（写自定义固件用）**：
  - `FDCAN1_RX`：**`PB8-BOOT0`**（Pin 45，复用 `AF9`）
  - `FDCAN1_TX`：**`PB9`**（Pin 46，复用 `AF9`）
  - `USB D- / D+`：**`PA11 / PA12`**（内部 `HSI` 160MHz + `HSI48` 开 CRS 自动校准，不焊外部晶振也能稳跑）
  - `CAN TX / RX LED`：**`PA0`**（Pin 8，`LED10`）/ **`PA15`**（Pin 39，`LED11`），**低电平点亮**
  - `SWD 调试口`：**`PA13 (SWDIO) / PA14 (SWCLK)`**，已引出至顶层丝印 `3V3 / DIO / CLK / GND` 4 焊盘
- **烧录与关键防坑（`PB8-BOOT0` Option Bytes）**：
  - 全新空白芯片插 Type-C 会自动进内置 **USB DFU**（也可用 ST-LINK / DAPLink 接 SWD）；
  - ⚠️ 因为 `PB8` 同时是 `BOOT0` 引脚且接在隔离器输出端（空闲默认高电平），**首次烧完固件务必在 STM32CubeProgrammer 的 `OB -> User Configuration` 中取消勾选 `nSWBOOT0` 并保持 `nBOOT0 = 1` 点击 `Apply`**，否则重新上电会一直进入 DFU 而不启动主程序！
- **推荐固件**：
  - [candleLight_fw（gs_usb 原生 SocketCAN）](https://github.com/candle-usb/candleLight_fw) 或 [canable2-fw（slcan）](https://github.com/normaldotcom/canable2-fw)
  - Linux SocketCAN 示例：`sudo ip link set can0 type can bitrate 500000 dbitrate 2000000 fd on && sudo ip link set can0 up`（配合 `cangaroo` / `can-utils`）。

---

## 致谢

原版工程设计源自 OSHWHub 开源作者 **`aperxman`**（[Design: aperxman, 2024/05/19]），在此基础上完成了 `SL2.1A` USB Hub、CAN-FD 主控与收发器升级、全隔离改造、布局布线优化及制板/BOM 文档整理。
