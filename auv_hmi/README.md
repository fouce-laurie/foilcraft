# 惊鲨

## 1. 运行环境

| 项目 | 开发机实际配置 |
| --- | --- |
| Python 环境 | Conda 环境 `auv_hmi`，Python 3.11.18（64 位） |
| 界面依赖 | PySide6 6.12.0，Qt 6.12.0（Qt Widgets 桌面程序） |

在 Anaconda PowerShell Prompt 或已初始化 Conda 的 PowerShell 中运行以下命令。已有同版本环境时，直接激活并执行最后一行检查即可。完整的 `PySide6` 包会自动安装 QtSerialPort、Qt Quick 和 Qt WebEngine 所需的子包。Qt Designer 只在编辑界面表单时使用。

```powershell
conda create -n auv_hmi -c conda-forge python=3.11.18 pip
conda activate auv_hmi
python -m pip install "PySide6==6.12.0"
python -c "import sys, PySide6; from PySide6 import QtCore, QtSerialPort, QtQuickWidgets, QtWebEngineWidgets; print(sys.version.split()[0], PySide6.__version__, QtCore.qVersion())"
```

检查命令应输出 `3.11.18 6.12.0 6.12.0`。

## 2. 接好显示器后一次打开三屏

1. 将三块显示器接到运行 `auv_hmi` 的同一台电脑。按 `Win + P`，选择「扩展」。
2. 打开 Windows「设置 → 系统 → 屏幕」，点击「标识」，确认系统识别到三块屏，并按实际摆放位置调整排列。
3. 在已激活 `auv_hmi` 环境的 PowerShell 中执行以下命令。把示例目录换成实际解压后包含 `main.py` 的目录。

```powershell
conda activate auv_hmi
python .\main.py --screen all
```

程序按 Qt 枚举到的显示器顺序放置窗口，顺序可能和 Windows 的「标识」编号不同。第一屏启动时最大化，第二、第三屏可以通过标题栏最大化。

| 程序放置顺序 | 窗口标题 | 用途 |
| --- | --- | --- |
| 第一屏 | 惊鲨 · 总览监控 | 查看艇位、姿态、机构、电源及链路等状态 |
| 第二屏 | 惊鲨 · 遥控与调参 | 查看实时曲线，操作遥控、开关和参数配置 |
| 第三屏 | 惊鲨 · 地图与任务 | 查看底图、航线、航点和任务状态 |

窗口出现在其他显示器时，拖动标题栏到目标屏，或选中窗口后按 `Win + Shift + ←` / `Win + Shift + →` 移动。只有一块显示器时，三个窗口也会打开，用任务栏或 `Alt + Tab` 切换。单独查看某个窗口时，可将 `all` 换成 `first`、`second` 或 `third`。

## 3. 用模拟艇验收界面

关闭上一节打开的三个窗口后，用以下命令启动协议模拟。程序会打开三屏和本机模拟设备网页。如果浏览器没有自动打开，将终端中显示的模拟设备网页地址复制到浏览器。

```powershell
python .\main.py --screen all --simulator
```

核对三个窗口的标题和显示位置。可在网页的「遥测帧 → 导航与机构」填写经纬度并点击「发送一次」，观察第一屏经纬度更新，并在第三屏点击「复位」查看艇位。

## 4.第一屏幕操作 

![image-20261211103506500](C:\Users\twowhy\AppData\Roaming\Typora\typora-user-images\image-20261211103506500.png)

第一屏幕主要是显示。

右下角的开始数据记录点击之后，会录屏并记录上下位机的各种交互数据，记录在regard文件夹中。

遥测详情可以看目前的实时遥测数据帧。

（不知道具体的浮力调节的体积，现在的比例有些问题）

## 5.第二屏幕操作 

![image-20261211103800277](C:\Users\twowhy\AppData\Roaming\Typora\typora-user-images\image-20261211103800277.png)

左边是开关指令，中间是实时的数据曲线，右边遥控指令。

在点击各个指令发送之前，必须点击预指令。

遥控指令，点击查询查询到的当前的各种目标值，点击编辑可以修改数据框中的数据（需要点击保存），之后点击预指令后点击遥控指令前面的按钮会下发给艇体

## 6.第三屏幕操作

![image-20261211104211665](C:\Users\twowhy\AppData\Roaming\Typora\typora-user-images\image-20261211104211665.png)

点击航点装订，下面的数据就可以编辑，地图上左键点击会自动识别到经纬度显示在右下的经纬度框。

点击编辑区底部的「装订」后，列表和地图会更新，已连接时向艇体发送航点装订帧（`2CH`）。底部出现「艇端已确认」表示收到了匹配回报。右上角「下发任务」为预留按钮。

艇体的位置会根据下位机返回的实时的经纬度和航向角改变，选择航线后，点击第二个屏幕的任务开始（先预指令），艇从当前位置通过LOS引导和路径规划，先到第一个起始航点，然后再沿着航线持续走（这个部分我无法本机验证，不知道是否能够正确显示）

我点击任务开始时候就将这个地方变成任务原点了，可能需要当时下位机北向东向坐标也需要是原点（ai说的）
