# CANable Rev B · 首件试制

这是一个独立的、双面贴装的首件版本，基于 [cd636c7](https://github.com/misaka-maples/CANable-CANFD-TTL-RS232-RS485/tree/cd636c7)。根目录旧工程、BOM、焊接地图、Gerber 和装配模型均未更新，**不要跨版本配料**。未进行实物通电、外壳试装、EMC、耐压或批量工艺验证，不是量产签核版。

## 文件与下单

| 用途 | 文件 | 说明 |
|---|---|---|
| 编辑 | [CANable-RevB.eprj3](eda/CANable-RevB.eprj3) | 先下载完整目录，用嘉立创 EDA 专业版 4.1.128 打开。选择 Board1 → PCB1，不要把外壳挡板一起制板 |
| PCB / 钢网 | [Gerber.zip](fab/Gerber.zip) | 80 × 49.5 mm、双层，建议 FR-4 / 1.6 mm / 外层 1 oz；沿 GKO 中心线加工，包含 PTH、NPTH 和双面锡膏层 |
| 装配 | [BOM](fab/BOM.csv) · [CPL](fab/CPL.csv) · [不装件](fab/Not_fitted.csv) | 隔离、内部时钟配置。31 种物料，88 件，顶面 77 / 底面 11，含 CN7、U37 插件和 J1 混装。坐标单位 mm，原点为板左边中点，向上为正，底面坐标勿自行再镜像 |
| 电测 | [IPC-D-356A](validation/RevB.356a) · [连接表](validation/pins.json) | IPC 文件头的 REV A 是导出器原始字段，**项目名 CANable-RevB** 与本目录校验和为版本依据 |
| 复核 | [PCB DRC](validation/pcb-drc.json) · [飞线](validation/ratlines.json) · [原理图 ERC](validation/schematic-erc.json) | 原生检查报告、[基线哈希](validation/base.json)、[本版哈希](SHA256SUMS.txt) |

**下单前请在板厂 CAM 和贴片预览复核。** 板边 USB-C、10P 直插端子和安装孔位置保留。两面贴片，使用拼板工艺边及厂端定位点；确认 U5 的 45°、J1 的 270°、各 IC 和 LED 极性、底面开关的 1 脚以及端子进线方向。按厂端要求处理插装工序。批量前先装少量首件，避免未经核对的替料。

![顶面，Gerber 渲染，未扣钻孔](fab/T.png)
![底面，镜像为焊接视角，未扣钻孔](fab/B.png)

## 开关与接线

**断开 USB 和全部外部总线后再拨动。** SW1～SW3 是三组独立双路开关，既非机械互锁，也不是三个独立串口。一次只接通一组的两个拨位，其他四个拨位均 OFF。未选接口的两根信号线断开，地线及保护器件不随开关断开。内部仍为 CH340C 扇出及 U32/U33 接收合并；CAN 与所选串口可分别工作。

| 选择 | 开关位置 | CN7（从 1 脚 CANL 起） |
|---|---|---|
| TTL | SW1 底面，1+2 ON | 8 RX_T、9 TX_T、10 GND；固定 **3.3 V**，不隔离，禁止当成 1.8 V 接口 |
| RS232 | SW2 底面，1+2 ON | 5 RX_R、6 TX_R、7 AGND；收发方向均以本板为准 |
| RS485 | SW3 顶面，1+2 ON | 3 A、4 B、7 AGND；两线半双工 |
| 终端 | SW4 底面，两个拨位互相独立 | 1 ON：1 CANL 与 2 CANH 之间接入 R45；2 ON：3 A 与 4 B 之间接入 R40。均为 120 Ω，仅在物理总线末端按需开启 |

SW4 的终端直接作用于端子侧，即使 SW3 断开，485 终端仍可接通。出厂建议四组全 OFF，现场配置。开关采用 [C&K TDA02H0SB1R](https://www.littelfuse.com/assetdocs/littelfuse-ck-dip-tda-series-datasheet?assetguid=64af3702-c5de-4e46-848e-afcd91f9180f)。旧壳未开拨码窗口；底壳名义间隙 2.5 mm，装壳前核实开关焊后高度、引脚修剪及壳体公差，需开壳切换。

## 相对原版的电路变化

- 删除 D1～D4 单向 SMBJ。D16 为 [PESD15VL2BT,215](https://assets.nexperia.com/documents/data-sheet/PESD15VL2BT.pdf) 双路双向 RS232 保护；D17 为 SM712（东沃 C293966），接 485 A/B 与 AGND。D15 在 J1 上游 USB DM/DP 增加 ESD 保护。仅为接口防护设计，未做抗扰度认证。
- R54 10 kΩ 将 U26 RO 拉至 A5V，避免 [SP485E](https://www.maxlinear.com/ds/sp481e_sp485e.pdf) 禁止接收期间 U32 输入悬空。R41/R42 改为 470 Ω。只考虑 5 V、两个 120 Ω 终端和本板一组偏置时，静态差分约 5 × 60 / (940 + 60) = 0.30 V。保留 Q7 自动方向和 R38/R39，逻辑高依赖偏置恢复；多组偏置、长线、波特率和实际带载能力必须上机测。
- C56 10 µF、C57/C58 各 100 nF 补充 VCC 储能、去耦。R55/R56 各 470 Ω 并联，5 V 时约增加 21 mA / 106 mW 预载。U37 仍是 **1 W 非稳压** 模块，预载并不等于稳压。不要将 CAN、RS232、RS485 的共享 AGND 当作相互独立的隔离域。仅按功能隔离使用，不能作为人身安全隔离。
- U24 按 [TI TXS0102 DCU0008A](https://www.ti.com/lit/ds/symlink/txs0102.pdf) 采用 VSSOP-8 焊盘（0.30 × 0.85 mm、间距 0.50 mm、排距 3.10 mm）。TP1 把原有四个分立 SWD 焊盘纳入网表，1～4 依次 VCC、SWDIO、SWCLK、GND；不采购排针。
- R48～R53 跨隔离旁路严禁装配。X3、C51、C52 默认不装；固件须使用内部时钟并适配 STM32G431C8、PB8/PB9 和本板 LED 定义。未随附或验证固件。K1～K4 是安装孔。隔离器按 BOM 中 ADuM1201CRZ 装，不按外观替换。

## 检查结果及复验

1. 原理图和 PCB1 分别执行嘉立创 CLI `format validate`，均为 0 错误、0 警告，单文件检查各有一条工程外部引用信息。在副本运行 `pcb_Document.importChanges`、重铺 5 片铜区、保存、关闭、重开，重新取网表，`pcb_Drc.checkDetailed` 通过、失败规则数 0，`pcb_Document.getRatlines` 返回 0。未降低原有规则。两侧网表 102 个器件、327 个已连接引脚键和 78 个网络一致。
2. 原理图 0 错误，仍有 **一组 ATTRMATCHCODE 警告**：U24、U27、Q5～Q7、LED8～LED11、U37、J1。已通过客户端 C 编号查询对照品名；C364313 现名 S8550，工程名 S8550-2TY。不能把库名匹配视为实物验证。贴装前尤其要看 Q5～Q7 的 1=B、2=E、3=C，U24 自定义 DCU 焊盘，U37 的 1=GND、2=5V、3=AGND、4=A5V，J1 柱位及 LED 阴极。器件库来源：[嘉立创 EDA](https://lceda.cn/) / [EasyEDA](https://easyeda.com/)。
3. 制造包由重开后的 PCB1 导出。保留铜层、阻焊、外形和完整的 PTH/NPTH；去掉重复的 214 孔 via-only 钻孔副本、说明层及辅助数据；裁短板外 J1/CN7 外框丝印；从顶层钢网去除 R48～53、X3、C51、C52、TP1 的 24 个开口。顶层 303、底层 30 个开口，J1 相邻同网电源脚成对共用开口，外壳脚有锡膏。重新导出时须按此规则再生成，勿直接把默认 BOM、钢网用于隔离版。
4. 在本目录运行 `python verify.py` 复核文件哈希、已保存检查记录、关键网络、IPC 与引脚表、装配清单和层文件。可选运行 `python check_copper.py` 从 Gerber 两个铜层独立栅格化（80 px/mm），按 IPC 通孔位置跨层连接，抽查 617 个焊盘/过孔中心：78 个网络和 49 个 NC 单脚未发现开短路。依赖 gerbonara 1.6.3、resvg-py 0.5.0、numpy、Pillow、opencv-python。该检查不包含钻孔后孔壁、线宽/间距、阻抗、实际器件功能，不代替厂端 DFM 和飞针。

## 首件放行记录（尚未实测）

- [ ] 不上电检查极性、虚短、桥连和 DNP；检查 GND/AGND、5V/A5V 没有直连。断开外部设备及 SW1～3，分别拨动 SW4 两个拨位，确认相应端子约 120 Ω，另一对独立。
- [ ] 限流供电，从空载、单路到 CAN 与串口并发，检查 USB 电流、VCC、3.3V、A5V 上下电峰值与纹波。A5V 须满足全部芯片共同工作范围（重点检查 4.75～5.25 V），U37 持续负载不得超过额定 200 mA。超限即停止，不可批量装配。
- [ ] Type-C 正反插检查 Hub、CH340C、MCU 枚举。先用 SWD 验证复位、固件与断电再启动，检查 PB8 启动配置。逐档做 TTL/RS232 回环和 RS485 双机、双终端测试，观察空闲差分、收发切换、误码及未选端口隔离。
- [ ] CAN 经典帧及 FD 双节点测试；按所用固件和线缆确认速率上限，再做温升、长时间并发、断插和外壳试装。实际用途要求的 ESD/EMC 与隔离试验通过后再另行量产评审。
