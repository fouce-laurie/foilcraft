"""Second-screen PID telemetry keys in panel order. Units follow the reference display."""

# Key, display label, display unit, simulator example.
PID_OUTPUT_FIELDS = (
    ('pid_fz_command', 'Fz 指令', '', 6.2),
    ('pid_my_command', 'My 指令', '', -1.4),
    ('pid_fx_command', 'Fx 指令', '', 12.8),
    ('pid_mz_command', 'Mz 指令', '', 0.85),
    ('pid_thrust', '推力', 'N', 18.6),
    ('pid_rudder_angle', '舵角', 'deg', -4.5),
    ('pid_disturbance_estimate', '扰动估计', '', 0.08),
    ('pid_neutral_ratio', '中性点比例', '', 0.52),
    ('pid_max_thrust', '最大推力', '', 80),
    ('pid_max_rudder_angle', '最大舵角', 'deg', 30),
)
