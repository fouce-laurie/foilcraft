"""Canonical names and decoded fields for the overview's vehicle mode report."""

MODES = ("水翼", "水下", "滑翔")


def normalize_mode(report):
    """Return one stable mode or a directed transition between two different modes."""
    if not isinstance(report, dict) or report.get("current") not in MODES:
        raise ValueError("请选择当前模态")
    current, target = report["current"], report.get("target")
    if target is None:
        return {"current": current}
    if target not in MODES or current == target:
        raise ValueError("请选择不同的切换终点")
    return {"current": current, "target": target}
