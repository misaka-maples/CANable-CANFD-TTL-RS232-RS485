# CANable-CANFD-TTL-RS232-RS485（隔离型四合一调试器）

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
   - **信号隔离**：采用 2 颗高速 150Mbps 双向数字隔离器（`U8, U35`，**`CA-IS3721HS`** 或 **`NSi8221`**，窄体 SOIC-8 150mil，1+1 反向通道，Pin-to-Pin 平替 `ADUM1201CRZ`），配合 PCB 完整隔离槽设计；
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
| `CANable_CANFD_BOM.xlsx` | 单板 BOM 清单（Excel 格式，含参考立创编号与焊接备注） |
| `CANable_CANFD_BOM_报价优化版.xlsx` | 面向 BOM 配单商的 2 套 / 5 套比价与降本平替确认表（含常用封装防错标注） |
| `docs/pcb_layout.png` | 主板 PCB 2D 布局布线预览图 |
| `eprj3-intro.md` | 嘉立创 EDA 专业版 `.eprj3` 目录结构参考说明 |

---

## 采购与焊接关键注意事项（必看）

1. **严禁焊接 `DNP` 隔离旁路电阻（`R48–R53`）**
   - `R48–R53`（0603 `0Ω`）仅是原电路预留给**非隔离版**短接电源和信号地用的；**制作隔离版时这 6 颗电阻绝对禁止焊接**，否则会直接击穿/短接前后级隔离！
2. **关于可选外置晶振（`X3`、`C51`、`C52`）**
   - CANable 2.0 固件默认使用 `STM32G431` 内部 HSI 时钟即可稳定工作；`X3`（8MHz 3225 4P 无源晶振）及 `C51/C52`（22pF 0402）为**可选焊件，不焊也可正常使用**。
3. **极易买错/发错的芯片与封装核对清单**
   - `U5`（主控）：**`STM32G431CBT6`** 与 `STM32G431C8T6` 引脚和固件完全兼容，通常 `CBT6` 价格更低且 Flash 翻倍（128KB），建议优先采购 `CBT6`。
   - `U4`（CAN 收发器）：必须购买带 **`/3` 后缀**的 **`TJA1051T/3/1J`**（SOIC-8，5 脚为 3.3V VIO 供电脚），不可用不带 `/3` 的普通 `TJA1051T`。
   - `U8, U35`（数字隔离器）：使用国产 150Mbps 平替 **`CA-IS3721HS`** 或 **`NSi8221`** 时，必须确认是 **1+1 双向通道（`3721` / `8221`）且为窄体 SOIC-8（150mil）**，切勿错买成同向两路（`3720` / `8220`）。
   - `U32, U33`（单路与门）：封装必须为 **`SC-88A / SOT-353`**（如 `74HC1G08GW`、`SN74LVC1G08DCKR`、`MC74HC1G08DFT1GH`），切勿发成更大的 SOT-23-5。
   - `U24`（电平转换）：必须为 **`TXS0102DCUR`**（`US8 / VSSOP-8`，`2.0×2.3mm`），不可发 `DQER` / `YZPR` 等封装；手工焊接建议涂助焊剂拖焊。
   - `U20`（RS232）：必须为**窄体 SOP-16（3.9mm 宽）**（如 `SP3232EEN-L/TR`、`MAX3232ESE`），勿发宽体。
   - `U17, U22`（3.3V LDO）：任意标准脚位 `SOT-23-5` 3.3V LDO 均可（`1=VIN, 2=GND, 3=EN, 5=VOUT`，如 `ME6211C33M5G-N`、`RT9013-33GB`、`TCS2019-3.3`）。
   - `J1`（Type-C 母座）：严格按 **`TYPE-C-31-M-12`**（16P 沉板贴片）采购，确保定位柱匹配。
   - `CN7`（端子）：`3.5mm` 间距 `10P` **直针（180°）公母一整套**。

---

## 调试与固件烧录指南

- **SWD 调试焊盘**：板载已重排并标注顶层丝印 `3V3` / `DIO` / `CLK` / `GND`（4 焊盘），可外接 ST-LINK / DAPLink 调试。
- **USB DFU 免烧录器刷写**：按住 `BOOT0` 按键（或上电时拉高 `BOOT0`）插入 Type-C，可通过 **STM32CubeProgrammer** 直接识别 STM32G431 USB DFU 烧录固件。
- **推荐固件**：
  - [CANable 2.0 官方固件（canable2-fw）](https://github.com/normaldotcom/canable2-fw)（支持 `STM32G431`，兼容 `slcan` 与 `candleLight` SocketCAN 模式）
  - 配合上位机：`cangaroo`、`SavvyCAN`、Linux `can-utils`（`ip link set can0 type can bitrate 500000 dbitrate 2000000 fd on`）等。

---

## 致谢

原版工程设计源自 OSHWHub 开源作者 **`aperxman`**（[Design: aperxman, 2024/05/19]），在此基础上完成了 `SL2.1A` USB Hub、CAN-FD 主控与收发器升级、全隔离改造、布局布线优化及制板/BOM 文档整理。
