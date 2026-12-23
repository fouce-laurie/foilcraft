"""旧回放工具兼容入口。正式分配算法位于 control.control_allocation。"""
from control.control_allocation import allocate, attached_flow_limits, limits, speed_rpm

__all__ = ['allocate', 'attached_flow_limits', 'limits', 'speed_rpm']
