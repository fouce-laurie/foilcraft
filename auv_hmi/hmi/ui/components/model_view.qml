import QtQuick
import QtQuick3D
import QtQuick3D.AssetUtils

Item {
    id: root
    required property url modelUrl
    required property string configurationJson
    required property string labelFamily
    readonly property var configuration: JSON.parse(configurationJson)
    property var parts: ({})
    property var readings: ({})
    property string loadError: ""
    property bool modelReady: false
    property string bindingStatus: ""
    property real pageScale: 1
    property real distance: 1
    property real fittedDistance: 1
    property bool framed: false
    signal sceneChanged()

    property var selectableNodes: ({})
    property var highlighted: []
    property var hiddenCover: null
    property string selectedPart: ""
    readonly property string selectedLabel: (configuration.selectable || {})[selectedPart] || ""
    readonly property string selectedAngle: {
        for (const [key, motion] of Object.entries(parts)) {
            if (motion.spec.node !== selectedPart) continue;
            const value = readings[motion.spec.feedback || key];
            if (value === undefined || motion.spec.kind !== "rotate" || key === "mast") break;
            const bounds = motion.spec.limits;
            if (bounds && (value < bounds[0] || value > bounds[1])) break;
            return "  ·  " + (key.endsWith("deployment") ? Number(value.toFixed(2)) : value) + "°";
        }
        return "";
    }

    function visitMeshes(node, visit, excluded = []) {
        if (excluded.includes(node)) return;
        if (node.pickable !== undefined) visit(node);
        for (const child of node.children || []) visitMeshes(child, visit, excluded);
    }

    function setSelection(name) {
        for (const surface of highlighted) surface.model.materials = surface.materials;
        if (hiddenCover) {
            hiddenCover.node.visible = hiddenCover.visible;
            hiddenCover = null;
        }
        const surfaces = [];
        const node = selectableNodes[name];
        if (node) {
            visitMeshes(node, model => {
                surfaces.push({model, materials: Array.from(model.materials)});
                model.materials = model.materials.map(() => selectionMaterial);
            }, Object.values(selectableNodes).filter(other => other !== node));
        }
        const cover = selectableNodes[(configuration.inspectionCovers || {})[name]];
        if (node && cover) {
            hiddenCover = {node: cover, visible: cover.visible};
            cover.visible = false;
        }
        highlighted = surfaces;
        selectedPart = node ? name : "";
        root.sceneChanged();
    }

    // Cache node lookups at load time. Only the 2D projections change during orbit and articulation.
    property var calloutNodes: ({})
    function projectCallouts() {
        const result = {};
        if (!modelReady || !framed || view.width <= 0 || view.height <= 0) return result;
        for (const [key, anchor] of Object.entries(calloutNodes)) {
            const pos = view.mapFrom3DScene(anchor.node.mapPositionToScene(anchor.point));
            if (pos.z >= 0 && isFinite(pos.x) && isFinite(pos.y))
                result[key] = [pos.x / view.width, pos.y / view.height];
        }
        return result;
    }
    onWidthChanged: sceneChanged()
    onHeightChanged: sceneChanged()

    function partAt(x, y) {
        const hit = view.pick(x, y).objectHit;
        for (let node = hit; node; node = node.parent) {
            for (const [name, candidate] of Object.entries(selectableNodes)) {
                if (node === candidate) return name;
            }
        }
        return "";
    }

    function inspectView(pitch, yaw) {
        pivot.pitch = pitch;
        pivot.yaw = yaw;
    }

    function undersideView() {
        inspectView(90, 90);
        if (configuration.framing) distance = configuration.framing.distance * 1.25;
    }

    function resetView() {
        inspectView(...(configuration.camera || [0, 0]));
        if (framed) distance = fittedDistance;
    }

    onDistanceChanged: sceneChanged()

    // 旧版加载器添加了资源和场景包装节点。只沿空间节点查找，
    // 核对场景层级、子节点数及初始位置，避免误驱动其他机构。
    function legacyNodes() {
        const result = {};
        const spatial = node => Array.from(node.children || []).filter(c => c.position !== undefined);
        let scene = spatial(asset);
        while (scene.length === 1) scene = spatial(scene[0]);
        for (const [name, [path, xyz, count]] of Object.entries(configuration.glbBindings || {})) {
            let level = scene;
            let node = null;
            for (const [index, width] of path) {
                if (level.length !== width) { node = null; break; }
                node = level[index];
                level = spatial(node);
            }
            if (node && level.length === count && node.position.minus(Qt.vector3d(...xyz)).length() < 1e-5)
                result[name] = node;
        }
        return result;
    }

    function resolveParts() {
        const legacy = typeof asset.query === "function" ? null : legacyNodes();
        const lookup = name => legacy ? legacy[name] : asset.query(name);
        const mapping = {};
        const missing = [];
        for (const [key, spec] of Object.entries(configuration.parts || {})) {
            const node = lookup(spec.node);
            if (!node || node.position === undefined) {
                missing.push(spec.node);
                continue;
            }
            // Qt 值类型的属性可以是活动引用。复制初始值，避免帧与帧之间累加。
            const position = node.position, rotation = node.rotation;
            mapping[key] = {node, spec, origin: Qt.vector3d(position.x, position.y, position.z),
                rotation: Qt.quaternion(rotation.scalar, rotation.x, rotation.y, rotation.z), current: 0, target: 0};
        }
        root.parts = mapping;
        const selectable = {};
        for (const name of Object.keys(configuration.selectable || {})) {
            const node = lookup(name);
            if (node) selectable[name] = node;
            else missing.push(name);
        }
        if (Object.keys(selectable).length) visitMeshes(asset, model => { model.pickable = true; });
        const anchors = {};
        for (const [key, [name, xyz]] of Object.entries(configuration.calloutAnchors || {})) {
            const node = name ? selectable[name] || lookup(name) : asset;
            if (node) anchors[key] = {node, point: Qt.vector3d(...xyz)};
        }
        root.calloutNodes = anchors;
        root.selectableNodes = selectable;
        bindingStatus = missing.length ? "找不到模型节点 · " + missing.join("、") : "";
    }

    function applyReadings() {
        if (!modelReady) return;
        for (const [key, motion] of Object.entries(parts)) {
            const feedback = motion.spec.feedback || key;
            if (!(feedback in readings)) {
                if (feedback === "forward_deployment" || feedback === "aft_deployment") motion.target = motion.current;
                continue;
            }
            const value = readings[feedback];
            const limits = motion.spec.limits;
            if (limits && (value < limits[0] || value > limits[1])) continue;
            motion.target = (value - (motion.spec.zero || 0)) * motion.spec.scale;
            const seat = configuration.seating?.[feedback];
            if (seat && value < seat.blend) {
                const t = Math.max(0, 1 - value / seat.blend);
                motion.target += seat.trim * t * t * (3 - 2 * t);
            }
        }
        motionTimer.start();
    }
    onReadingsChanged: applyReadings()

    function jointRotation(base, axis, angle) {
        const halfAngle = (angle % 360) * Math.PI / 360;
        const vector = axis.times(Math.sin(halfAngle));
        return base.times(Qt.quaternion(Math.cos(halfAngle), vector.x, vector.y, vector.z));
    }

    Timer {
        id: motionTimer
        interval: 16
        repeat: true
        onTriggered: {
            let moving = false;
            for (const motion of Object.values(root.parts)) {
                const delta = motion.target - motion.current;
                if (!delta) continue;
                // Finish before the final quaternion update becomes too small for Qt to apply.
                const minimumStep = motion.spec.kind === "rotate" ? 0.003 : 1e-9;
                motion.current = Math.abs(delta) < Math.max(minimumStep, Math.abs(motion.target) * 0.001)
                    ? motion.target : motion.current + delta * 0.23;
                moving = moving || motion.current !== motion.target;
                const {node, spec, origin, rotation} = motion;
                const axis = Qt.vector3d(...spec.axis).normalized();
                if (spec.kind === "rotate") {
                    const targetRotation = jointRotation(rotation, axis, motion.current);
                    node.rotation = targetRotation;
                    if (motion.current === motion.target) {
                        // Qt Quick 3D can coalesce two nearly identical orientations.
                        // Commit the endpoint in the same frame, including exact zero.
                        const actual = node.rotation;
                        const error = Math.max(Math.abs(actual.scalar - targetRotation.scalar),
                            Math.abs(actual.x - targetRotation.x), Math.abs(actual.y - targetRotation.y),
                            Math.abs(actual.z - targetRotation.z));
                        if (error > 1e-8) {
                            node.rotation = jointRotation(rotation, axis, motion.current + 1);
                            node.rotation = targetRotation;
                        }
                    }
                } else if (spec.kind === "orbit_translation") {
                    // 平行四连杆的下端保持原姿态，只随两根连杆的端点移动。
                    const lever = Qt.vector3d(...spec.lever);
                    const angle = motion.current * Math.PI / 180;
                    const cosine = Math.cos(angle);
                    const delta = lever.times(cosine - 1).plus(axis.crossProduct(lever).times(Math.sin(angle)))
                        .plus(axis.times(axis.dotProduct(lever) * (1 - cosine)));
                    node.position = origin.plus(delta);
                } else {
                    // 轴在部件局部坐标中定义，位置变化应用在父节点坐标中。
                    const world = node.mapDirectionToScene(axis);
                    const parentAxis = node.parent && node.parent.mapDirectionFromScene
                        ? node.parent.mapDirectionFromScene(world) : world;
                    node.position = origin.plus(parentAxis.normalized().times(motion.current));
                }
            }
            root.sceneChanged();
            if (!moving) stop();
        }
    }

    function frameAsset() {
        if (framed || asset.status !== RuntimeLoader.Success) return;
        // 实际 CAD 装配可提供已核对的取景参数。其他模型继续使用渲染器的包围盒。
        const framing = configuration.framing;
        if (framing) {
            pivot.position = Qt.vector3d(...framing.center);
            fittedDistance = framing.distance;
            distance = fittedDistance;
            framed = true;
            return;
        }
        const min = asset.bounds.minimum, max = asset.bounds.maximum;
        if (!min || !max) return;
        const span = max.minus(min).length();
        if (span <= 0 || !isFinite(span)) return;
        framed = true;
        pivot.position = min.plus(max).times(0.5);
        fittedDistance = span * 1.62;
        distance = fittedDistance;
    }

    PrincipledMaterial {
        id: selectionMaterial
        baseColor: "#34d8ed"
        roughness: 0.65
    }

    View3D {
        id: view
        anchors.fill: parent
        camera: camera
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Transparent
            antialiasingMode: SceneEnvironment.MSAA
        }

        Node {
            id: pivot
            eulerRotation: Qt.vector3d(pitch, yaw, 0)
            property real pitch: (root.configuration.camera || [0, 0])[0]
            property real yaw: (root.configuration.camera || [0, 0])[1]
            onPitchChanged: root.sceneChanged()
            onYawChanged: root.sceneChanged()
            PerspectiveCamera {
                id: camera
                readonly property real referenceAspect: root.configuration.framing ? root.configuration.framing.aspect : 1
                readonly property real aspectFit: Math.max(1, referenceAspect * view.height / Math.max(1, view.width))
                readonly property real calibratedFov: root.configuration.framing?.verticalFov || 0
                // Widen the lens in narrow views, keeping the calibrated perspective center fixed.
                fieldOfView: calibratedFov ? 2 * Math.atan(Math.tan(calibratedFov * Math.PI / 360) * aspectFit) * 180 / Math.PI : 60
                z: calibratedFov ? root.distance : root.distance * aspectFit
                clipNear: Math.max(0.000001, z / 1000)
                clipFar: Math.max(1, z * 16)
            }
            DirectionalLight { eulerRotation.x: -26; eulerRotation.y: -32; brightness: 1.35 }
        }
        DirectionalLight {
            eulerRotation.x: 18
            eulerRotation.y: 145
            color: "#88cfff"
            brightness: 0.85
            ambientColor: "#646d7c"
        }
        RuntimeLoader {
            id: asset
            source: root.modelUrl
            onBoundsChanged: root.frameAsset()
            onStatusChanged: {
                if (status === RuntimeLoader.Success) {
                    root.resolveParts();
                    root.modelReady = true;
                    root.applyReadings();
                    root.frameAsset();
                } else if (status === RuntimeLoader.Error) {
                    root.loadError = errorString;
                }
            }
        }
        TapHandler {
            gesturePolicy: TapHandler.DragThreshold
            onTapped: eventPoint => root.setSelection(root.partAt(eventPoint.position.x, eventPoint.position.y))
        }
        WheelHandler {
            onWheel: event => { root.distance *= event.angleDelta.y > 0 ? 0.9 : 1.11; }
        }
        DragHandler {
            target: null
            property real startingYaw: 0
            property real startingPitch: 0
            onActiveChanged: {
                if (active) {
                    startingYaw = pivot.yaw;
                    startingPitch = pivot.pitch;
                }
            }
            onTranslationChanged: {
                if (!active) return;
                pivot.yaw = startingYaw + activeTranslation.x * 0.15;
                pivot.pitch = startingPitch + activeTranslation.y * 0.15;
            }
        }
    }
    Rectangle {
        objectName: "partSelectionCaption"
        visible: root.selectedPart !== ""
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: root.pageScale
        width: Math.min(parent.width - 6 * root.pageScale, selectionCaption.implicitWidth + 20 * root.pageScale)
        height: Math.min(selectionCaption.implicitHeight + 4 * root.pageScale, parent.height * .09 - 2 * root.pageScale)
        color: "#ed08172b"
        border.color: "#368eac"
        Text {
            id: selectionCaption
            anchors.fill: parent
            anchors.leftMargin: 5 * root.pageScale
            anchors.rightMargin: 5 * root.pageScale
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
            color: "#e4f2ff"
            font.family: root.labelFamily
            font.pixelSize: Math.max(1, Math.round(14 * root.pageScale))
            text: root.selectedLabel + root.selectedAngle
        }
    }
}
