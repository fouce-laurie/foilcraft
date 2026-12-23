"""第三屏。同步航线编辑、地图选中状态和艇端装订回报。"""

from dataclasses import asdict, replace
from math import isfinite

from PySide6.QtCore import QIODevice, QSaveFile, QSignalBlocker, QTimer, Qt
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QGroupBox, QHeaderView, QInputDialog, QLabel, QLayout, QLineEdit, QListWidget,
    QPushButton, QTableWidget, QTableWidgetItem, QWidget,
)

from hmi.application.mission_telemetry import wgs_position
from hmi.application.console_state import ConsoleState
from hmi.application.mission_plan import MODES, WAYPOINT_TYPES, Route, Waypoint, encode_routes, following_id, waypoint_id
from hmi.protocol.parameters import SWITCHES
from hmi.ui.components.action_highlight import set_action_highlight
from hmi.ui.components.link_status import LinkStatus
from hmi.ui.components.mission_map_viewport import MapViewport, route_scene
from hmi.ui.components.mission_views import CameraViewport, RouteMap
from hmi.ui.components.online_map import OnlineMap
from hmi.ui.console_window import load_console
from hmi.ui.theme.typography import TableTypography


NUMBER_FIELDS = (
    ("Longitude", "longitude", "经度", -180, 180),
    ("Latitude", "latitude", "纬度", -90, 90),
    ("Depth", "depth", "航点深度", 0, None),
    ("Speed", "speed", "航点速度", 0, None),
    ("Heading", "heading", "航点航向", 0, 360),
    ("Hold", "hold_seconds", "待机时间", 0, None),
    ("HoldingRadius", "holding_radius", "待机半径", 0, None),
    ("ArrivalRadius", "arrival_radius", "到达半径", 0, None),
    ("TaskRadius", "task_radius", "作业半径", 0, None),
    ("SafetyRadius", "safety_radius", "安全半径", 0, None),
    ("EntryDepth", "entry_depth", "入水深度", 0, None),
    ("AccelerationDistance", "acceleration_distance", "加速距离", 0, None),
    ("AccelerationSpeed", "acceleration_speed", "加速速度", 0, None),
)


def display_number(value, digits=2):
    return "-" if value is None else f"{value:.{digits}f}"


def coordinate_text(value):
    return f"{value:.6f}" if round(value, 6) == value else str(value)


def load_window(*, state=None, initial_route=None):
    window = load_console("third", (RouteMap, CameraViewport))
    if state is None:
        state = ConsoleState(window)
    LinkStatus(window, state)
    route_map = window.findChild(RouteMap, "routeMap")
    routes = [initial_route or Route("01", "航线01", [])]
    routes_list = window.findChild(QListWidget, "routesList")
    table = window.findChild(QTableWidget, "waypointsTable")
    message = window.findChild(QLabel, "lblMissionMessage")
    route_name = window.findChild(QLabel, "lblRouteName")
    waypoint_number = window.findChild(QLineEdit, "editWaypointNumber")
    next_waypoint = window.findChild(QLineEdit, "editNextWaypoint")
    kind = window.findChild(QComboBox, "comboWaypointType")
    mode = window.findChild(QComboBox, "comboWaypointMode")
    fields = {key: window.findChild(QLineEdit, f"edit{suffix}") for suffix, key, *_ in NUMBER_FIELDS}
    coordinate_basis = window.findChild(QComboBox, "comboCoordinateSystem")
    editor_panel = window.findChild(QGroupBox, "waypointFields")
    confirm_button = window.findChild(QPushButton, "btnAppendBottom")
    delete_button = window.findChild(QPushButton, "btnDelete")
    window.findChild(QPushButton, "btnSend").setToolTip("任务功能预留")
    edit_action = None
    last_action = None
    uploading = False
    confirmed_waypoints = {}
    confirmed_session = None
    kind.addItems(WAYPOINT_TYPES)
    kind.setToolTip("每条航线各有一个起点和终点。两个端点经纬度相同时，地图自动显示为一个菱形。")
    kind.setCurrentText("航行")
    mode.addItems(MODES)
    mode.setPlaceholderText("请选择")
    mode.setCurrentIndex(-1)
    TableTypography(table, dict.fromkeys((0, 1, 3, 4, 5, 6, 7), "number"))
    header = table.horizontalHeader()
    header.setMinimumSectionSize(32)
    header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    for column in (0, 1, 3, 4, 9):  # 给六位小数坐标和坐标系留出实际文本宽度。
        header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
    table.verticalHeader().setDefaultSectionSize(25)

    def route():
        selected = routes_list.selectedItems()
        return routes[routes_list.row(selected[0])] if selected else None

    def selected_row():
        selected = table.selectionModel().selectedRows()
        return selected[0].row() if selected else -1

    def sync_maps():
        current = route()
        active = current.number if current else ""
        selected = selected_row()
        scene = route_scene(routes, state.mission.execution)
        plan = next((r for r in scene if r['id'] == active), None)
        state.mission.set_plan([[wgs_position(*plan['points'][i]) for i in path] for path in plan['paths']] if plan else [])
        viewport.set_legend(scene, active)
        route_map.set_routes(scene, active, selected)
        online.set_routes(scene, active, selected)

    def show_fields(point=None):
        for key, field in fields.items():
            value = getattr(point, key) if point else None
            if key in {'longitude', 'latitude'} and value is not None:
                field.setText(coordinate_text(value))
            else:
                field.setText("" if value is None else str(value))
        kind.setCurrentText(point.kind if point else "航行")
        mode.setCurrentIndex(mode.findText(point.mode) if point and point.mode else -1)
        coordinate_basis.setCurrentText(point.coordinate_system if point else "WGS84")

    def set_edit_action(action=None):
        nonlocal edit_action
        edit_action = action
        for field in (waypoint_number, next_waypoint, *fields.values()):
            field.setReadOnly(action is None)
        for combo in (kind, mode, coordinate_basis):
            combo.setEnabled(action is not None)
        confirm_button.setEnabled(action is not None and not uploading)
        editor_panel.setTitle(f"航点参数编辑 · {action}" if action else "航点参数编辑")

    def fill_editor():
        current, index = route(), selected_row()
        point = current.waypoints[index] if current and index >= 0 else None
        set_edit_action()
        route_name.setText(f"{current.number} · {current.name}" if current else "-")
        waypoint_number.setText(point.number if point else "")
        next_waypoint.setText((point.next_number or "") if point else "")
        show_fields(point)
        sync_maps()

    def refresh_table(selected=-1):
        current = route()
        points = current.waypoints if current else []
        start, end = current.endpoint_indices() if current else (None, None)
        with QSignalBlocker(table):
            table.clearSelection()
            table.setCurrentCell(-1, -1)
            table.setRowCount(len(points))
            for row, point in enumerate(points):
                values = (point.number, point.next_number or "-", point.kind, display_number(point.longitude, 6),
                          display_number(point.latitude, 6), display_number(point.depth),
                          display_number(point.speed), display_number(point.heading, 1), point.mode or "-",
                          point.coordinate_system)
                for column, value in enumerate(values):
                    cell = QTableWidgetItem(value)
                    if column == 2 and row in (start, end):
                        role = '起终同点' if start == end else ('起点' if row == start else '终点')
                        cell.setToolTip(f'航线{role} · 已装订类型为{point.kind}')
                    if column in (3, 4):
                        raw = point.longitude if column == 3 else point.latitude
                        cell.setToolTip(f"{raw}° · {point.coordinate_system}")
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    table.setItem(row, column, cell)
            if 0 <= selected < len(points):
                table.selectRow(selected)
        fill_editor()

    def suggested_next_number(number):
        if edit_action == "插入":
            previous_next = route().waypoints[selected_row()].next_number
            if previous_next and previous_next != number:
                return previous_next
        return following_id(number)

    def begin_edit(action):
        current, index = route(), selected_row()
        if current is None:
            message.setText("请先选择航线")
            return
        if action != "追加" and index < 0:
            message.setText(f"请先选择要{action}的航点")
            return
        set_edit_action(action)
        if action == "修改":
            point = current.waypoints[index]
            number, successor = point.number, point.next_number
            show_fields(point)
        else:
            position = index + 1 if action == "插入" else len(current.waypoints)
            number = current.proposed_number(position)
            successor = suggested_next_number(number)
            show_fields()
        waypoint_number.setText(number)
        next_waypoint.setText(successor or "")
        fields["longitude"].setFocus()
        if action in ("追加", "插入"):
            where = f"在航点 {current.waypoints[index].number} 后插入" if action == "插入" else f"{current.name} · 追加航点"
            message.setText(f"{where}，可点击地图或已有航点取坐标，再点「装订」")
        else:
            message.setText(f"{current.name} · {action}航点，填写后点击「装订」")

    def update_suggested_next(text):
        if edit_action in ("追加", "插入") and not next_waypoint.isModified():
            try:
                number = waypoint_id(text)
                next_waypoint.setText(suggested_next_number(number))
            except ValueError:
                next_waypoint.setText("")

    def read_editor():
        values = {"number": waypoint_number.text(), "next_number": next_waypoint.text().strip() or None,
                  "kind": kind.currentText(), "mode": mode.currentText() or None,
                  "coordinate_system": coordinate_basis.currentText()}
        for _, key, caption, lower, upper in NUMBER_FIELDS:
            raw = fields[key].text().strip()
            if not raw and key not in {"longitude", "latitude"}:
                continue
            try:
                value = int(raw) if key == "hold_seconds" else float(raw)
            except ValueError:
                raise ValueError(f"请输入有效的{caption}") from None
            if (isinstance(value, float) and not isfinite(value)) or value < lower or (upper is not None and value > upper):
                raise ValueError(f"{caption}超出允许的输入范围")
            values[key] = value
        return Waypoint(**values)

    def waypoint_packets(device, draft, edited_number):
        nonlocal confirmed_session
        session = (device, device.generation)
        if session != confirmed_session:
            confirmed_session = session
            confirmed_waypoints.clear()
        start, end = draft.endpoint_indices()
        packets = []
        for index, point in enumerate(draft.waypoints):
            if index == start:
                # 单点草稿的起点也要保留后继编号，供后续航点接续。
                successor = None if point.kind == '结束' else point.next_number
                point = replace(point, kind='起始', next_number=successor)
            elif index == end:
                point = replace(point, kind='结束', next_number=None)
            params = device.profile.waypoint_parameters(draft.number, point, *wgs_position(*point.coordinates()))
            key = (draft.number, point.number)
            if point.number == edited_number:
                packets.insert(0, (key, params))
            elif params != confirmed_waypoints.get(key):
                packets.append((key, params))
        return packets

    def send_waypoint_packets(device, current, number, packets, payload):
        nonlocal uploading
        uploading = True
        confirm_button.setEnabled(False)
        delete_button.setEnabled(False)
        session = device.generation
        title = f'{current.name} · 航点 {number}'
        waiting = f'{title} · 等待艇端回报（{len(packets)} 个航点）'
        message.setText(waiting)

        def finish(text):
            nonlocal uploading
            uploading = False
            confirm_button.setEnabled(edit_action is not None)
            delete_button.setEnabled(True)
            if route() is current and message.text() == waiting:
                message.setText(f'{title} · {text}')

        def send_point(index):
            key, params = packets[index]

            def complete(reply):
                if reply.error:
                    finish(f'航点 {key[1]} 未获确认 · 已确认 {index}/{len(packets)} · {reply.error}')
                    return
                confirmed_waypoints[key] = params
                if index + 1 < len(packets):
                    QTimer.singleShot(0, window, lambda: send_point(index + 1))
                else:
                    finish(f'艇端已确认（{len(packets)} 个航点）')
                    state.mission_preview_requested.emit(payload)

            try:
                if device.generation != session:
                    raise OSError('连接已重建')
                # 未获回报时，艇端可能已写入，旧回报不能再代表该航点。
                confirmed_waypoints.pop(key, None)
                device.submit(0x2C, params, f'航点装订 {key[0]}/{key[1]}', complete)
            except (ValueError, OSError) as error:
                if index == 0:
                    finish(f'已保存到本机 · 未下发 · {error}')
                else:
                    finish(f'航点 {key[1]} 未下发 · 已确认 {index}/{len(packets)} · {error}')

        send_point(0)

    def commit_point():
        current, index, action = route(), selected_row(), edit_action
        if uploading or not current or not action or (action != "追加" and index < 0):
            return
        device = state.wire_device
        try:
            point = read_editor()
            # 插入、改号和端点变更可联动修改已录入的航点。先在副本上校验组帧。
            draft = replace(current, waypoints=[replace(old) for old in current.waypoints])
            if action == "修改":
                draft.replace_point(index, point)
            else:
                index = index + 1 if action == "插入" else len(current.waypoints)
                draft.insert_point(index, point)
            if device is not None:
                packets = waypoint_packets(device, draft, point.number)
        except (ValueError, TypeError) as error:
            message.setText(f'装订未提交 · {error}')
            return
        current.waypoints = draft.waypoints
        refresh_table(index)
        payload = asdict(current)
        state.record_communication('本地', '任务编辑', '上位机', '航点装订',
                                   {'航线号': current.number, '航点': asdict(point)})
        if device is None:
            message.setText(f'{current.name} · 已{action}航点 {point.number}（本地）')
            state.mission_preview_requested.emit(payload)
        else:
            send_waypoint_packets(device, current, point.number, packets, payload)

    def clear_waypoint_confirmations(row, _sent, status):
        if row.sent_code == SWITCHES['CleanData'] and not status:
            confirmed_waypoints.clear()

    if state.wire_device is not None:
        state.command_exchange.connect(clear_waypoint_confirmations)

    def delete_point():
        current, index = route(), selected_row()
        if not current or index < 0:
            message.setText("请先选择要删除的航点")
            return
        number = current.waypoints[index].number
        current.delete_point(index)
        refresh_table(min(index, len(current.waypoints) - 1))
        message.setText(f"{current.name} · 已删除航点 {number}")

    def write_draft_coordinates(longitude, latitude, basis):
        fields["longitude"].setText(coordinate_text(longitude))
        fields["latitude"].setText(coordinate_text(latitude))
        coordinate_basis.setCurrentText(basis)
        message.setText(f"已填入 {basis} 坐标，点击「装订」确认{edit_action}")

    def pick_coordinates(longitude, latitude, basis="WGS84", draft_only=False):
        if draft_only and edit_action not in ("追加", "插入"):
            return
        if route() is None:
            message.setText("请先选择航线")
            return
        if edit_action is None:
            begin_edit("追加")
        write_draft_coordinates(round(longitude, 6), round(latitude, 6), basis)

    def route_label(item):
        return f"{item.number}　{item.name}"

    def give_mission_route(item):
        device = state.wire_device
        if device is None:
            return
        current = routes[routes_list.row(item)]
        title = f'航线 {current.number} · 任务航线给定'
        waiting = f'{title} · 等待艇端确认'
        message.setText(waiting)

        def complete(reply):
            if message.text() == waiting:
                message.setText(f'{title} · {reply.error or "艇端已确认"}')

        device.select_mission_route(current.number, complete)

    def new_route():
        number = f"{len(routes) + 1:02}"
        new = Route(number, f"航线{number}", [])
        routes.append(new)
        routes_list.addItem(route_label(new))
        routes_list.setCurrentRow(len(routes) - 1)
        message.setText(f"已新建 {new.name}")

    def rename_route(item):
        current = routes[routes_list.row(item)]
        name, accepted = QInputDialog.getText(window, "重命名航线", f"航线 {current.number} 的名称", text=current.name)
        if accepted and name.strip():
            current.name = name.strip()
            item.setText(route_label(current))
            if item is routes_list.currentItem():
                route_name.setText(f"{current.number} · {current.name}")
            sync_maps()

    def export_routes():
        path, _ = QFileDialog.getSaveFileName(window, "导出全部航线", "航线.json", "航线文件 (*.json)")
        if not path:
            return
        output = QSaveFile(path)
        data = encode_routes(routes).encode('utf-8')
        if not output.open(QIODevice.OpenModeFlag.WriteOnly) or output.write(data) != len(data) or not output.commit():
            message.setText(f"航线导出失败 · {output.errorString()}")
            return
        message.setText(f"已导出 {len(routes)} 条航线")

    def query_point():
        if state.wire_device is not None:
            current = route()
            if current is None:
                message.setText('请先选择要查询的航线')
                return
            row = selected_row()
            name, code = ('航点查询', 0x31) if row >= 0 else ('航线查询', 0x30)
            try:
                params = bytearray(31)
                params[0] = int(current.number)
                if row >= 0:
                    params[1] = int(current.waypoints[row].number)
                message.setText(name + ' · 等待回报')
                state.wire_device.submit(code, params, name, lambda reply: message.setText(
                    name + ' · ' + (reply.error or '已响应，参数回显一致')))
            except (ValueError, OSError) as exc:
                message.setText(f'{name} · {exc}')
            return
        if selected_row() < 0:
            message.setText("请先选择要查询的航点")
            return
        fill_editor()
        message.setText("已读取选中航点的装订参数")

    def clear_editor():
        show_fields()
        if edit_action is None:
            waypoint_number.clear()
            next_waypoint.clear()
        message.setText("已清空编辑框")

    def clear_action_highlight():
        nonlocal last_action
        if last_action is not None:
            set_action_highlight(last_action, False)
            last_action = None

    def bind(name, handler):
        button = window.findChild(QPushButton, name)

        def on_click():
            nonlocal last_action
            if last_action is not button:
                clear_action_highlight()
                set_action_highlight(button, True)
                last_action = button
            handler()

        button.clicked.connect(on_click)

    bind("btnAppend", lambda: begin_edit("追加"))
    bind("btnApply", lambda: begin_edit("修改"))
    bind("btnInsert", lambda: begin_edit("插入"))
    bind("btnAppendBottom", commit_point)
    bind("btnDelete", delete_point)
    bind("btnNewRoute", new_route)
    waypoint_number.textEdited.connect(update_suggested_next)
    bind("btnQuery", query_point)
    bind("btnClear", clear_editor)
    search_field = window.findChild(QLineEdit, "editMapSearch")
    message.setTextFormat(Qt.TextFormat.PlainText)
    panel_layout = window.findChild(QLayout, 'mapPanelLayout')
    viewport = MapViewport(route_map)
    slot = panel_layout.indexOf(route_map)
    panel_layout.removeWidget(route_map)
    panel_layout.insertWidget(slot, viewport, 1)
    viewport.addWidget(route_map)

    def map_waypoint_clicked(route_id, index):
        for row, candidate in enumerate(routes):
            if candidate.number == route_id and 0 <= index < len(candidate.waypoints):
                if edit_action in ("追加", "插入"):
                    # 使用已装订的原值和坐标系，点到标记边缘也能精确复用起点。
                    write_draft_coordinates(*candidate.waypoints[index].coordinates())
                    return
                if route() is not candidate:
                    with QSignalBlocker(routes_list):
                        routes_list.setCurrentRow(row)
                    refresh_table(index)
                elif selected_row() == index:
                    fill_editor()
                else:
                    table.selectRow(index)
                clear_action_highlight()
                message.setText(f"已选中 {candidate.number} {candidate.name} · 航点 {candidate.waypoints[index].number}")
                return

    def map_status(text):
        previous = search_field.toolTip()
        search_field.setToolTip(text)
        if "当前为离线" in text or '卫星影像加载失败' in text or (previous and message.text() == previous):
            message.setText(text)

    online = OnlineMap(viewport, route_map, map_status, pick_coordinates, map_waypoint_clicked, window)
    controls = window.findChild(QLayout, 'mapControls')
    layers = {}
    for slot, (key, caption) in enumerate((('standard','标准'), ('satellite','卫星')), 2):
        button = QPushButton(caption, window)
        button.setObjectName('btnMap' + key.title())
        button.setCheckable(True)
        button.setAccessibleName(caption + '底图')
        button.setMinimumSize(45,29)
        controls.insertWidget(slot, button)
        layers[key] = button
        button.clicked.connect(lambda _, mode=key: online.set_base(mode))

    def indicate_base(mode):
        for key, button in layers.items():
            button.setChecked(key == mode)
            set_action_highlight(button, key == mode)
        if mode == 'offline':
            for button in layers.values():
                button.setToolTip('当前为离线示意图，点击重试' + button.text() + '底图')
        else:
            for button in layers.values():
                button.setToolTip('切换至' + button.text() + '底图')
    online.base_changed.connect(indicate_base)
    indicate_base('satellite')
    search_notice = None
    default_message = message.text()

    def show_search_feedback(text):
        nonlocal search_notice
        search_notice = text
        message.setText(text)

    def clear_search():
        nonlocal search_notice
        online.clear_search()
        if search_notice is not None and message.text() == search_notice:
            message.setText(default_message)
        search_notice = None

    online.search_feedback.connect(show_search_feedback)

    def search():
        keyword = search_field.text().strip()
        if keyword:
            online.search_place(keyword)
        else:
            search_field.setFocus()
            message.setText("请输入要定位的地名")

    search_field.textChanged.connect(clear_search)
    search_field.returnPressed.connect(search)
    window.findChild(QPushButton, "btnPlaceSearch").clicked.connect(search)
    camera = window.findChild(QWidget, 'cameraPanel')

    def update_mode(report, _source=None):
        mode_report = report.get('mode')
        if not mode_report or mode_report.get('target') is not None:
            return
        expanded = mode_report['current'] == '水下'
        if expanded != online.expanded:
            camera.setHidden(expanded)
            route_map.set_expanded(expanded)
            online.set_expanded(expanded)

    # Coalesce a telemetry burst. Route editing/selection stays independent of fixes.
    nav_timer = QTimer(window, interval=120, singleShot=True)
    def update_navigation():
        nav_timer.stop()
        mission = state.mission
        nav = mission.navigation()
        guidance = mission.guidance
        view = guidance.display(nav['position'], mission.fix_source)
        if state.wire_device is not None:
            view['scope'] = (mission.task_source, mission.task_id, mission.active)
        nav['guidance'] = view
        lines = guidance.target_lines()
        route_map.set_navigation(nav, lines)
        online.set_navigation(nav)
        online.set_target_lines(lines)
    nav_timer.timeout.connect(update_navigation)
    state.mission.navigation_changed.connect(lambda: None if nav_timer.isActive() else nav_timer.start())
    state.mission.task_changed.connect(update_navigation)
    state.mission.execution_changed.connect(sync_maps)

    bind("btnZoomIn", lambda: online.scale(1.25))
    bind("btnZoomOut", lambda: online.scale(0.8))
    def reset_map():
        clear_search()
        online.scale(0)

    bind("btnResetMap", reset_map)
    route_map.coordinates_picked.connect(pick_coordinates)
    route_map.waypoint_clicked.connect(map_waypoint_clicked)
    table.itemSelectionChanged.connect(fill_editor)
    routes_list.itemSelectionChanged.connect(refresh_table)
    routes_list.itemClicked.connect(give_mission_route)
    routes_list.itemDoubleClicked.connect(rename_route)
    routes_list.setContextMenuPolicy(Qt.ContextMenuPolicy.ActionsContextMenu)
    routes_list.addAction("导出全部航线 JSON…", export_routes).setObjectName("exportRoutesJson")
    route_tip = "双击修改航线名称，右键可导出全部航线"
    if state.wire_device is not None:
        route_tip = "点击给定任务航线，" + route_tip
    routes_list.setToolTip(route_tip)
    routes_list.addItem(route_label(routes[0]))
    routes_list.setCurrentRow(0)
    state.overview_changed.connect(update_mode)
    update_mode(state.overview)
    update_navigation()
    if state.wire_device is not None and state.wire_device.profile.foilcraft_v11:
        def show_progress(update, source):
            if 'mission_summary' not in update:
                return
            progress.setText(update['mission_summary'])
            rid, reached, total, number, phase = update['mission_progress']
            current = next((r for r in routes if int(r.number) == rid), None)
            if not current or not total or len(current.waypoints) != total:
                return
            start, _ = current.endpoint_indices()
            records = {p.number:p for p in current.waypoints}
            ids = []
            key = current.waypoints[start].number
            while key in records and key not in ids:
                ids.append(key)
                key = records[key].next_number
            if len(ids) != total:
                return
            if number and (reached >= total or int(ids[reached]) != number):
                return
            mission = state.mission
            progress_key = (mission.task_id, rid, tuple(ids), reached, number)
            if getattr(window, '_v11_progress', None) == progress_key:
                return
            window._v11_progress = progress_key
            state.report_mission_execution(dict(task=str(mission.task_id), route=rid,
                target=number or None, reached=ids[:reached], pending=ids[reached+1:]), source)
        progress = QLabel('等待艇端航点状态', window)
        progress.setObjectName('hmiRouteProgress')
        progress.setWordWrap(True)
        progress.setStyleSheet('color:#54dcff; font-weight:bold; padding:4px;')
        panel_layout.insertWidget(panel_layout.indexOf(viewport), progress)
        def expire_progress():
            device = state.wire_device
            frame = device.latest.get(0x91)
            if not frame or device.clock()-frame.received_at > 1.5:
                progress.setText('等待任务遥测 · EB 91 未收到或已过期')
        progress_timer = QTimer(window, interval=500)
        progress_timer.timeout.connect(expire_progress)
        progress_timer.start()
        state.overview_changed.connect(show_progress)
    if initial_route is not None:
        # 仿真原点在赤道，默认海图的胶东海岸不在当前任务范围。
        route_map.fit_route = True
        indicate_base('offline')
        online.hide()
        QTimer.singleShot(0, window, lambda: route_map.scale_view(0))
    else:
        QTimer.singleShot(0, window, online.show)
    if state.wire_device is not None:
        from hmi.ui.components.wire_panels import install_wire_panel
        window.wire_inspector = install_wire_panel(window, state.wire_device, 'third')
    return window
