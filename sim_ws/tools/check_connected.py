#!/usr/bin/env python3
"""Preflight linked stack without starting duplicate ROS nodes or replacing data."""
import json
import os
from pathlib import Path
import socket
import sys
import urllib.request
root=Path(__file__).resolve().parents[2]
options={key:value for arg in sys.argv[1:] if ':=' in arg for key,value in [arg.split(':=',1)]}
port=int(options.get('backend_port',8140));web=int(options.get('web_port',8765))
if not 1024<=port<=65535 or not 1024<=web<=65535 or port==web:sys.exit('仿真和网页端口须为1024至65535内的不同端口')
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(port,path):
    with opener.open(f'http://127.0.0.1:{port}'+path,timeout=2) as response:return json.load(response)
def occupied(port):
    try:
        with socket.create_connection(('127.0.0.1',port),timeout=.5):return True
    except OSError:return False
if occupied(port):
    try:identity=get(port,'/api/identity')
    except (OSError,ValueError):identity={}
    expected=str(root/'sim_ws/native/auv_model_v14/stonefish_v14')
    if identity.get('deployment')!=expected:sys.exit(f'仿真端口{port}已被其他服务占用，请使用 backend_port:=8141 web_port:=8766')
    if identity.get('model_version',14)!=int(os.environ.get('FOIL_MODEL_VERSION','15')):
        sys.exit('该端口上的连接实例使用另一版水动力模型，请另选端口。')
    if not identity.get('ros_enabled'):sys.exit('当前运行的是独立仿真。请先保存会话并退出独立实例，再启动连接模式。')
    if identity.get('ros_domain_id')!=os.environ.get('ROS_DOMAIN_ID','225') or identity.get('web_port')!=web:sys.exit('已有连接实例的ROS域或网页端口不同，请复用其设置或先退出该实例。')
    try:state=get(web,'/api/simulation/state')
    except (OSError,ValueError):sys.exit('已有仿真连接实例，但网页尚未就绪。请查看首次启动的终端。')
    if not state.get('bridge',{}).get('ros_enabled'):sys.exit('网页未连接到已有ROS仿真，请查看首次启动的终端。')
    print(f'复用现有ROS连接与网页：http://127.0.0.1:{web}（不重复启动ROS节点，状态与历史保留）')
    sys.exit(10)
if occupied(web):sys.exit(f'网页端口{web}已占用，请使用 web_port:=8766')
