from PySide6.QtCore import QEasingCurve, QPropertyAnimation
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect


def set_action_highlight(button, highlighted):
    """用 QSS 设置选中色，再用短动画改变高亮按钮外侧的光晕。"""
    button.setProperty("recentAction", highlighted)
    style = button.style()
    # 动态属性改变后，重新应用样式，让 QSS 立即匹配新的按钮状态。
    style.unpolish(button)
    style.polish(button)

    if highlighted:
        glow = QGraphicsDropShadowEffect(button)
        glow.setBlurRadius(17)
        glow.setOffset(0, 0)
        glow.setColor(QColor(76, 206, 252, 0))
        button.setGraphicsEffect(glow)
        # 动画由光晕对象持有。切换按钮时移除旧光晕，旧动画也随之结束。
        animation = QPropertyAnimation(glow, b"color", glow)
        animation.setDuration(280)
        animation.setStartValue(QColor(76, 206, 252, 0))
        animation.setKeyValueAt(0.55, QColor(76, 206, 252, 190))
        # 亮一下后收回到柔和光晕。未选中的按钮保持统一底色。
        animation.setEndValue(QColor(76, 206, 252, 120))
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.start()
    else:
        button.setGraphicsEffect(None)
    button.update()
