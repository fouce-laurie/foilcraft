"""第一屏的总览状态、全桌面录制和可选三维模型。"""

from pathlib import Path

from PySide6.QtWidgets import QHeaderView, QLabel, QMessageBox, QPushButton, QTableWidget

from hmi.application.console_state import ConsoleState
from hmi.ui.components.buoyancy_section import BuoyancyPanel, BuoyancySection
from hmi.ui.components.console_chrome import ASSETS
from hmi.ui.components.desktop_recording import DesktopRecording
from hmi.ui.components.instruments import (
    AttitudeIndicator, MeterBar, RpmGauge, SafetyCalloutLabel, TelemetryReadout, VehicleDiagram,
)
from hmi.ui.components.link_status import LinkStatus
from hmi.ui.components.mode_indicator import ModeIndicator
from hmi.ui.components.model_view import install_model, model_config
from hmi.ui.components.vehicle_callouts import model_anchors
from hmi.ui.components.overview_telemetry import ExchangeLogTypography, OverviewTelemetry, SystemStatusValue
from hmi.ui.components.overview_viewport import OverviewViewport
from hmi.ui.console_window import load_console


def load_window(*, state=None):
    window = load_console(
        "first", (AttitudeIndicator, BuoyancyPanel, BuoyancySection, MeterBar, ModeIndicator, RpmGauge,
                  SystemStatusValue, TelemetryReadout, SafetyCalloutLabel, VehicleDiagram),
        design_width=OverviewViewport.DESIGN_SIZE.width(),
    )
    diagram = window.findChild(VehicleDiagram, 'vehicleDiagram')
    window.setCentralWidget(OverviewViewport(window, diagram))
    for label in window.findChildren(SafetyCalloutLabel):
        label.set_annotation_scale(diagram.annotation_scale() / diagram.page_scale)
        diagram.annotation_scale_changed.connect(label.set_annotation_scale)
    if state is None:
        state = ConsoleState(window)
    for field in (
        "Longitude", "Latitude", "Speed", "AngularX", "AngularY", "AngularZ",
        "SafetyDepth", "SafetyPitch", "SafetyRoll", "SafetyTimeout", "SafetyStop", "SafetyRelease",
    ):
        readout = window.findChild(TelemetryReadout, f"lbl{field}")
        readout.bind_caption(window.findChild(QLabel, f"caption{field}"))

    exchange = window.findChild(QTableWidget, "exchangeLog")
    ExchangeLogTypography(exchange, dict.fromkeys(range(exchange.columnCount()), 'mono'))
    header = exchange.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    header.setFixedHeight(22)
    rows = exchange.verticalHeader()
    rows.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
    rows.setMinimumSectionSize(22)
    rows.setDefaultSectionSize(22)
    exchange.setWordWrap(False)
    exchange.setFixedHeight(header.height() + 3 * rows.defaultSectionSize() + 2 * exchange.frameWidth())

    LinkStatus(window, state, show_summary=True)
    DesktopRecording(window, window.findChild(QPushButton, "btnRecord"), state,
                     Path(__file__).resolve().parents[3] / "regard",
                     window.findChild(QLabel, "overviewFooter").setText)
    window.findChild(BuoyancyPanel, "buoyancyPanel").bind_state(state)
    bind_models(window, state)
    OverviewTelemetry(window, state)

    window.findChild(QPushButton, "btnVersion").clicked.connect(
        lambda: QMessageBox.information(window, "版本", "多模态艇上位机 · 测控协议 V1.1")
    )
    window.findChild(QPushButton, "btnExit").clicked.connect(window.close)
    if state.wire_device is not None:
        from hmi.ui.components.wire_panels import install_wire_panel
        window.wire_inspector = install_wire_panel(window, state.wire_device, 'first')
    return window


def bind_models(window, state):
    diagram = window.findChild(VehicleDiagram, "vehicleDiagram")
    state.vehicle_readings.connect(diagram.set_readings)
    diagram.set_readings(state.readings)
    label = window.findChild(QLabel, "lblModelStatus")
    config, error = model_config()
    label.setText(error or "三维模型待导出 · 参考图")
    file = "vehicle.glb"
    settings = config.get("vehicle", {})
    articulated = file.replace(".glb", "_articulated.glb")
    v2 = file.replace('.glb', '_articulated_v2.glb')
    preview_file = 'vehicle_articulated_v3_preview.glb'
    preview = config.get('vehicle_v3_preview')
    models = ASSETS / 'models'
    v4_models = ('vehicle_jingsha_v4_faired.glb', 'vehicle_jingsha_v4.glb', 'vehicle_articulated_v4.glb')
    v4_file = next((name for name in v4_models if (models / name).is_file()), None)
    use_v4 = preview and 'vehicle_v4' in config and v4_file is not None
    use_preview = preview and (models / preview_file).is_file()
    if 'vehicle_v2' in config and (use_v4 or use_preview or (models / v2).is_file()):
        file, settings = v2, config['vehicle_v2']
        if use_v4 or use_preview:
            file = preview_file
            settings = {
                **settings,
                'parts': {**settings['parts'], **preview['parts']},
                'selectable': {**settings['selectable'], **preview['selectable']},
                'inspectionCovers': preview.get('inspectionCovers', {}),
            }

        if use_v4:
            file = v4_file
            revision = config['vehicle_v4']
            selectable = dict(settings['selectable'])
            selectable.pop('aft_rudder_candidate', None)
            settings = {
                **settings, **revision,
                'parts': {**settings['parts'], **revision['parts']},
                'selectable': {**selectable, **revision['selectable']},
            }
            if file == 'vehicle_jingsha_v4_faired.glb':
                # Front housing seats at 49.014° of linkage travel on this skin.
                # Apply the same end-stop trim to the arm, link and pod.
                settings['seating'] = {'forward_deployment': {'trim': 1.125, 'blend': 5.0}}

    elif (ASSETS / "models" / articulated).is_file():
        file = articulated
        if "vehicle_v2" in config:
            # The older mesh groups the foils and has a deployed zero.
            # Keep its mast binding when using it as a fallback.
            mast = settings.get("parts", {}).get("mast")
            settings = {**settings, "parts": {"mast": mast} if mast else {}}
    elif isinstance(settings, dict):
        # 原始 GLB 没有命名节点，仍可作为静态三维模型显示。
        settings = {**settings, "parts": {}}
    projections = model_anchors(settings.get('selectable', {}))
    settings = {**settings, 'calloutAnchors': projections}
    limits = {key: spec['limits'] for key, spec in settings.get('parts', {}).items() if 'limits' in spec}

    def update_angle(part, value, source):
        if part in limits and not limits[part][0] <= value <= limits[part][1]:
            return
        diagram.set_angle_reading(part, value)

    state.part_changed.connect(update_angle)
    for part, (value, source) in state.parts.items():
        update_angle(part, value, source)
    install_model(diagram.parentWidget().layout(), diagram, file, settings, state, label.setText, overlay=True)
