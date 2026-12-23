"""Real widget regression checks for the scrollable trend console and mission overlays."""

import argparse
from math import cos, log2, radians, sin
from pathlib import Path
from time import monotonic
from unittest.mock import Mock, patch

from verify_mission_map import no_map_config, js_value, wait_for
from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QPointF, QRect, Qt
from PySide6.QtGui import QImage, QPainter, QWheelEvent
from PySide6.QtPositioning import QGeoCoordinate
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QLineEdit,
    QGridLayout,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QWidget,
)
from hmi.application.console_state import ConsoleState
from hmi.simulation.tuning_device import SimulatedTuningDevice
from hmi.simulation.web_device import Simulator
from hmi.ui.components.mission_map_viewport import HOME_LONGITUDE_SPAN, MapViewport
from hmi.ui.components.mission_symbols import BLUE, DARK, MINT, PLAN, mark
from hmi.ui.components.mission_views import RouteMap
from hmi.ui.components.online_map import OnlineMap
from hmi.ui.components.trend_board import TrendBoard
from hmi.ui.screens import second, third

ORIGIN = (120.3795, 36.0563)
CORNERS = [(-113, 92), (-98, 42), (-37, 27), (-60, 64), (12, 82)]


def gps(east, north):
    return ORIGIN[0] + east / (111319.49 * cos(radians(ORIGIN[1]))), ORIGIN[1] + north / 111319.49


def grab(widget, dest, name):
    if dest:
        dest.mkdir(parents=True, exist_ok=True)
        assert widget.grab().save(str(dest / (name + '.png')))


def check_map(live, dest):
    state = ConsoleState()
    device = SimulatedTuningDevice(state, state=state)
    sim = Simulator(state, device)
    if live:
        from PySide6.QtWebEngineWidgets import QWebEngineView

        original = QWebEngineView.setHtml

        def observe(view, html, origin):
            return original(
                view,
                html.replace('const map = new AMap.Map(', 'const map = window.measuredMap = new AMap.Map('),
                origin,
            )

        manager = patch.object(QWebEngineView, 'setHtml', observe)
    else:
        manager = no_map_config()
    with manager:
        w = third.load_window(state=state)
        w.resize(1600, 930)
        w.show()

        def get(t, n):
            return w.findChild(t, n)

        def click(n):
            get(QPushButton, n).click()

        online = w.findChild(OnlineMap)
        off = w.findChild(RouteMap)
        vp = w.findChild(MapViewport)
        status = get(QLineEdit, 'editMapSearch')
        table = get(QTableWidget, 'waypointsTable')

        def js(expr):
            assert online.view is not None, status.toolTip()
            return js_value(online.view.page(), expr)

        def check_arrivals(*expected):
            markers = off.routes[0]['markers']
            actual = sorted((m['rows'][0], m['radius']) for m in markers if m['radius'] is not None)
            assert actual == sorted(expected), actual
            if live:
                count = len(markers)
                meters = sorted(radius for _, radius in expected)
                wait_for(lambda: js("document.querySelectorAll('.waypoint').length") == count
                    and js("[...document.querySelectorAll('.waypoint')].every(d => getComputedStyle(d,'::before').content === 'none')")
                    and js("measuredMap.getAllOverlays('circle').map(c=>c.getRadius()).sort((a,b)=>a-b)") == meters,
                    '仅有效半径生成米制圆', 15)

        def check_offline_radius():
            # 用航段的地理测量作独立参考，包括缩到 1 px 以下时的真实绘制参数。
            center = QGeoCoordinate(ORIGIN[1], ORIGIN[0])
            old_zoom = off.zoom
            try:
                for zoom in (1, 1000):
                    off.zoom = zoom
                    point = off.map_point(*ORIGIN)
                    painter = Mock()
                    for meters in (None, 0):
                        off._paint_radius(painter, point, meters)
                    painter.drawEllipse.assert_not_called()
                    for meters in (10, 25, 100):
                        off._paint_radius(painter, point, meters)
                        origin, rx, ry = painter.drawEllipse.call_args.args
                        assert origin == point
                        for axis_point in (point + QPointF(rx, 0), point - QPointF(0, ry)):
                            lon, lat = off.coordinates_at(axis_point)
                            distance = center.distanceTo(QGeoCoordinate(lat, lon))
                            assert abs(distance - meters) < .01, (zoom, meters, distance)
            finally:
                off.zoom = old_zoom

        def check_offline_badges():
            # 直接检查绘制结果，反馈字段正确也可能画出两个几乎相同的点。
            for role in ('normal', 'start', 'end', 'both'):
                for status in ('pending', 'reached'):
                    image = QImage(64, 64, QImage.Format.Format_ARGB32_Premultiplied)
                    image.fill(Qt.GlobalColor.transparent)
                    with QPainter(image) as painter:
                        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                        painter.translate(32, 32)
                        painter.scale(2, 2)
                        mark(painter, role, status, PLAN, chosen=True)
                    colors = {image.pixelColor(x, y).name().upper() for x in range(26, 38) for y in range(26, 38)}
                    if status == 'pending':
                        assert image.pixelColor(32, 32).alpha() == 0
                        assert BLUE in {image.pixelColor(x, 32).name().upper() for x in range(32, 45)}
                    else:
                        assert {MINT, DARK} <= colors, (role, colors)
            for status, side in ((None, 10), ('pending', 14), ('reached', 14), ('target', 14)):
                painter = Mock()
                mark(painter, 'end', status, PLAN, chosen=True)
                frame = painter.drawRect.call_args.args[0]
                assert abs(frame.width() + 1.2 - side) < .01 and frame.width() == frame.height()

        def check_online_badges(expected):
            if not live:
                return
            expression = """[...document.querySelectorAll('.waypoint')].sort((a,b) =>
                a.dataset.pointIndex-b.dataset.pointIndex).map(d => {
                    const badge = d.querySelector('b'), state = d.dataset.state;
                    const style = getComputedStyle(badge), check = getComputedStyle(badge,'::after');
                    const frame = parseFloat(getComputedStyle(d.querySelector('i')).width);
                    const scale = parseFloat(getComputedStyle(d).fontSize);
                    const endFits = d.dataset.role !== 'end' ||
                        Math.abs(frame/scale - (state === 'plan' ? 10 : 14)) < .1;
                    const ink = state === 'reached' ? style.backgroundColor === 'rgb(101, 230, 177)' &&
                        check.content !== 'none' && parseFloat(check.borderBottomWidth) > 0 :
                        check.content === 'none' && (state !== 'pending' ||
                        (style.backgroundColor === 'rgba(0, 0, 0, 0)' && style.borderColor === 'rgb(114, 184, 255)'));
                    return ink && endFits ? state : 'bad-style';
                })"""
            wait_for(lambda: js(expression) == expected, f'图上航点状态及终点尺寸 {expected}')

        def rendered_leg():
            return js("""(() => {
                const label = document.querySelector('.leg-distance');
                const points = [...document.querySelectorAll('.waypoint')];
                if (!label || points.length !== 2) return null;
                const center = element => { const r = element.getBoundingClientRect();
                    return [r.left + r.width / 2, r.top + r.height / 2]; };
                const [a,b] = points.map(center), p = center(label);
                const style = getComputedStyle(label);
                return {text:label.textContent, size:parseFloat(style.fontSize),
                    plain:style.backgroundColor === 'rgba(0, 0, 0, 0)' && style.backgroundImage === 'none'
                        && style.borderWidth === '0px' && style.boxShadow === 'none',
                    error:Math.hypot(p[0]-(a[0]+b[0])/2,p[1]-(a[1]+b[1])/2),
                    passthrough:!document.elementFromPoint(...p)?.closest('.leg-anchor')};
            })()""")

        try:
            check_offline_radius()
            check_offline_badges()
            if live:
                wait_for(lambda: online.loaded or '离线' in status.toolTip(), '地图启动', 40)
                assert online.loaded, status.toolTip()
                assert online.base == 'satellite' and js(
                    'measuredMap.getLayers().some(l=>l instanceof AMap.TileLayer.Satellite)'
                )
                width = js("document.getElementById('map').clientWidth")
                assert abs(js('measuredMap.getZoom()') - log2(width * 360 / (256 * HOME_LONGITUDE_SPAN))) < .02
            for i, point in enumerate(CORNERS):
                click('btnAppend')
                lon, lat = gps(*point)
                get(QLineEdit, 'editLongitude').setText(str(lon))
                get(QLineEdit, 'editLatitude').setText(str(lat))
                get(QComboBox, 'comboCoordinateSystem').setCurrentText('WGS84')
                get(QComboBox, 'comboWaypointType').setCurrentText(
                    '起始' if i == 0 else '结束' if i == 4 else '航行'
                )
                if i == 1:
                    get(QLineEdit, 'editArrivalRadius').setText('25')
                elif i == 3:
                    get(QLineEdit, 'editArrivalRadius').setText('10')
                click('btnAppendBottom')
                if i == 1:
                    assert state.mission.execution is None and off.selected == 1
                    leg, = off.routes[0]['legs']
                    assert (leg['start'], leg['end'], leg['label']) == (0, 1, '52.1 m'), leg
                    assert float(get(QLineEdit, 'editArrivalRadius').text()) == 25
                    check_arrivals((1, 25))
                    if live:
                        # 切换底图和缩放后仍使用同一个米制半径。
                        for base in ('standard', 'satellite'):
                            click('btnMap' + base.capitalize())
                            wait_for(lambda: online.active_base == base, base)
                            check_arrivals((1, 25))
                            assert js("(()=>{const c=measuredMap.getAllOverlays('circle')[0];"
                                      "const m=measuredMap.getAllOverlays('marker').find(m=>m.getContent()?.classList?.contains('selected'));"
                                      "return c.getCenter().distance(m.getPosition())<0.2 && c.getOptions().strokeStyle==='dashed'})()")
                        sizes = []
                        for level in (16, 18):
                            js(f"(measuredMap.setZoomAndCenter({level},measuredMap.getAllOverlays('circle')[0].getCenter(),true),true)")
                            wait_for(lambda: abs(js('measuredMap.getZoom()') - level) < .01, '航段缩放')
                            QTest.qWait(250)
                            actual = rendered_leg()
                            assert actual and actual['error'] < 1.6 and actual['text'] == leg['label'], actual
                            assert actual['plain'] and actual['passthrough'], actual
                            check_arrivals((1, 25))
                            sizes.append(actual['size'])
                        assert sizes[0] < sizes[1] == 12, sizes
                        print('PASS rendered leg at zoom 16/18, on midpoint, pointer passthrough:', actual, flush=True)
                    elif dest:
                        off.center = gps(-105, 65)
                        off.zoom = (111319.49 * cos(radians(off.center[1])) * HOME_LONGITUDE_SPAN
                                    / (off.plot_area().width() * .6))
                        off.repaint()
                    if dest:
                        if live:
                            QTest.qWait(1200)
                        grab(vp, dest, 'third-arrival-' + ('satellite' if live else 'offline'))
                    table.clearSelection()
                    assert off.selected == -1
                    check_arrivals((1, 25))
                    if live:
                        wait_for(lambda: js("document.querySelectorAll('.waypoint.selected').length") == 0,
                                 '取消所有航点选中后保留半径圈')
                    table.selectRow(1)
                    click('btnApply')
                    get(QLineEdit, 'editTaskRadius').setText('0')
                    click('btnAppendBottom')
                    check_arrivals()
                    click('btnApply')
                    get(QLineEdit, 'editTaskRadius').setText('200')
                    click('btnAppendBottom')
                    check_arrivals((1, 25))
                    table.selectRow(0)
                    check_arrivals((1, 25))
                    click('btnApply')
                    get(QLineEdit, 'editArrivalRadius').setText('0')
                    click('btnAppendBottom')
                    check_arrivals((1, 25))
                    table.selectRow(1)
                    check_arrivals((1, 25))
            assert table.rowCount() == 5 and all(x is None for x in off.routes[0]['statuses'])
            check_online_badges(['plan'] * 5)
            assert [(leg['start'], leg['end']) for leg in off.routes[0]['legs']] == list(zip(range(4), range(1, 5)))
            table.selectRow(4)
            assert not get(QPushButton, 'btnSend').isEnabled()
            assert state.mission.execution is None
            fx = dict(
                task='青岛演练',
                route='01',
                target='04',
                reached=['01', '02', '03'],
                pending=['05'],
                radius=None,
            )
            sim.dispatch({'action': 'mission', 'feedback': fx})
            assert off.routes[0]['statuses'] == ['reached'] * 3 + ['target', 'pending']
            check_online_badges(off.routes[0]['statuses'])
            table.selectRow(3)
            check_arrivals((1, 25), (3, 10))
            table.selectRow(1)
            check_arrivals((1, 25), (3, 10))
            sim.dispatch({'action': 'mission', 'feedback': dict(fx, radius=7.5)})
            check_arrivals((1, 25), (3, 7.5))
            table.selectRow(3)
            click('btnApply')
            get(QLineEdit, 'editTaskRadius').setText('0')
            click('btnAppendBottom')
            check_arrivals((1, 25))
            click('btnApply')
            get(QLineEdit, 'editTaskRadius').clear()
            click('btnAppendBottom')
            check_arrivals((1, 25), (3, 7.5))
            sim.dispatch({'action': 'mission', 'feedback': dict(fx, radius=0)})
            check_arrivals((1, 25))
            sim.dispatch({'action': 'mission', 'feedback': fx})
            check_arrivals((1, 25), (3, 10))
            table.selectRow(2)
            assert off.selected == 2 and off.routes[0]['statuses'][3] == 'target'
            table.selectRow(4)
            track = [
                (-113, 92),
                (-111, 72),
                (-106, 56),
                (-102, 47),
                (-98, 42),
                (-90, 38),
                (-81, 36),
                (-63, 34),
                (-51, 30),
                (-37, 27),
                (-34, 31),
                (-39, 40),
                (-45, 48),
            ]

            def sample(pt, **extra):
                x, y = gps(*pt)
                device.telemetry.send(dict(longitude=x, latitude=y, **extra))

            sample(track[0], heading=316)
            state.mission.start(state.mission.position, state.mission.fix_source)
            sample(track[1])
            device.telemetry.send({'fix_valid': '无效'})
            sample(track[1], fix_valid='有效', heading=316)
            for point in track[2:]:
                sample(point)
            assert len(state.mission.navigation()['segments']) == 2
            mode = {'mode': {'current': '水下'}}
            device.telemetry.send(mode)
            wait_for(lambda: get(QWidget, 'cameraPanel').isHidden(), '水下扩大地图')
            QTest.qWait(300)
            if not live:
                off.center = gps(-54, 60)
                off.zoom = HOME_LONGITUDE_SPAN / (.16 / 135)
                off.update()
                QTest.qWait(150)
                grab(w, dest, 'third-offline-execution')
            else:
                wait_for(
                    lambda: js(
                        "document.querySelectorAll('.waypoint').length===5 && !!document.querySelector('.boat-arrow')"
                    ),
                    '五点与艇首',
                    15,
                )
                target_circle = """measuredMap.getAllOverlays('circle').find(c => c.getCenter().distance(
                    measuredMap.getAllOverlays('marker').find(m=>m.getContent()?.dataset?.state==='target').getPosition()) < .2)"""
                js(f"(measuredMap.setZoomAndCenter(18, {target_circle}.getCenter(), true), true)")
                QTest.qWait(1800)
                projection = """(()=>({center:measuredMap.getCenter().toArray(),zoom:measuredMap.getZoom(),
                    mark:document.querySelector('.waypoint.selected').dataset.pointIndex,
                    target:document.querySelector('[data-state=target]').dataset.pointIndex,
                    r:""" + target_circle + ".getRadius()}))()"
                before = js(projection)
                assert before['mark'] == '4' and before['target'] == '3' and before['r'] == 10
                centers = js(
                    """(()=>{const dot=document.querySelector('.waypoint.selected');
                  const center=e=>{const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]};
                  return [dot,...dot.querySelectorAll('i,b,em')].map(center);})()"""
                )
                assert all(max(abs(x - y) for x, y in zip(centers[0], pt)) < 1 for pt in centers), centers
                grab(w, dest, 'third-satellite')
                grab(vp, dest, 'third-seven-marks')
                click('btnMapStandard')
                wait_for(
                    lambda: online.base == 'standard'
                    and not js('measuredMap.getLayers().some(l=>l instanceof AMap.TileLayer.Satellite)'),
                    '标准底图',
                )
                QTest.qWait(1600)
                assert js(projection) == before
                check_online_badges(off.routes[0]['statuses'])
                assert js("getComputedStyle(document.querySelector('.leg-distance')).color") == 'rgb(24, 54, 78)'
                grab(w, dest, 'third-standard')
                grab(vp, dest, 'third-standard-map')
                click('btnAppend')
                get(QLineEdit, 'editDepth').setText('4.5')
                click('btnMapSatellite')
                QTest.qWait(1000)
                assert js(projection) == before
                assert (
                    get(QLineEdit, 'editDepth').text() == '4.5'
                    and not get(QLineEdit, 'editDepth').isReadOnly()
                )
                assert js(
                    "measuredMap.getAllOverlays('polyline').some(l=>l.getOptions().strokeColor.toLowerCase()==='#51dee4')"
                )
                # Drag the Qt WebEngine surface so the SDK requests a different set of tiles.
                target = w.windowHandle()
                start = online.view.mapTo(w, online.view.rect().center())
                delta = QPoint(80, 25)
                QTest.mousePress(target, Qt.MouseButton.LeftButton, pos=start)
                for step in (0.25, 0.5, 1.0):
                    QTest.mouseMove(target, start + delta * step)
                    QTest.qWait(50)
                QTest.mouseRelease(target, Qt.MouseButton.LeftButton, pos=start + delta)
                wait_for(lambda: js(projection)['center'] != before['center'], '卫星底图平移')
                after_drag = js(projection)
                assert after_drag == dict(before, center=after_drag['center'])
                click('btnZoomOut')
                wait_for(lambda: js('measuredMap.getZoom()') < after_drag['zoom'], '卫星底图缩放')
                assert js('measuredMap.getLayers()[0] instanceof AMap.TileLayer.Satellite')
                after_zoom = js(projection)
                # A late notification for the previous selection cannot change the toolbar or the layer.
                online.bridge.baseChanged('standard', '')
                assert online.base == online.active_base == 'satellite'
                js("(measuredMap.getLayers()[0].emit('tileerror',{}), measuredMap.emit('error',{}),true)")
                wait_for(lambda: '已保留当前底图' in status.toolTip(), '卫星图块故障提示')
                assert online.active_base == 'satellite' and get(QPushButton, 'btnMapSatellite').isChecked()
                assert js('measuredMap.getLayers()[0] instanceof AMap.TileLayer.Satellite')
                assert js(projection) == after_zoom and table.rowCount() == 5
                assert get(QLineEdit, 'editDepth').text() == '4.5'
                assert js("typeof measuredMap.getLayers()[0].reload === 'function'")
                click('btnMapSatellite')
                assert js(projection) == after_zoom and online.base == 'satellite'
                print(
                    'Real AMap satellite/standard/satellite: same center, zoom, selected white ring, target, radius, draft',
                    before,
                    flush=True,
                )
            sim.dispatch(
                {
                    'action': 'mission',
                    'feedback': dict(
                        fx, target='05', reached=['01', '02', '03', '04'], pending=[], radius=25
                    ),
                }
            )
            assert off.routes[0]['statuses'][4] == 'target'
            check_arrivals((1, 25), (3, 10), (4, 25))
            sim.dispatch({'action': 'mission', 'feedback': dict(fx, target=None, pending=[],
                reached=['01', '02', '03', '04', '05'])})
            assert off.routes[0]['statuses'] == ['reached'] * 5
            check_online_badges(['reached'] * 5)
            sim.dispatch({'action': 'mission', 'feedback': {'clear': True}})
            check_online_badges(['plan'] * 5)
            assert not any(off.routes[0]['statuses'])
            check_arrivals((1, 25), (3, 10))
            # 同址往返：起点先完成，终点可能未回报、待到达、执行中或已完成。
            table.selectRow(4)
            click('btnApply')
            lon, lat = gps(*CORNERS[0])
            get(QLineEdit, 'editLongitude').setText(str(lon))
            get(QLineEdit, 'editLatitude').setText(str(lat))
            click('btnAppendBottom')
            table.selectRow(0)
            for target, reached, pending, expected in (
                (None, ['01'], [], 'plan'),
                (None, ['01'], ['05'], 'pending'),
                ('05', ['01'], [], 'target'),
                (None, ['01', '05'], [], 'reached'),
            ):
                report = dict(fx, target=target, reached=reached, pending=pending)
                sim.dispatch({'action': 'mission', 'feedback': report})
                endpoint, = (m for m in off.routes[0]['markers'] if m['role'] == 'both')
                assert endpoint['rows'] == [0, 4] and (endpoint['state'] or 'plan') == expected
                check_online_badges([expected, 'plan', 'plan', 'plan'])
            print(
                'PASS mission execution, radius priority, waypoint symbols, coincident endpoints, gap and feedback reset',
                flush=True,
            )
        finally:
            online._drop_view()
            w.close()
            w.deleteLater()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def check_trend_clock():
    state = ConsoleState()
    device = SimulatedTuningDevice(state, state=state)
    sim = Simulator(state, device)
    state.publish_overview({'pitch': -2}, '模拟')  # Cached before the screen opens.
    with patch('hmi.ui.components.trend_board.monotonic', return_value=100) as clock:
        board = TrendBoard(state, None)
        data = board.data

        def check(expected):
            board.refresh()
            assert data.now() == expected, (data.now(), expected)
            assert {c.view_time for c in board.cards} == {expected}
            assert board.clock.text() == f'累计时间  t = {int(expected)} s'

        check(0)
        assert list(data.samples['pitch']) == [(0, -2)]
        clock.return_value = 100.5
        device.telemetry.send({'depth': 0})
        check(0)
        clock.return_value += 1
        device.telemetry.send({}, repeat=['depth'])
        assert list(data.samples['depth']) == [(0, 0), (1, 0)]
        check(1)
        lengths = {k: len(v) for k, v in data.samples.items()}
        clock.return_value += 3
        device.telemetry.send({'rpm_front': 3900, 'rpm_rear': 1950, 'pid_thrust': 0})
        state.publish_overview({'pitch': None, 'roll': float('nan'), 'speed': float('inf'), 'heading': False,
                                'fix_valid': '无效', 'longitude': 120, 'latitude': 36}, '模拟')
        data.confirmed('Depth', {'editDepthSetpoint': 8})
        data.confirmed('PropulsorSpeed', {'editPropulsorSpeedPropulsor1': 950})
        assert data.targets['depth'][-1] == (1, 8)
        assert lengths == {k: len(v) for k, v in data.samples.items()}
        check(1)
        clock.return_value += 1
        state.publish_position(*ORIGIN)
        check(1)  # First fix after the outage shares the frozen timestamp.
        clock.return_value += 1
        state.publish_position(*ORIGIN)
        check(2)
        assert list(data.samples['north']) == list(data.samples['east']) == [(1, 0), (2, 0)]
        state.publish_overview({'depth': None, 'fix_valid': '无效'}, '模拟')
        clock.return_value += .5
        device.telemetry.send({'speed': 2})
        check(2)  # All live channels had explicitly become invalid, even for a short gap.

        expected = 2
        for period in (1, 2, 5, 10):
            clock.return_value += .5
            sim.dispatch({'action': 'telemetry', 'values': {'depth': 0}, 'intervalMs': 0})
            check(expected)
            for _ in range(2):
                clock.return_value += period
                sim.dispatch({'action': 'telemetry', 'repeat': ['depth'], 'intervalMs': period * 1000})
                expected += period
                check(expected)
        # The rolling 32-second viewport already moved. A silent minute must not scroll old points away.
        clock.return_value += 60
        check(expected)
        sim.dispatch({'action': 'telemetry', 'repeat': ['depth'], 'intervalMs': 10000})
        check(expected)
        clock.return_value += 10
        sim.dispatch({'action': 'telemetry', 'repeat': ['depth'], 'intervalMs': 10000})
        expected += 10
        check(expected)
        # Wake with a GPS-only frame before the Qt expiry timer had a chance to fire.
        with patch('hmi.application.mission_telemetry.monotonic', side_effect=[500, 520]):
            clock.return_value += 60
            state.publish_position(*ORIGIN)
            clock.return_value += 20
            point = gps(3, 1)
            state.publish_position(*point)
            assert state.position == point and abs(data.samples['north'][-1][1] - 1) < 1e-6
            check(expected)
        # A fresh run of the simulator may overlap real GPS acquisition.
        clock.return_value += .5
        sim.dispatch({'action': 'telemetry', 'values': {'depth': 4}, 'intervalMs': 0})
        check(expected + .5)
    board.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    print('PASS shared acquisition time, zero and repeated samples, GPS, idle axes, outage/resume, all four cycles',
          flush=True)


def check_second(dest):
    state = ConsoleState()
    device = SimulatedTuningDevice(state, state=state)
    w = second.load_window(device, state=state)
    simulator = Simulator(state, device)
    w.resize(2017, 1077)
    w.show()
    QTest.qWait(350)
    board = w.findChild(TrendBoard)
    scroll = w.findChild(QScrollArea, 'commandScroll')
    model = board.data

    def get(t, n):
        return w.findChild(t, n)

    def click(n):
        get(QPushButton, n).click()

    def bounds(widget, parent):
        return QRect(widget.mapTo(parent, QPoint()), widget.size())

    def visible_curves():
        view = board.scroll.viewport()
        return [card.key for card in board.cards if view.rect().contains(bounds(card, view))]

    def catalogue_settled():
        # Qt queues both the stylesheet breakpoint and the nested layout updates after resize.
        view = scroll.viewport()
        return (scroll.horizontalScrollBar().maximum() == scroll.verticalScrollBar().maximum() == 0
                and scroll.widget().width() == view.width()
                and all(bounds(servo_fields[i], view).x() == bounds(get(QLineEdit, f'editBuoyancyParam{i+1}'), view).x()
                        for i in (0, 1)))

    def check_catalogue():
        view = scroll.viewport()
        catalogue = get(QWidget, 'combinedGroup')
        selector = get(QWidget, 'controllerSelectorGroup')
        assert scroll.verticalScrollBar().maximum() == scroll.horizontalScrollBar().maximum() == 0, (
            w.size(), view.size(), scroll.verticalScrollBar().maximum(), scroll.horizontalScrollBar().maximum(),
            catalogue.minimumSizeHint(), get(QWidget, 'controllerGroup').sizeHint())
        assert not scroll.verticalScrollBar().isVisible()
        assert bounds(catalogue, w).left() == bounds(selector, w).left()
        assert bounds(catalogue, w).right() == bounds(selector, w).right()
        for kind in (QPushButton, QLabel, QLineEdit, QComboBox):
            for item in catalogue.findChildren(kind):
                if item.isVisible():
                    assert view.rect().contains(bounds(item, view)), (w.size(), item.objectName())
        for suffix in ('Send', 'Set', 'Query'):
            buttons = [get(QPushButton, f'btn{key}{suffix}') for key in second.PARAMETER_GROUPS if key != 'Controller']
            assert len({(b.x(), b.width()) for b in buttons}) == 1
        grid = get(QGridLayout, 'servoGrid')
        for i, field in enumerate(servo_fields):
            label = get(QLabel, f'labelServoAnglesServo{i+1}')
            row, col = i // 2, i % 2
            assert grid.itemAtPosition(row, 2 * col).widget() is label
            assert grid.itemAtPosition(row, 2 * col + 1).widget() is field
            reference = get(QLineEdit, f'editBuoyancyParam{col+1}')
            assert bounds(field, view).x() == bounds(reference, view).x(), (
                w.size(), i, bounds(field, view), bounds(reference, view))
            assert bounds(field, view).center().y() == bounds(label, view).center().y()
            assert view.childAt(bounds(field, view).center()) is field
        assert get(QLabel, 'labelServoAnglesServo9').text() == '左辅助翼'
        assert get(QLabel, 'labelServoAnglesServo10').text() == '右辅助翼'

    keys = ['north', 'east', 'depth', 'pitch', 'speed', 'heading', 'roll']
    servo_fields = [get(QLineEdit, f'editServoAnglesServo{i}') for i in range(1, 11)]
    plots_bar = board.scroll.verticalScrollBar()
    pid = board.pid_panel

    def readings():
        return {key: label.text() for key, label in pid.readouts.items()}

    try:
        assert [card.key for card in board.cards] == keys
        assert visible_curves() == keys[:5]
        schema = next(g['fields'] for g in simulator.schema['telemetry'] if g['key'] == 'pid_outputs')
        assert [f['label'] for f in schema] == ['Fz 指令', 'My 指令', 'Fx 指令', 'Mz 指令', '推力', '舵角',
                                                '扰动估计', '中性点比例', '最大推力', '最大舵角']
        assert [f['unit'] for f in schema] == ['', '', '', '', 'N', 'deg', '', '', '', 'deg']
        assert list(readings()) == [f['key'] for f in schema] and set(readings().values()) == {'—'}
        update = {'pid_thrust': 0, 'pid_rudder_angle': -4.5}
        assert not simulator.dispatch({'action': 'telemetry', 'values': update})['errors']
        assert readings() == {key: str(update.get(key, '—')) for key in pid.readouts}
        sample = {f['key']: f['example'] for f in schema}
        assert not simulator.dispatch({'action': 'telemetry', 'values': sample})['errors']
        assert readings() == {key: f'{value:g}' for key, value in sample.items()}
        check_catalogue()
        assert all(not x for x in model.samples.values())
        assert all(not x for x in model.targets.values())
        click('btnDepthSet')
        get(QLineEdit, 'editDepthSetpoint').setText('12')
        click('btnDepthSet')
        click('btnDepthSend')
        assert not model.targets['depth']
        click('btnPrepareCommand')
        click('btnDepthSend')
        wait_for(lambda: model.targets['depth'], 'confirmed depth')
        wait_for(lambda: model.samples['depth'], 'measured depth')
        assert model.targets['depth'][-1][1] == 12
        device.telemetry.send({'depth': 9.5, 'target_depth': 13.5})
        click('btnDepthQuery')
        wait_for(lambda: get(QLineEdit, 'editDepthSetpoint').text() in ('13.5', '13.50'), 'query onboard target')
        click('btnServoAnglesSet')
        angles = [3, -3, 0, 0, 6, -6, 4, -4, 12, -7]
        for field, angle in zip(servo_fields, angles):
            field.setText(str(angle))
        click('btnServoAnglesSet')
        click('btnPrepareCommand')
        click('btnServoAnglesSend')
        wait_for(lambda: all(key in state.parts for key in ('servo_9', 'servo_10')), '两片辅助翼模拟遥测')
        assert [state.parts[key][0] for key in ('servo_9', 'servo_10')] == [12, -7]
        device.telemetry.send({'servo_10': -5, 'target_servo_8': -8})
        click('btnServoAnglesQuery')
        wait_for(lambda: servo_fields[-1].text() and float(servo_fields[-1].text()) == -8, '独立查询右辅助翼')
        assert [float(f.text()) for f in servo_fields] == angles[:-1] + [-8]
        assert get(QWidget, 'controllerGroup').isHidden()
        for token in ('Function', 'Page'):
            get(QComboBox, 'comboController' + token).setCurrentIndex(0)
        QTest.qWait(80)
        ctl = get(QWidget, 'controllerGroup')
        body = get(QWidget, 'controllerBody')
        fold = get(QPushButton, 'btnControllerFold')
        page = get(QComboBox, 'comboControllerPage')
        assert ctl.isVisible() and fold.isChecked() and len(body.findChildren(QLineEdit)) == 13
        assert page.currentText() in get(QLabel, 'controllerContext').text()
        assert scroll.verticalScrollBar().maximum() > 0
        assert visible_curves() == keys[:5]
        click('btnControllerSet')
        for index in range(1, 14):
            get(QLineEdit, f'editControllerParameter{index}').setText(str(index + 0.25))
        expanded_height = ctl.height()
        fold.click()
        QTest.qWait(60)
        assert ctl.isVisible() and body.isHidden() and ctl.height() < expanded_height / 2
        assert fold.isVisible() and fold.text().startswith('展开') and not fold.isChecked()
        grab(ctl, dest, 'controller-collapsed')
        fold.click()
        assert body.isVisible() and fold.text().startswith('收起') and fold.isChecked()
        assert get(QLineEdit, 'editControllerParameter13').text() == '13.25'
        assert not get(QLineEdit, 'editControllerParameter13').isReadOnly()
        click('btnControllerSet')
        wait_for(
            lambda: get(QLineEdit, 'editControllerParameter1').isReadOnly(), 'controller acknowledgement'
        )
        get(QComboBox, 'comboControllerPage').setCurrentIndex(1)
        get(QComboBox, 'comboControllerPage').setCurrentIndex(0)
        click('btnControllerQuery')
        wait_for(
            lambda: get(QLineEdit, 'editControllerParameter13').text() == '13.25',
            'controller per-page query',
        )
        grab(ctl, dest, 'controller-expanded')
        assert readings() == {key: f'{value:g}' for key, value in sample.items()}
        click('btnControllerPanel')
        assert body.isHidden() and fold.isVisible()
        page.setCurrentIndex(1)
        assert body.isVisible() and page.currentText() in get(QLabel, 'controllerContext').text()
        fold.click()
        # Send actual frames at a deterministic 1 Hz, including one combined fix + overview per second.
        start = model.now()
        wall_start = monotonic()
        with patch('hmi.ui.components.trend_board.monotonic') as clock:
            for i in range(67):
                clock.return_value = wall_start + i
                e = -110 + 1.4 * i
                n = 80 - 38 * sin(i / 34)
                lon, lat = gps(e, n)
                device.telemetry.send(
                    dict(
                        depth=7 + 4 / (1 + 2.71 ** (-(i - 28) / 8)) + 0.3 * sin(i / 4),
                        pitch=1.7 * sin(i / 8),
                        speed=1.1 + 0.5 / (1 + 2.71 ** (-(i - 40) / 3)) + 0.05 * sin(i / 4),
                        heading=120 + 7 * sin(i / 10), roll=2.4 * sin(i / 7),
                        longitude=lon, latitude=lat,
                    ), period_s=0 if i == 0 else 1,
                )
                if i in (0, 39):
                    for group, field, val in [
                        ('Depth', 'editDepthSetpoint', 8 if not i else 11),
                        ('Speed', 'editSpeedLongitudinal', 1.1 if not i else 1.6),
                        ('Heading', 'editHeadingSetpoint', 120 if not i else 125),
                    ]:
                        model.confirmed(group, {field: val})
        board.refresh()
        QTest.qWait(100)
        assert all(model.samples[key] for key in keys)
        assert set(model.targets) == {'depth', 'speed', 'heading'}
        assert abs(model.now() - (start + 66)) < 1e-6
        assert {model.samples[key][-1][0] for key in keys} == {model.now()}
        assert {card.view_time for card in board.cards} == {model.now()}
        for width, height in [(2017, 1077), (1920, 1080), (1600, 930), (1536, 864), (1366, 768)]:
            w.resize(width, height)
            QTest.qWait(200)  # WindowTypography applies on the width breakpoint timer.
            wait_for(catalogue_settled, f'{width}×{height} 组合指令布局', 3)
            check_catalogue()
            assert w.centralWidget().verticalScrollBar().maximum() == 0
            assert board.scroll.horizontalScrollBar().maximum() == 0
            assert visible_curves() == keys[:5] and plots_bar.maximum() > 0
            view = board.scroll.viewport()
            assert all(c.width() == view.width() for c in board.cards)
            assert bounds(board.cards[4], view).bottom() == view.rect().bottom()
            pointer = view.rect().center()
            wheel = QWheelEvent(QPointF(pointer), QPointF(view.mapToGlobal(pointer)), QPoint(), QPoint(0, -120),
                                Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
            QApplication.sendEvent(view, wheel)
            assert plots_bar.value() > 0
            plots_bar.setValue(board.cards[-5].y())
            assert visible_curves() == keys[-5:] and scroll.verticalScrollBar().value() == 0
            if dest and width == 1600:
                grab(w, dest, 'second-trends-scrolled')
            plots_bar.setValue(plots_bar.maximum())
            assert view.rect().contains(bounds(pid, view)) and bounds(pid, view).bottom() == view.rect().bottom()
            assert scroll.verticalScrollBar().value() == 0
            for index, field in enumerate(schema):
                cell = pid.layout().itemAtPosition(index // 3, index % 3).widget()
                assert cell.accessibleName() == field['label']
                assert [label.text() for label in cell.findChildren(QLabel)] == [
                    field['label'], f"{sample[field['key']]:g}", field['unit']]
                assert all(view.rect().contains(bounds(label, view)) for label in cell.findChildren(QLabel))
            if dest and width == 1600:
                preview = view.rect()
                preview.setTop(bounds(board.cards[-1], view).top())
                assert view.grab(preview).save(str(dest / 'second-target-and-pid.png'))
            plots_bar.setValue(0)
            if dest and width == 1600:
                grab(w, dest, 'second-five-visible')
                box = bounds(get(QWidget, 'combinedGroup'), w)
                box.setTop(bounds(get(QLabel, 'lblCommandActuators'), w).top())
                assert w.grab(box).save(str(dest / 'second-ten-servos.png'))
        assert model.now() > 60
        print('PASS ten servos including independent auxiliary-wing feedback, aligned catalogue, controller fold, '
              'draft and query, seven curves with five per viewport, ten live PID outputs at five sizes', flush=True)
    finally:
        w.close()
        w.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--online', action='store_true')
    parser.add_argument('--capture-dir', type=Path)
    parser.add_argument('--screen', choices=('second', 'third', 'both'), default='both')
    opt = parser.parse_args()
    app = QApplication([])
    if opt.screen != 'third':
        check_trend_clock()
        check_second(opt.capture_dir)
    if opt.screen != 'second':
        check_map(opt.online, opt.capture_dir)
