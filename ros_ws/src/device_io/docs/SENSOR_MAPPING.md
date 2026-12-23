# MCU 传感器采集与 NX 映射说明

接线按硬件图；图未展开的传感器按用户明确的规则划分：**MCU协议内的数据走MCU，协议外的数据走独立网转串；MCU内容不超出协议。**

| 现有MCU_A字段 | 归属范围 |
|---|---|
| `depth_m` / `temperature_c` | 深度计测量 |
| `front_level_mm` / `rear_level_mm`及valid | 前后液位 |
| `front_actr_angle_deg` / `rear_actr_angle_deg` | 前后收放编码器角度 |
| `front_buoy_pos_mm` / `rear_buoy_pos_mm` | 前后浮力机构位移 |
| `front_wave_height_m[2]` / `rear_wave_height_m[2]`及valid | 协议定义的四路波高 |
| 未列出的额外液位、角度、超声波距离、设备原始帧/配置等 | 不归入MCU包，按独立网转串设备处理 |

组合惯导、主推电调、LoRa按图分别使用独立网转串，卫通直连网口。下表是厂商协议与上述字段的物理单位参照。`direct_sensor.py`同时包含厂商协议、单位换算和独立设备的收发发布；它从顶层`direct_sensors`配置实例化在`device_io/io_gateway`中，与MCU对象并列。进程共享不改变真实硬件归属。惯导由既有独立 `ins_gateway` 入口接入，见下节。

| 来源资料 | 采集方式 | MCU A 上行字段 | 约束 |
|---|---|---|---|
| `docs/传感器/深度传感器/深度传感器解算板v1.0手册  新.pdf` 第2～3页 | 115200 8N1，ASCII `T=...D=...\r` | depth_m/depth_valid/temperature_c | 无校验；裸 MS5837 需 I2C 补偿；零点在水面上电形成，不自动重置 |
| `docs/传感器/电容式液位传感器/电容式液位计 ..协议.pdf` 第1页 | 9600 8N1，03读0x0000 | front/rear_level_mm 与 valid | 确认输出单位寄存器0x0102；0为mm、1为cm，读取后统一成mm |
| `docs/传感器/电容式液位传感器/CR6061 系列油位传感器使用说明书.pdf` “传感器通讯协议” | ASCII累加和，RY/CFV原始ADC，DO/RFV百分比 | 标定后才能填写 level_mm | 不能把64050 ADC或百分比直接填为液位mm |
| `docs/传感器/位移传感器/位移传感器RS485模块通信协议和接线图_v2.0.docx` | 03读0x0030，2寄存器 | front/rear_buoy_pos_mm | 低16位字在前，每字高字节在前；有符号32位乘0.01mm |
| `docs/传感器/新超声波水位传感器/3678566432DYP-RD-产品规格书(DYP-A22-V1.0)-230522-A0(1).pdf` 第5、11～12页 | UART 4字节或RS485 Modbus 0x0100/0x0101 | 标定后填写 front/rear_wave_height_m[2] | 输出是距离；0xFFFD/0xFFFE无效；需安装零点及方向才能得波高 |
| `docs/传感器/编码器/CXH-W38S6SS水下增量编码器.pdf` 与 `角编码器.docx` | MCU定时器AB相计数、Z相/机械回零 | front/rear_actr_angle_deg | counts_per_revolution是计入x1/x2/x4倍频后的计数；上电未回零用NaN |

Modbus RTU CRC 初值 FFFF，多项式 A001，CRC 低字节先发；寄存器地址、数量和每个寄存器内字节高位先发。与 MCU 四包数据体小端是两层不同协议。

厂商测试向量已进入回归：

```text
液位请求:    01 03 00 00 00 01 84 0A
液位响应:    01 03 02 02 0A 39 23             => 522 mm
位移响应:    01 03 04 2E C7 00 01 83 26       => 775.11 mm
超声UART:   FF 07 A1 A7                       => 1953 mm
CR6061请求: $!RY0151\r\n
CR6061响应: *CFV0100FA32B6\r\n               => ADC 64050，尚不是液位
深度ASCII:  T=25.27D=1.21\r                  => 25.27℃、1.21m
```

原资料里个别设置/回复例子的校验或说明不一致时，以明确定义的算法和经校验的读取向量为准，不照抄不通过校验的样例。本轮不自动下发更改通信ID、波特率、滤波、复位、归零等持久配置。

采集端每个传感器需有独立有效性计时；50Hz打包不是50Hz采样。失联/异常立即使用无效标志及NaN，目标回显不能填实际测量。无效深度、波高和液位不得参与控制。NX会拒绝valid=1但对应值是NaN的整帧。


## HiPNUC 惯性导航

依据 `docs/传感器/惯性导航/imu_cum_cn.pdf`（2026.11），`ins_gateway.py`在同一文件中完成HI91/HI83解析、XMODEM校验、坐标换算及独立网转串收发，向 `navigation/input/ins` 发布FRD/NED的 `sensor_msgs/Imu`。HI91的G/deg/s转成m/s²/rad/s；HI83按bitmap解析并保留SI单位。气压、温度、磁场、设备时间、UTC原始字段及MRU字段保留在 `io/ins/telemetry`，MRU位移不作导航位置。此手册不提供GNSS/DVL定位速度字段。

唯一配置为 `config/io.yaml` 的 `ins_gateway` 段，默认端点关闭。安装URFR、COORD、绝对航向和上游时间界限经现场确认后才发布有效导航姿态；详细坐标约定、话题和启动方法见包README第7节。
