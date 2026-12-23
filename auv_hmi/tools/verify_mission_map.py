"""第三屏实窗联调。--online 测试在线地图，--windows-user 复测启动器未继承配置的情形。"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
import json
import math
import os
from pathlib import Path
import re
import sys
import time
import tempfile
from unittest.mock import patch
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QRect, Qt
from PySide6.QtTest import QTest
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QFileDialog
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QTableWidget,
    QWidget,
)

from hmi.application.console_state import ConsoleState
from hmi.simulation.tuning_device import SimulatedTuningDevice
from hmi.simulation.web_device import Simulator, start_server
from hmi.ui.components import amap_config
from hmi.ui.components.mission_map_viewport import EXPANDED_SCALE, HOME_CENTER, HOME_LONGITUDE_SPAN, MapViewport
from hmi.ui.components.mission_views import RouteMap
from hmi.ui.components.online_map import OnlineMap
from hmi.ui.screens import third


def wait_for(check, reason, seconds=5):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        QApplication.processEvents()
        result = check()
        if result:
            return result
        QTest.qWait(20)
    raise AssertionError(reason)


def js_value(page, expression):
    values = []
    page.runJavaScript("JSON.stringify(" + expression + ")", 0, values.append)
    wait_for(lambda: values, "JS callback")
    return json.loads(values[0]) if values[0] else None


@contextmanager
def no_map_config():
    with patch.dict(os.environ, dict.fromkeys(amap_config.MAP_VARIABLES, "")), patch.object(
        amap_config, "_windows_user_environment", return_value={}
    ):
        yield


def verify(live, captures):
    if live:
        from PySide6.QtWebEngineWidgets import QWebEngineView

        block_sdk = False
        original = QWebEngineView.setHtml

        def observe(view, html, origin):
            # 测试只暴露 SDK 实例用于测量投影和读取覆盖物，仍由真实鼠标和模拟设备触发业务操作。
            if block_sdk:
                # 在此测试页阻止外部 SDK（即使 Chromium 已缓存），不改动操作系统网络。
                local_scripts = "<meta http-equiv=\"Content-Security-Policy\" content=\"script-src 'unsafe-inline'\">"
                html = html.replace("<head>", "<head>" + local_scripts, 1)
            needle = "const map = new AMap.Map("
            assert needle in html
            on_result = "placeSearch.search(keyword, (status, result) => {"
            assert on_result in html
            html = html.replace(on_result, on_result + "window.sdkPlaces = (result?.poiList?.pois || [])"
                                ".filter(p => p.name && p.location).map(p => [p.name, p.location.toArray()]);", 1)
            return original(
                view, html.replace(needle, "const map = window.measuredMap = new AMap.Map(", 1), origin
            )

        QWebEngineView.setHtml = observe
    app = QApplication.instance() or QApplication([])
    state = ConsoleState(app)
    requests = []
    state.mission_preview_requested.connect(requests.append)
    device = SimulatedTuningDevice(state, state=state)
    sim = Simulator(state, device)
    server, origin = start_server(sim)
    with urlopen(origin, timeout=3) as response:
        token = re.search(r'name="simulator-token" content="([\w-]+)"', response.read().decode()).group(1)
    executor = ThreadPoolExecutor(max_workers=1)

    def telemetry(**values):
        def post():
            request = Request(
                origin + "api/session",
                json.dumps({"action": "telemetry", "values": values}).encode(),
                {
                    "Content-Type": "application/json",
                    "X-Simulator-Token": token,
                    "Origin": origin.rstrip("/"),
                },
            )
            with urlopen(request, timeout=4) as response:
                return json.load(response)

        future = executor.submit(post)
        wait_for(future.done, "模拟设备 HTTP 遥测")
        assert not future.result()["errors"], "遥测未通过校验"

    window = third.load_window(state=state)
    window.resize(1600, 930)
    window.show()
    find = lambda kind, name: window.findChild(kind, name)
    camera = find(QWidget, "cameraPanel")
    viewport = window.findChild(MapViewport)
    offline = window.findChild(RouteMap)
    online = window.findChild(OnlineMap)
    routes = find(QListWidget, "routesList")
    table = find(QTableWidget, "waypointsTable")
    basis = find(QComboBox, "comboCoordinateSystem")
    kind = find(QComboBox, "comboWaypointType")
    lon, lat = [find(QLineEdit, s) for s in ("editLongitude", "editLatitude")]
    search_field = find(QLineEdit, "editMapSearch")
    source = search_field.toolTip
    message = find(QLabel, "lblMissionMessage")

    def button(name):
        find(QPushButton, name).click()
        QApplication.processEvents()

    def await_live():
        wait_for(lambda: online.loaded or ("当前为离线" in source()), "地图加载无响应", 70)
        assert online.loaded and viewport.currentWidget() is online.view, source()
        assert source() == "高德地图已连接 · 拾点为 GCJ-02", source()

    def js(expr):
        assert online.loaded, source()
        return js_value(online.view.page(), expr)

    def map_pos(point):
        if not live:
            return offline.map_point(*point).toPoint()
        result = js("((p)=>[p.getX(),p.getY()])(measuredMap.lngLatToContainer(" + json.dumps(point) + "))")
        return QPoint(*map(round, result))

    def click(p):
        target = (online.view.focusProxy() or online.view) if live else offline
        # Chromium 从 Qt 的渲染子窗口接收分开的移动、按下和松开事件。
        QTest.mouseMove(target, p)
        QTest.qWait(55)
        QTest.mousePress(target, Qt.MouseButton.LeftButton, pos=p)
        QTest.qWait(65)
        QTest.mouseRelease(target, Qt.MouseButton.LeftButton, pos=p)
        QTest.qWait(320)

    def click_html(selector):
        # 地图重连时 details 已打开，其子项可能尚未布局到可点击位置。
        def hit_position():
            return js("(el => { if (!el) return null; const r = el.getBoundingClientRect(); "
                      "const x = Math.round(r.x+r.width/2), y = Math.round(r.y+r.height/2); "
                      "return r.width && r.height && el.contains(document.elementFromPoint(x,y)) ? [x,y] : null; "
                      "})(document.querySelector(" + json.dumps(selector) + "))")
        position = wait_for(hit_position, f'{selector} 未显示在可点击位置')
        click(QPoint(*position))

    def verify_place(index):
        name, expected = js("window.sdkPlaces")[index]
        wait_for(lambda: message.text().startswith(f"已定位至{name} ·"), f"应选中{name}")
        pins = js("measuredMap.getAllOverlays('marker').filter(m=>m.getContent()?.classList?.contains('place-pin'))"
                  ".map(m=>m.getPosition().toArray())")
        assert len(pins) == 1 and max(abs(a-b) for a, b in zip(pins[0], expected)) < 1e-6, pins
        center = js("measuredMap.getCenter().toArray()")
        assert max(abs(a-b) for a, b in zip(center, expected)) < 1e-5, (center, expected)
        pin_tip = js("((r)=>[r.x+r.width/2,r.bottom])(document.querySelector('.place-pin').getBoundingClientRect())")
        assert (QPoint(*map(round, pin_tip)) - map_pos(expected)).manhattanLength() <= 2, pin_tip
        return name, expected

    def drag_map(start, delta):
        if live:
            target = window.windowHandle()
            start = online.view.mapTo(window, start)
        else:
            target = offline
        QTest.mouseMove(target, start)
        QTest.qWait(40)
        QTest.mousePress(target, Qt.MouseButton.LeftButton, pos=start)
        for fraction in (0.15, 0.4, 0.7, 1):
            QTest.mouseMove(target, start + delta * fraction)
            QTest.qWait(40)
        QTest.mouseRelease(target, Qt.MouseButton.LeftButton, pos=start + delta)
        QTest.qWait(200)

    def add_point(point, coord, point_kind='航行'):
        button("btnAppend")
        lon.setText(str(point[0]))
        lat.setText(str(point[1]))
        basis.setCurrentText(coord)
        kind.setCurrentText(point_kind)
        button("btnAppendBottom")

    def change_kind(row, value, position=None):
        table.selectRow(row)
        button('btnApply')
        kind.setCurrentText(value)
        if position:
            lon.setText(str(position[0]))
            lat.setText(str(position[1]))
        button('btnAppendBottom')

    def rename(name):
        with patch.object(QInputDialog, "getText", return_value=(name, True)):
            routes.itemDoubleClicked.emit(routes.currentItem())

    def snapshot(name, widget=window, local_rect=None):
        if captures:
            captures.mkdir(parents=True, exist_ok=True)
            QTest.qWait(600)
            local_rect = local_rect or widget.rect()
            rect = QRect(widget.mapTo(window, local_rect.topLeft()), local_rect.size())
            assert window.grab(rect).save(str(captures / f"{name}.png"))

    def passed(n, text):
        print(f"{n:02d} PASS {text}", flush=True)

    def check_endpoints():
        # 使用第一条空白草稿，经装订/修改按钮驱动两种地图，不向外发送任务。
        assert table.rowCount() == 0
        assert [kind.itemText(i) for i in range(kind.count())] == ['起始', '航行', '作业', '结束']
        coord = 'GCJ-02' if live else 'WGS84'
        a, b, c = (120.3291234567, 36.0559876543), (120.367, 36.044), (120.411, 36.057)

        def expect(roles):
            expected = [[index, role, index == table.currentRow()] for index, role in sorted(roles.items())]
            model = offline.routes[0]
            actual = sorted([index, role, chosen] for index, _, role, chosen in offline._markers(model))
            assert actual == expected, (actual, expected)
            if live:
                expression = "Array.from(document.querySelectorAll('.waypoint[data-route-id=\"01\"]'), " \
                             "d=>[Number(d.dataset.pointIndex),d.dataset.role,d.classList.contains('selected')])" \
                             ".sort((a,b)=>a[0]-b[0])"
                wait_for(lambda: js(expression) == expected, f'高德标记应为 {expected}')
                assert js("Array.from(document.querySelectorAll('.waypoint')).every(d=>d.textContent==='' && d.dataset.state==='plan')")
                assert js("measuredMap.getAllOverlays('circle').length") == 0
                assert js("document.querySelectorAll('.waypoint.selected').length") == 1
                assert js("getComputedStyle(document.querySelector('.waypoint.selected em')).borderColor") == 'rgb(255, 255, 255)'

        add_point(a, coord)
        expect({0: 'both'})
        add_point(b, coord)
        add_point(c, coord)
        table.selectRow(1)
        expect({0: 'start', 1: 'normal', 2: 'end'})
        if captures:
            rect = QRect(map_pos(a), map_pos(c)).normalized().united(QRect(map_pos(b), map_pos(b)))
            snapshot('waypoint-markers', viewport, rect.adjusted(-26, -25, 26, 25))
        table.selectRow(2)
        button('btnApply')
        successor = find(QLineEdit, 'editNextWaypoint')
        successor.setText('01')
        button('btnAppendBottom')
        expect({0: 'start', 1: 'normal', 2: 'end'})  # 末点接回起点，但两点的坐标不同。
        change_kind(0, '起始')
        change_kind(2, '结束')
        change_kind(1, '起始')
        change_kind(0, '结束')
        assert [table.item(i, 2).text() for i in range(3)] == ['结束', '起始', '航行']
        expect({0: 'end', 1: 'start', 2: 'normal'})
        change_kind(2, '结束')
        assert table.item(1, 2).text() == '起始'
        change_kind(0, '起始')
        table.selectRow(2)
        button('btnDelete')
        table.selectRow(1)
        expect({0: 'start', 1: 'end'})
        button('btnAppend')
        kind.setCurrentText('结束')
        successor.setText('01')
        depth = find(QLineEdit, 'editDepth')
        depth.setText('5.25')
        click(map_pos((120.355, 36.074)))
        free_pick = lon.text(), lat.text()
        assert free_pick[0] and free_pick[1] and table.currentRow() == 1 and table.rowCount() == 2
        hit = map_pos(a) + QPoint(2, 1)  # 点在圆靶边缘也应直接复用源航点的全部精度。
        drag_map(hit, QPoint(44, 20))
        assert (lon.text(), lat.text()) == free_pick and table.currentRow() == 1
        drag_map(hit + QPoint(44, 20), QPoint(-44, -20))
        hit = map_pos(a) + QPoint(2, 1)
        target = (online.view.focusProxy() or online.view) if live else offline
        QTest.mouseMove(target, hit)
        if live:
            assert js(f'getComputedStyle(document.elementFromPoint({hit.x()}, {hit.y()})).cursor') == 'pointer'
        else:
            wait_for(lambda: offline.cursor().shape() == Qt.CursorShape.PointingHandCursor, '悬停航点为手形')
        click(hit)
        assert (float(lon.text()), float(lat.text())) == a and basis.currentText() == coord
        assert kind.currentText() == '结束' and depth.text() == '5.25' and successor.text() == '01'
        assert not lon.isReadOnly() and routes.currentRow() == 0 and table.currentRow() == 1 and table.rowCount() == 2
        button('btnAppendBottom')
        assert table.rowCount() == 3 and [table.item(i, 2).text() for i in (0, 2)] == ['起始', '结束']
        expect({1: 'normal', 2: 'both'})
        change_kind(2, '结束', position=c)
        expect({0: 'start', 1: 'normal', 2: 'end'})
        change_kind(2, '结束', position=a)
        table.selectRow(0)
        expect({0: 'both', 1: 'normal'})
        if captures:
            rect = QRect(map_pos(a), map_pos(b)).normalized().adjusted(-26, -25, 26, 25)
            snapshot('waypoint-coincident', viewport, rect)
        if live:
            button('btnApply')
            basis.setCurrentText('WGS84')
            button('btnAppendBottom')
            expect({0: 'start', 1: 'normal', 2: 'end'})
            converted_start = js("measuredMap.getAllOverlays('marker').find(marker => "
                                 "marker.getContent()?.dataset?.role === 'start').getPosition().toArray()")
            change_kind(2, '结束', position=tuple(round(n, 6) for n in converted_start))
            wait_for(lambda: js("document.querySelectorAll('.waypoint').length === 2 && "
                                "document.querySelector('.waypoint.selected')?.dataset.role === 'both'"),
                     'WGS84 起点与高德同址终点共用一个标记')
        for index in (2, 1, 0):
            table.selectRow(index)
            button('btnDelete')
        assert table.rowCount() == 0 and offline.routes[0]['markers'] == []
        print('   PASS 追加拾取起点原值、手形、拖动保护、同址合并及分离、删除至空航线', flush=True)

    try:
        if live:
            # 通过第三屏自己的启动回调连接。
            await_live()
        else:
            wait_for(lambda: "未配置" in source(), "无凭据回退")
            assert viewport.currentWidget() is offline
        assert camera.isVisible()
        assert viewport.entries.count() == 1
        if live:
            style = js("measuredMap.getMapStyle()")
            assert style in ("amap://styles/normal", "normal"), f"预期标准彩色底图，实际样式 {style}"
            home = js("measuredMap.getCenter().toArray()")
            assert max(abs(a - b) for a, b in zip(home, HOME_CENTER)) < 0.00001
            home_zoom = math.log2(js("document.getElementById('map').clientWidth") * 360 / (256 * HOME_LONGITUDE_SPAN))
            assert abs(js("measuredMap.getZoom()") - home_zoom) < 0.02
        for removed in ("btnMap", "btnSatellite", "btnContours", "lblMapSource", "lblVehiclePosition"):
            assert find(QWidget, removed) is None, removed
        button("btnPlaceSearch")
        assert message.text() == "请输入要定位的地名"
        if live:
            search_field.setText("上海市")
            QTest.keyClick(search_field, Qt.Key.Key_Return)
            wait_for(lambda: message.text().startswith("已定位"), "回车搜索上海", 16)
            matches = js("window.sdkPlaces")
            _, (x, y) = verify_place(next(i for i, (name, _) in enumerate(matches) if name == "上海市"))
            assert 121.4 < x < 121.55 and 31.16 < y < 31.3
            previous = js("measuredMap.getCenter().toArray()")
            # 暂存一次旧请求，再让它在下一次真实高德响应之后到达。
            js("(() => { const original = AMap.PlaceSearch.prototype.search; AMap.PlaceSearch.prototype.search = "
               "function(keyword, cb) { AMap.PlaceSearch.prototype.search = original; window.deliverOldPlace = "
               "()=>cb('no_data', {}); }; consoleMap.searchPlace('旧的查询'); })()")
            wait_for(lambda: js("Boolean(window.deliverOldPlace)"), "暂存旧回调")
            search_field.setText("青岛栈桥")
            button("btnPlaceSearch")
            wait_for(lambda: js("document.querySelector('#places').open"), "按钮搜索返回多个匹配地点", 16)
            assert js("measuredMap.getCenter().toArray()") == previous
            click_html('#place-list button:nth-child(2)')
            name, (x, y) = verify_place(1)
            feedback = message.text()
            js("window.deliverOldPlace()")
            QTest.qWait(120)
            assert message.text() == feedback and js("document.querySelector('.place-pin').title") == name
            assert table.rowCount() == 0 and not lon.text() and not lat.text()
            snapshot("place-search", find(QWidget, "mapPanel"))
            print(f"   地名搜索 · {message.text()} ({x:.6f}, {y:.6f})", flush=True)
            click_html('.place-pin')
            assert lon.isReadOnly() and not lon.text()
            button('btnAppend')
            click_html('.place-pin')
            wait_for(lambda: (lon.text(), lat.text()) == (f'{x:.6f}', f'{y:.6f}'), '搜索图钉坐标填入草稿')
            assert table.rowCount() == 0
            button("btnResetMap")
            wait_for(lambda: abs(js("measuredMap.getZoom()") - home_zoom) < 0.02, "搜索后复位")
        telemetry(longitude=120.322, latitude=36.073)
        if live:
            wait_for(
                lambda: js("measuredMap.getAllOverlays('marker').some(o => o.getContent()?.classList?.contains('fix-dot'))"), "显示遥测位置"
            )
        assert (
            max(abs(a - b) for a, b in zip(js("measuredMap.getCenter().toArray()"), HOME_CENTER)) < 0.00001
            if live
            else offline.center == HOME_CENTER
        )
        if not live:
            area = offline.plot_area()
            assert math.isclose(offline.coordinates_at(area.topRight())[0] - offline.coordinates_at(area.topLeft())[0],
                                HOME_LONGITUDE_SPAN)
        passed(1, "胶东半岛首页，首次定位保持视野")

        # 后续拾点/选中用例针对青岛近岸的密集航点，显式切到该测试视野。
        if live:
            js("(measuredMap.setZoomAndCenter(12,[120.33,36.07],true),true)")
        else:
            offline.center = (120.33, 36.07)
            offline.zoom = HOME_LONGITUDE_SPAN / .16
            offline.update()

        for p in [(120.308, 36.07), (120.324, 36.063)]:
            click(map_pos(p))
            assert re.fullmatch(r"\d+\.\d{6}", lon.text()) and re.fullmatch(
                r"\d+\.\d{6}", lat.text()
            ), "拾点回填"
            assert abs(float(lon.text()) - p[0]) < 0.00065 and abs(float(lat.text()) - p[1]) < 0.00065
        assert table.rowCount() == 0 and basis.currentText() == ("GCJ-02" if live else "WGS84")
        passed(2, "两次真实点击拾点，确认前航点数为零")
        check_endpoints()

        names = ["港外巡测", "近岸复测", "外海测线"]
        tracks = [
            [(120.268, 36.082), (120.288, 36.074), (120.310, 36.080)],
            [(120.291, 36.057), (120.312, 36.049), (120.331, 36.052)],
            [(120.335, 36.046), (120.354, 36.052), (120.371, 36.043)],
        ]
        coord = "GCJ-02" if live else "WGS84"
        requests.clear()
        for r, track in enumerate(tracks):
            if r:
                button("btnNewRoute")
            rename(names[r])
            for i, point in enumerate(track):
                add_point(
                    point,
                    (
                        "WGS84"
                        if live and (r, i) == (0, 1)
                        else "GCJ-02" if not live and (r, i) == (0, 1) else coord
                    ),
                )
            assert len(requests) == 3 * (r + 1)
        complete_requests = requests[2::3]
        assert [r["name"] for r in complete_requests] == names
        assert all([p["number"] for p in r["waypoints"]] == ["01", "02", "03"] for r in complete_requests)
        assert not find(QPushButton, "btnSend").isEnabled()
        mixed = complete_requests[0]["waypoints"][1]
        assert mixed["coordinate_system"] == ("WGS84" if live else "GCJ-02")
        assert (mixed["longitude"], mixed["latitude"]) == tracks[0][1]
        with tempfile.TemporaryDirectory() as export_dir:
            destination = Path(export_dir) / "plan.json"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(destination), "JSON")):
                routes.findChild(QAction, "exportRoutesJson").trigger()
            saved = json.loads(destination.read_text(encoding="utf-8"))["routes"]
            assert saved[0]["waypoints"][1] == mixed and [r["name"] for r in saved] == names
        if live:
            wait_for(lambda: js("measuredMap.getAllOverlays('polyline').length") == 3, "多条实际折线")
            actual = js(
                "measuredMap.getAllOverlays('polyline').find(o=>o.getOptions().strokeColor.toLowerCase()==='#88a8c6').getPath()[1].toArray()"
            )
            assert abs(actual[0] - mixed["longitude"]) > 0.001
        else:
            from hmi.application.mission_telemetry import wgs_position
            expected = wgs_position(mixed['longitude'], mixed['latitude'], mixed['coordinate_system'])
            assert (offline._route_points(offline.routes[0])[1] - offline.map_point(*expected)).manhattanLength() < 0.01
        passed(3, "任务快照及 JSON 导出保留航点编号、坐标原值和坐标系")
        initial_colors = [e[2] for e in viewport.metadata]
        assert len(set(initial_colors)) == 3 and viewport.entries.count() == 3
        assert all(name in viewport.entries.item(i).text() for i, name in enumerate(names))
        if live:
            colors = js(
                "measuredMap.getAllOverlays('polyline').map(o=>o.getOptions().strokeColor.toLowerCase())"
            )
            assert set(colors) == {c.lower() for c in initial_colors}
        passed(4, "三条独立航线同屏，图例颜色一一对应")

        button("btnNewRoute")
        assert table.rowCount() == 0 and viewport.entries.count() == 4
        add_point((120.35, 36.077), coord)
        assert table.rowCount() == 1
        button("btnDelete")
        assert table.rowCount() == 0
        rename("待规划")
        routes.setCurrentRow(1)
        table.selectRow(0)
        button("btnInsert")
        assert table.rowCount() == 3
        number = find(QLineEdit, "editWaypointNumber")
        number.setText("07")
        if live:
            # 从别的航线拾取 WGS84 点。底图位置经过转换，草稿应当收到原始 WGS84 坐标。
            foreign_point = tuple(mixed[k] for k in ('longitude', 'latitude'))
            click_html('.waypoint[data-route-id="01"][data-point-index="1"]')
        else:
            foreign_point = tracks[0][0]
            click(map_pos(foreign_point))
        assert number.text() == '07' and routes.currentRow() == 1 and table.currentRow() == 0
        assert tuple(map(float, (lon.text(), lat.text()))) == foreign_point and basis.currentText() == 'WGS84'
        button("btnAppendBottom")
        assert table.rowCount() == 4
        assert [(table.item(i, 0).text(), table.item(i, 1).text()) for i in range(2)] == [
            ("01", "07"),
            ("07", "02"),
        ]
        button("btnApply")
        lon.setText("120.298")
        button("btnAppendBottom")
        assert table.item(1, 3).text() == "120.298000"
        button("btnDelete")
        assert table.rowCount() == 3 and table.item(0, 1).text() == "02"
        rename("近岸复测")
        assert [e[2] for e in viewport.metadata][:3] == initial_colors
        if live:
            wait_for(
                lambda: js(
                    "measuredMap.getAllOverlays('polyline').map(o=>o.getPath().length).sort().join(',')"
                )
                == "3,3,3",
                "增删改同步",
            )
        passed(5, "跨航线拾点保留插入行、原坐标系与下一号；修改、删除、重命名")

        anchor = map_pos(tracks[0][0])
        start = anchor
        draft = lon.text(), lat.text(), routes.currentRow(), table.currentRow()
        shift = QPoint(64, 28)
        drag_map(start, shift)
        assert (map_pos(tracks[0][0]) - anchor - shift).manhattanLength() < 5, "从航点拖图应当跟手"
        assert draft == (lon.text(), lat.text(), routes.currentRow(), table.currentRow()), "拖动误触拾点或选择"
        drag_map(start + shift, -shift)
        assert (map_pos(tracks[0][0]) - anchor).manhattanLength() < 5
        click(map_pos(tracks[0][0]))
        wait_for(lambda: routes.currentRow() == 0 and table.currentRow() == 0, "跨线选中 01 号航点")
        assert float(lon.text()) == tracks[0][0][0] and basis.currentText() == coord
        passed(6, "点击另一条航线的 01 号航点，列表和编辑框选中正确航点")
        telemetry(mode={"current": "水翼"})
        before_size = viewport.size()
        telemetry(mode={"current": "水翼", "target": "水下"})
        assert camera.isVisible()
        first_point = tracks[1][0]
        second_point = tracks[1][2]
        delta = map_pos(second_point) - map_pos(first_point)
        view_before = online.view
        snapshot("normal")
        telemetry(mode={"current": "水下"})
        wait_for(lambda: camera.isHidden() and viewport.height() > before_size.height() * 1.4, "左栏展开")
        if live:
            wait_for(lambda: abs(js("measuredMap.getZoom()") - 12.5) < 0.02, "高德半级缩放")
            assert online.view is view_before
        passed(7, "经模拟设备 HTTP 进入稳定水下，摄像头隐藏，地图填满左栏")
        enlarged = map_pos(second_point) - map_pos(first_point)
        assert math.isclose(enlarged.x() / delta.x(), EXPANDED_SCALE, abs_tol=0.14)
        assert math.isclose(enlarged.y() / delta.y(), EXPANDED_SCALE, abs_tol=0.15)
        click(map_pos(tracks[1][0]))
        assert routes.currentRow() == 1 and table.currentRow() == 0
        snapshot("underwater")
        passed(8, f"两轴放大倍率 {enlarged.x()/delta.x():.3f} / {enlarged.y()/delta.y():.3f}，放大后选中正确")

        # 通过鼠标拖动检查用户所选地图中心和当前编辑框在往返后仍可用。
        read_center = (lambda: js("measuredMap.getCenter().toArray()")) if live else (lambda: offline.center)
        initial_center = read_center()
        gesture = (online.view.focusProxy() or online.view) if live else offline
        start = QPoint(gesture.width() // 3, gesture.height() // 3)
        drag_map(start, QPoint(60, 0))
        wait_for(lambda: abs(read_center()[0] - initial_center[0]) > 0.001, "水下地图拖动")
        QTest.qWait(550)
        manual_center = read_center()
        button("btnZoomIn")
        QTest.qWait(200)
        if live:
            zoom = js("measuredMap.getZoom()")
        else:
            zoom = offline.zoom
        button("btnApply")
        assert not lon.isReadOnly()
        lon.setText("120.123456")
        telemetry(mode={"current": "水下"})
        telemetry(mode={"current": "水下", "target": "滑翔"})
        assert camera.isHidden() and lon.text() == "120.123456"
        for _ in range(3):
            telemetry(mode={"current": "滑翔"})
            QTest.qWait(90)
            assert camera.isVisible() and viewport.size() == before_size
            telemetry(mode={"current": "水下"})
            QTest.qWait(90)
        assert lon.text() == "120.123456" and table.currentRow() == 0
        assert abs((js("measuredMap.getZoom()") if live else offline.zoom) - zoom) < 0.02
        assert max(abs(a - b) for a, b in zip(read_center(), manual_center)) < 0.0001, "手动中心发生漂移"
        telemetry(mode={"current": "滑翔"})
        passed(9, "重复遥测及三次往返保留手动缩放和编辑草稿")

        if live:
            online._drop_view()
            search_field.setText("青岛栈桥")
            with no_map_config():
                button("btnPlaceSearch")
                assert "缺少Key和安全密钥" in source() and viewport.currentWidget() is offline
            block_sdk = True
            button("btnPlaceSearch")
            wait_for(lambda: viewport.currentWidget() is offline and "当前为离线" in source(),
                     "SDK 无法加载后应回退离线", 40)
            assert viewport.currentWidget() is offline and table.rowCount() == 3
            block_sdk = False
            button("btnPlaceSearch")
            await_live()
            wait_for(lambda: js("document.querySelector('#places').open"), "连接后完成排队中的搜索", 16)
            click_html('#place-list button:nth-child(1)')
            verify_place(0)
            assert viewport.entries.count() == 4 and table.rowCount() == 3
        else:
            search_field.setText("上海市")
            button("btnPlaceSearch")
            assert "未配置" in message.text() and table.rowCount() == 3
        passed(10, "离线编辑及搜索重连" if live else "离线可编辑，搜索提示缺少配置")
        for r in (0, 1):
            routes.setCurrentRow(r)
            change_kind(1, '起始')
        routes.setCurrentRow(0)
        assert table.item(1, 2).text() == '起始'
        assert all(sum(m['role'] == 'start' for m in route['markers']) == 1 for route in offline.routes[:2])
        print('   PASS 两条航线可各自指定一个起点', flush=True)
    finally:
        executor.shutdown()
        server.shutdown()
        server.server_close()
        online._drop_view()
        window.close()
        window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        app.processEvents()
        if live:
            QWebEngineView.setHtml = original


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--online", action="store_true", help="使用本机配置联调高德")
    mode.add_argument("--windows-user", action="store_true", help="仅使用当前 Windows 账户已保存的配置联调高德")
    parser.add_argument("--capture-dir", type=Path, help="保存普通布局和水下布局的实窗截图")
    options = parser.parse_args()
    if options.windows_user:
        if sys.platform != "win32":
            parser.error("--windows-user 需要 Windows")
        for name in amap_config.MAP_VARIABLES:
            os.environ.pop(name, None)
    live = options.online or options.windows_user
    with nullcontext() if live else no_map_config():
        verify(live, options.capture_dir)
