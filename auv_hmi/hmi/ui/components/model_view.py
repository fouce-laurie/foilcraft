"""将可选 GLB 场景放进现有的第一屏控件位置。"""

import json
import os
import struct
from math import isfinite
from pathlib import Path

from PySide6.QtCore import QTimer, Qt, QUrl, qVersion
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QGraphicsOpacityEffect, QMenu, QSizePolicy, QStackedLayout, QWidget

from hmi.ui.components.console_chrome import ASSETS
from hmi.ui.theme.typography import FAMILIES


_quick3d_dll_directory = None


def _prepare_quick3d():
    """Windows 的 QML 插件会按需加载 PySide6 同目录的 Qt DLL。"""
    global _quick3d_dll_directory
    if os.name == "nt" and _quick3d_dll_directory is None:
        import PySide6

        # 保留句柄，渲染过程中仍可能加载资产导入器和材质依赖。
        _quick3d_dll_directory = os.add_dll_directory(str(Path(PySide6.__file__).resolve().parent))


def model_config():
    path = ASSETS / "models" / "parts.json"
    if not path.exists():
        return {}, ""
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            raise ValueError("顶层应为对象")
        return config, ""
    except (OSError, ValueError) as error:
        return {}, f"模型节点配置有误 · {error}"


def _glb_bindings(path):
    """Qt 6.11 导入器不保留 objectName，按当前 GLB 场景生成具名节点路径。"""
    with path.open("rb") as stream:
        header = stream.read(20)
        if len(header) != 20 or header[:4] != b"glTF" or header[16:] != b"JSON":
            raise ValueError("无法读取 GLB 场景")
        size = struct.unpack_from("<I", header, 12)[0]
        data = json.loads(stream.read(size))
    roots = data["scenes"][data.get("scene", 0)]["nodes"]
    bindings = {}

    def visit(indices, prefix):
        for index, node_id in enumerate(indices):
            node = data["nodes"][node_id]
            children = node.get("children", [])
            route = prefix + [[index, len(indices)]]
            if node.get("name") and children:
                bindings[node["name"]] = [route, node.get("translation", [0, 0, 0]), len(children)]
            visit(children, route)

    visit(roots, [])
    return bindings


def install_model(layout, fallback, filename, configuration, state, report, overlay=False):
    path = ASSETS / "models" / filename
    if not path.is_file():
        fallback.setToolTip(f"三维模型待导出 · 缺少 {filename}")
        return False
    try:
        _prepare_quick3d()
        from PySide6.QtQuickWidgets import QQuickWidget

        _validate_configuration(configuration)
        if tuple(map(int, qVersion().split(".")[:2])) < (6, 12):
            configuration = {**configuration, "glbBindings": _glb_bindings(path)}
        view = QQuickWidget(fallback.parentWidget())
        view.setClearColor(Qt.GlobalColor.transparent)
        # QML 根节点跟随视图尺寸，布局应由外层面板决定，避免沿用上次放大的尺寸提示。
        view.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        view.setInitialProperties({
            "labelFamily": FAMILIES["cn"],
            "modelUrl": QUrl.fromLocalFile(str(path)),
            "configurationJson": json.dumps(configuration, ensure_ascii=False),
        })
        view.setSource(QUrl.fromLocalFile(str(Path(__file__).with_suffix(".qml"))))
        root = view.rootObject()
        if root is None:
            raise ValueError("；".join(error.description() for error in view.errors()) or "三维组件启动失败")
    except (ImportError, OSError, ValueError) as error:
        if "view" in locals():
            view.deleteLater()
        fallback.setToolTip(str(error))
        report(f"{filename} · {error}")
        return False

    container = QWidget(fallback.parentWidget())
    container.setMinimumSize(fallback.minimumSize())
    container.setMaximumSize(fallback.maximumSize())
    container.setSizePolicy(fallback.sizePolicy())
    layout.replaceWidget(fallback, container)
    stack = QStackedLayout(container)
    stack.setContentsMargins(0, 0, 0, 0)
    stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
    stack.addWidget(view)
    stack.addWidget(fallback)
    stack.setCurrentWidget(fallback)
    if os.name == "nt":
        # 在 Windows 桌面把 Quick 画面和标注合成一层，保留下方全局画布。
        # 完全不透明 (1.0) 会绕过 Qt 的离屏合成路径。
        composite = QGraphicsOpacityEffect(container)
        composite.setOpacity(0.999)
        container.setGraphicsEffect(composite)
    if overlay:
        root.setProperty("pageScale", fallback.page_scale)
        fallback.annotation_scale_changed.connect(lambda _: root.setProperty("pageScale", fallback.page_scale))
        refresh = QTimer(container, singleShot=True, interval=16)

        def refresh_overlay():
            if fallback.model_overlay:
                fallback.set_projected_anchors(root.projectCallouts().toVariant())

        refresh.timeout.connect(refresh_overlay)

        def refresh_scene():
            if not refresh.isActive():
                refresh.start()

        root.sceneChanged.connect(refresh_scene)

        def sync_selection():
            fallback.set_selected_node(root.property("selectedPart"))

        root.selectedPartChanged.connect(sync_selection)
        sync_selection()
    selectable = configuration.get("selectable", {})
    if overlay or selectable:
        reset_view = QAction("还原视角", view)
        if overlay:
            reset_view.setShortcut(QKeySequence("Ctrl+Z"))
            reset_view.setAutoRepeat(False)
            reset_view.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
            view.window().addAction(reset_view)
        reset_view.triggered.connect(lambda _checked=False: root.resetView())
        view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        def show_parts_menu(position):
            menu = QMenu(view)
            menu.addAction("艇底视角", root.undersideView)
            menu.addAction(reset_view)
            if selectable:
                menu.addAction("取消选择", lambda: root.setSelection(""))
                menu.addSeparator()
            for name, label in selectable.items():
                action = menu.addAction(label, lambda name=name: root.setSelection(name))
                action.setCheckable(True)
                action.setChecked(name == root.property("selectedPart"))
            menu.exec(view.mapToGlobal(position))
            menu.deleteLater()

        view.customContextMenuRequested.connect(show_parts_menu)
    parts = configuration.get("parts", {})
    keys = {spec.get("feedback", key) for key, spec in parts.items()}
    limits = {spec.get("feedback", key): spec["limits"]
              for key, spec in parts.items() if "limits" in spec}
    simulation_only = {spec.get("feedback", key) for key, spec in parts.items() if spec.get("simulationOnly")}
    available = {}
    wire = state.wire_device

    def update_parts(*_):
        outside = []
        for part, reading in state.parts.items():
            if part not in keys or (part in simulation_only and reading[1] != "模拟" and wire is None):
                continue
            low, high = limits.get(part, (-float("inf"), float("inf")))
            if low <= reading[0] <= high:
                available[part] = reading
            else:
                outside.append(part)
        displayed = {part: value for part, (value, _) in available.items()}
        preview = getattr(wire, 'deployment_preview', None)
        previewed = False
        for part in ('forward_deployment', 'aft_deployment'):
            if preview is None or part in state.parts or part not in limits:
                continue
            low, high = limits[part]
            if low <= preview <= high:
                displayed[part] = preview
                previewed = True
            else:
                outside.append(part)
        root.setProperty("readings", displayed)
        sources = "、".join(sorted({source for _, source in available.values()}))
        pending = len(keys) - len(available)
        if not keys:
            status = "三维模型已加载 · 待配置活动节点"
        elif pending:
            status = f"三维模型 · {len(available)} 个部件有确认值，{pending} 个部件待确认"
        else:
            status = "三维模型 · 部件位置已确认"
        if sources:
            status += f" · {sources}"
        if previewed:
            status += f' · 收放指令角预览 {preview:g}°'
        if simulation_only.intersection(available):
            status += " · 1–4 路轴线为模拟预览"
        if outside:
            status += " · 部分反馈超出模型校验范围"
        missing = root.property("bindingStatus")
        fallback.setToolTip(missing or status)
        if overlay:
            hint = "拖动旋转 · 滚轮缩放 · Ctrl+Z 还原视角"
            view.setToolTip(f"{fallback.toolTip()}\n{hint}" + (" · 右键选择部件" if selectable else ""))
        else:
            view.setToolTip(fallback.toolTip())
        if overlay:
            report(missing or status)

    def ready():
        if not root.property("modelReady"):
            return
        if overlay:
            fallback.model_overlay = True
            fallback.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            refresh_scene()
        else:
            fallback.hide()
            stack.setCurrentWidget(view)
        update_parts()

    def failed(message):
        view.hide()
        fallback.show()
        if overlay:
            fallback.model_overlay = False
            fallback.set_selected_node("")
            fallback.update()
        fallback.setToolTip(message)
        report(f"{filename} · {message}，显示原参考图")

    root.modelReadyChanged.connect(ready)
    root.loadErrorChanged.connect(lambda: failed(root.property("loadError")))
    view.sceneGraphError.connect(lambda _, message: failed(message))
    state.part_changed.connect(update_parts)
    if wire is not None:
        wire.deployment_preview_changed.connect(update_parts)
    if root.property("loadError"):
        failed(root.property("loadError"))
    else:
        QTimer.singleShot(0, container, ready)
    return True


def _validate_configuration(configuration):
    if not isinstance(configuration, dict) or not isinstance(configuration.get("parts", {}), dict):
        raise ValueError("部件配置应为对象")
    camera = configuration.get("camera", [0, 0])
    if not isinstance(camera, list) or len(camera) != 2 or not all(_finite(value) for value in camera):
        raise ValueError("相机角度应为俯仰和偏航两个数值")
    if "framing" in configuration:
        framing = configuration["framing"]
        if not isinstance(framing, dict):
            raise ValueError("取景配置应为对象")
        center = framing.get("center")
        if not isinstance(center, list) or len(center) != 3 or not all(_finite(value) for value in center):
            raise ValueError("取景中心应为三个坐标")
        if "verticalFov" in framing and not (_finite(framing["verticalFov"]) and 0 < framing["verticalFov"] < 180):
            raise ValueError("垂直视场角应在 0° 和 180° 之间")
        for key in ("distance", "aspect"):
            value = framing.get(key)
            if not _finite(value) or value <= 0:
                raise ValueError("取景距离和宽高比应为正数")
    for part, spec in configuration.get("parts", {}).items():
        if not isinstance(spec, dict) or not isinstance(spec.get("node"), str) or not spec["node"]:
            raise ValueError(f"{part} 缺少节点名称")
        axis = spec.get("axis")
        kind = spec.get("kind")
        if (not isinstance(axis, list) or len(axis) != 3 or not all(_finite(value) for value in axis)
                or not any(axis) or kind not in ("rotate", "translate", "orbit_translation")
                or not _finite(spec.get("scale")) or not _finite(spec.get("zero", 0))):
            raise ValueError(f"{part} 的轴向、运动类型或单位换算无效")
        if not isinstance(spec.get("feedback", part), str) or not spec.get("feedback", part):
            raise ValueError(f"{part} 的反馈名称无效")
        if not isinstance(spec.get("simulationOnly", False), bool):
            raise ValueError(f"{part} 的 simulationOnly 应为布尔值")
        if "limits" in spec:
            limits = spec["limits"]
            if not isinstance(limits, list) or len(limits) != 2 or not all(map(_finite, limits)) or limits[0] >= limits[1]:
                raise ValueError(f"{part} 的角度范围无效")
        if kind == "orbit_translation":
            lever = spec.get("lever")
            if not isinstance(lever, list) or len(lever) != 3 or not all(_finite(value) for value in lever):
                raise ValueError(f"{part} 缺少四连杆的参考臂向量")


def _finite(value):
    return isinstance(value, (int, float)) and isfinite(value)
