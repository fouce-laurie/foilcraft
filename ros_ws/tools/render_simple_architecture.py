"""Render the plain-language architecture, including launch and interface support."""
from pathlib import Path
from html import escape

DOCS = Path(__file__).resolve().parents[2] / 'docs'
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1510" viewBox="0 0 1800 1510">
<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="#526c83"/></marker></defs>
<style>text{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif;fill:#20344a}.head{font-size:32px;font-weight:700}.layer{font-size:24px;font-weight:700}.name{font-size:18px;font-weight:650}.body{font-size:18px}.small{font-size:16px}.note{font-size:16px;fill:#607386}.flow{fill:none;stroke:#526c83;stroke-width:2.4;stroke-linejoin:round;marker-end:url(#arrow)}.launch{fill:none;stroke:#8393a3;stroke-width:2;stroke-dasharray:6 6}</style>
<rect width="1800" height="1510" fill="#f6f9fc"/>
''']
def text(x, y, value, cls='body', **attrs):
    extra=' '.join(f'{k.replace("_", "-")}="{escape(str(v))}"' for k,v in attrs.items())
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" {extra}>{escape(value)}</text>')
def rect(x,y,w,h,fill='#fff',stroke='#c5d2df',r=14):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')
def path(d,cls='flow'):
    parts.append(f'<path d="{d}" class="{cls}"/>')
def card(x,y,w,name,lines,status):
    rect(x,y,w,112)
    text(x+14,y+27,name,'name')
    for i,line in enumerate(lines): text(x+14,y+52+i*23,line,'small')
    text(x+14,y+99,status,'note')
def layer(y,h,title,package,color,nodes):
    rect(390,y,970,h,color)
    text(412,y+33,title,'layer')
    text(1338,y+31,package,'name',text_anchor='end')
    gap=14; w=(926-gap*(len(nodes)-1))/len(nodes)
    for i,(name,lines,status) in enumerate(nodes):
        card(412+i*(w+gap),y+53,w,name,lines,status)

text(40,53,'多模态艇 ROS 2 架构｜节点与职责','head')
text(40,88,'从上到下：任务决策 → 引导与控制 → 导航状态 → 设备接入；系统层和公共支撑包分别列出。')
text(40,119,'硬件默认配置共 14 个常驻节点；图中功能状态依据本次查看的源码。','note')
layer(150,185,'第四层｜任务与主模态','mission','#fff0d9',[
 ('mission_manager',['任务注册、取消与进度','维护当前航点，提出模态需求'],'已有任务与航点逻辑'),
 ('mode_manager',['维护 S1–S6 主状态与航行授权','发转换请求，接收执行结果'],'已有状态机；真实就绪输入待接入')])
layer(400,185,'第三层｜航段引导与运动控制','control','#e5f4eb',[
 ('path_planner',['直线 LOS 引导，生成航迹角、深度、速度','发布路径显示和 LosGuidance 参考'],'已有引导逻辑'),
 ('motion_controller',['速度、深度、姿态反馈控制与执行器分配','输出 MCU 目标，检查转换完成条件'],'已有反馈控制；默认关闭，实艇待联调')])
layer(650,185,'第二层｜导航与艇体状态','navigation','#e5efff',[
 ('navigation_fusion',['整理位置、姿态与速度','检查导航数据是否有效'],'已有导航处理；硬件待接入'),
 ('vehicle_state',['汇总机构、能源与推进状态','为任务与安全判断提供状态'],'状态汇总与就绪判断待补齐')])
layer(900,205,'第一层｜设备接入','device_io','#edf1f5',[
 ('ins_gateway',['接入组合惯导','输出标准化测量'],'真实设备解析待实现'),
 ('mcu_a_gateway',['接收深度、机构等反馈','向 MCU_A 下发执行器目标'],'硬件收发待实现'),
 ('mcu_b_gateway',['接收安全 IO 和电源状态','向 MCU_B 下发安全目标'],'硬件收发待实现'),
 ('camera_gateway',['USB 图像采集与去畸变','按配置保存图像'],'已有相机处理逻辑')])
# Main business flows; bypass navigation for actuator commands.
path('M670 335 V400'); text(430,375,'航点、模态授权、转换请求','small')
path('M1150 400 V335'); text(1170,375,'转换结果','small')
path('M930 650 V585'); text(470,624,'位姿、速度、质量 → 控制；位置 → 任务','small')
path('M930 900 V835'); text(550,874,'设备测量与状态反馈','small')
path('M1360 490 H1390 V941 H758 V953')
path('M993 941 V953')
text(1380,748,'执行器目标直接送往设备网关','small',transform='rotate(-90 1380 748)',text_anchor='middle')
text(412,1083,'相机图像为独立输出；各硬件网关的真实传输与适配仍需完成。','note')
# Launch support, with dashed branches separate from runtime messages.
rect(40,150,270,955,'#f0f4f8')
text(60,185,'统一启动与参数','layer')
text(60,222,'onboard_bringup','name')
for y,s in [(268,'加载 launch 启动文件'),(302,'启动各层及系统层节点'),(336,'加载导航与控制参数'),(370,'设置相机启动参数'),(440,'hardware：硬件网关'),(474,'stonefish：关闭三个'),(504,'惯导／MCU 硬件网关'),(565,'camera_enabled：'),(596,'可选择是否启动相机'),(682,'默认启动 14 个节点'),(716,'切换后端或关闭相机时'),(746,'实际节点数量会变化'),(855,'这是启动与配置包'),(887,'本身不增加常驻节点')]:
    text(60,y,s,'small')
path('M310 603 H345 V240','launch'); path('M345 603 V1000','launch')
for y in (240,490,740,1000):
    parts.append(f'<path d="M345 {y} H383" class="launch" marker-end="url(#arrow)"/>')
# System functions are horizontal support, not a fifth numbered layer.
rect(1435,150,325,955,'#f0eaff','#c9bcdf')
text(1455,185,'系统层｜跨层协作','layer')
text(1455,219,'onboard_system','name')
for y,name,lines,status in [
 (255,'ground_link_gateway',['地面任务转交、报文解析','链路状态与回执'],'已有部分业务逻辑'),
 (440,'safety_supervisor',['检查故障，提出安全事件','触发主模态应急处理'],'真实故障判据待实现'),
 (625,'diagnostics_logger',['汇总导航、任务与设备状态','提供诊断和运行记录'],'真实诊断与日志待实现')]:
    card(1455,y,285,name,lines,status)
text(1455,860,'地面站 ↔ 地面链路网关','small')
text(1455,900,'安全事件 → 模态与控制','small')
text(1455,940,'各层状态 → 诊断与遥测','small')
text(1455,1020,'本列共 3 个运行节点','note')
# Physical devices, outside the Jetson node graph.
rect(390,1160,970,78,'#fff','#b8c5d0')
text(412,1190,'艇载硬件｜组合惯导 · MCU_A · MCU_B · USB 摄像头','name')
text(412,1219,'MCU 执行设备本地控制并返回实际状态；设备接口与 Jetson 上层算法分工。','small')
path('M780 1105 V1160'); path('M1050 1160 V1105')
text(800,1140,'设备通信与反馈','small')
# Interfaces are a shared definition package, never a runtime relay node.
rect(40,1280,1720,150,'#e9f4f5','#bdd8da')
text(62,1316,'公共消息接口｜vehicle_interfaces','layer')
text(62,1351,'各层共同使用的数据格式：任务与航点、模态请求与结果、导航质量、LOS 参考、执行器命令／反馈和安全命令。')
text(62,1383,'示例：WaypointMission · ModeState · LosGuidance · NavigationStatus · ActuatorCommand · ActuatorFeedback','small')
text(62,1412,'构建时生成消息类型；本身没有常驻节点，也不负责转发消息。','note')
text(40,1471,'读图：实线箭头＝主要业务信息方向（不代表硬件已接通）；虚线＝启动关系；每个白色卡片＝一个 ROS 2 节点。','small')
parts.append('</svg>')
svg=DOCS/'ROS2架构简图.svg'
svg.write_text('\n'.join(parts),encoding='utf-8')
try:
    import cairo
    import gi
    gi.require_version('Rsvg','2.0')
    from gi.repository import Rsvg
    handle=Rsvg.Handle.new_from_file(str(svg))
    surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,1800,1510)
    handle.render_cairo(cairo.Context(surface))
    surface.write_to_png(str(DOCS/'ROS2架构简图.png'))
except ImportError:
    print('SVG saved; PNG renderer unavailable')
print(svg)
