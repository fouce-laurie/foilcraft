"""Regression checks for a stalled basemap and the Windows combo popup."""
import os
from pathlib import Path
import unittest
from unittest.mock import Mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import QCoreApplication, QEvent, qInstallMessageHandler
from PySide6.QtGui import QFontInfo
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QComboBox, QStackedWidget, QWidget

from hmi.ui.components.online_map import LOAD_TIMEOUT_MS, SATELLITE_RETRY_MS, MapBridge, OnlineMap
from hmi.ui.theme import typography


class MapLoadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.viewport = QStackedWidget()
        self.offline = QWidget()
        self.viewport.addWidget(self.offline)
        self.view = QWidget()
        self.page = Mock()
        self.view.page = lambda: self.page
        self.viewport.addWidget(self.view)
        self.messages = []
        self.map = OnlineMap(self.viewport, self.offline, self.messages.append, Mock(), Mock(), self.viewport)
        self.map.view = self.view
        self.bridge = self.map.bridge = MapBridge(self.view)
        self.bridge.basemap.connect(self.map._basemap_report)
        self.bridge.ready.connect(self.map._ready)

    def tearDown(self):
        self.viewport.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def test_incomplete_satellite_retries_then_standard_reuses_page_and_draft(self):
        scene = [{'points': [[121.1, 37.0, 'WGS84']]}]
        self.map.set_routes(scene, 'R1', 0)
        self.bridge.baseChanged('satellite', '')
        self.assertEqual(self.map.timer.interval(), SATELLITE_RETRY_MS)
        self.map._load_timeout()
        self.page.runJavaScript.assert_called_once_with('window.consoleMap.retrySatellite(true)')
        self.assertEqual(self.map.timer.interval(), LOAD_TIMEOUT_MS - SATELLITE_RETRY_MS)
        self.map._load_timeout()
        self.assertEqual(self.map.base, 'standard')
        self.assertIs(self.map.view, self.view)
        self.bridge.baseChanged('standard', '')
        self.bridge.baseChanged('satellite', 'stale report')
        self.bridge.mapReady()
        self.assertEqual(self.map.active_base, 'standard')
        self.assertFalse(self.map.timer.isActive())
        self.assertIs(self.viewport.currentWidget(), self.view)
        self.assertIn('已切换标准底图', self.messages[-1])
        self.assertEqual(self.map.routes, (scene, 'R1', 0))
        self.map.set_base('satellite')
        self.bridge.baseChanged('satellite', '')
        self.assertEqual(self.map.active_base, 'satellite')
        self.assertNotIn('已切换标准底图', self.messages[-1])

    def test_ready_after_first_retry_cancels_fallback(self):
        self.bridge.baseChanged('satellite', '')
        self.map._load_timeout()
        self.bridge.mapReady()
        self.assertTrue(self.map.loaded)
        self.assertEqual(self.map.base, 'satellite')
        self.assertFalse(self.map.timer.isActive())

    def test_standard_timeout_goes_offline(self):
        self.bridge.baseChanged('satellite', '')
        self.map.set_base('standard')
        self.bridge.baseChanged('standard', '')
        self.map._load_timeout()
        self.assertIs(self.viewport.currentWidget(), self.offline)
        self.assertIn('标准底图加载超时', self.messages[-1])


class ComboPopupTests(unittest.TestCase):
    def test_popup_keeps_design_pixel_size_at_all_typography_bands(self):
        app = QApplication.instance() or QApplication([])
        typography.register_fonts()
        qss = Path(typography.__file__).with_name('console.qss').read_text(encoding='utf-8')
        combo = QComboBox()
        combo.addItems(['A', 'B'])
        warnings = []
        old = qInstallMessageHandler(lambda _, _ctx, msg: warnings.append(msg))
        try:
            for width in range(1536, 1921, 96):
                with self.subTest(width=width):
                    combo.setStyleSheet(typography.sheet(qss, width))
                    combo.show()
                    expected = round(typography.TEXT_STYLES['input'][1] * typography.design_scale(width))
                    self.assertEqual(QFontInfo(combo.font()).pixelSize(), expected)
                    if app.style().name().lower() == 'windows11':
                        self.assertGreater(combo.font().pointSizeF(), 0)
                    combo.showPopup()
                    self.assertTrue(QTest.qWaitForWindowExposed(combo.view().window(), 2000))
                    combo.hidePopup()
            self.assertFalse(any('QFont::setPointSize' in m for m in warnings), warnings)
        finally:
            qInstallMessageHandler(old)
            combo.close()
