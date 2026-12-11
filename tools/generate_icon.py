from __future__ import annotations

import sys
from pathlib import Path

from PySide6 import QtCore, QtGui

RAPIDPY_ROOT = Path(__file__).resolve().parents[2]
if str(RAPIDPY_ROOT) not in sys.path:
    sys.path.insert(0, str(RAPIDPY_ROOT))

from rapidpy_common.app_icon import TileStyle, generate_icon_files, generate_icns, run_icon_cli

TILE = TileStyle(start_color="#6b1220", end_color="#430914")
FILL_RATIO = 0.78
SMALL_FILL_RATIO = 0.83


def draw_glyph(painter: QtGui.QPainter, size: float, stroke_scale: float) -> None:
    title_font = QtGui.QFont("Avenir Next", 136)
    title_font.setBold(True)
    title_font.setLetterSpacing(QtGui.QFont.SpacingType.PercentageSpacing, 104)
    painter.setFont(title_font)
    painter.setPen(QtGui.QColor("#f4ede0"))
    painter.drawText(
        QtCore.QRectF(0, 102, size, 134),
        QtCore.Qt.AlignmentFlag.AlignHCenter | QtCore.Qt.AlignmentFlag.AlignVCenter,
        "Z",
    )

    tray_rect = QtCore.QRectF(172, 248, 680, 624)
    painter.setPen(QtCore.Qt.PenStyle.NoPen)
    painter.setBrush(QtGui.QColor("#050505"))
    painter.drawRoundedRect(tray_rect, 78, 78)

    border = 30.0 * min(1.18, 0.85 + 0.15 * stroke_scale)
    inner_rect = tray_rect.adjusted(border, border, -border, -border)
    plate_gradient = QtGui.QLinearGradient(inner_rect.topLeft(), inner_rect.bottomRight())
    plate_gradient.setColorAt(0.0, QtGui.QColor("#fbf5ea"))
    plate_gradient.setColorAt(1.0, QtGui.QColor("#e7ddd0"))
    painter.setBrush(plate_gradient)
    painter.drawRoundedRect(inner_rect, 50, 50)

    painter.setBrush(QtGui.QColor("#050505"))
    notch_rects = (
        QtCore.QRectF(inner_rect.center().x() - 126, inner_rect.top() - 10, 252, 20),
        QtCore.QRectF(inner_rect.center().x() - 126, inner_rect.bottom() - 10, 252, 20),
        QtCore.QRectF(inner_rect.left() - 10, inner_rect.center().y() - 86, 20, 172),
        QtCore.QRectF(inner_rect.right() - 10, inner_rect.center().y() - 86, 20, 172),
    )
    for rect in notch_rects:
        painter.drawRoundedRect(rect, 10, 10)

    top_y = inner_rect.top() + inner_rect.height() * 0.23
    mid_y = inner_rect.top() + inner_rect.height() * 0.50
    bottom_y = inner_rect.top() + inner_rect.height() * 0.77
    left_x = inner_rect.left() + inner_rect.width() * 0.23
    center_x = inner_rect.left() + inner_rect.width() * 0.50
    right_x = inner_rect.left() + inner_rect.width() * 0.77
    mid_left_x = inner_rect.left() + inner_rect.width() * 0.30
    mid_right_x = inner_rect.left() + inner_rect.width() * 0.70

    cup_positions = [
        (left_x, top_y),
        (center_x, top_y),
        (right_x, top_y),
        (mid_left_x, mid_y),
        (center_x, mid_y),
        (mid_right_x, mid_y),
        (left_x, bottom_y),
        (center_x, bottom_y),
        (right_x, bottom_y),
    ]
    cup_radius = 36.0 * min(1.18, 0.88 + 0.12 * stroke_scale)
    for index, (x_pos, y_pos) in enumerate(cup_positions):
        if index == 4:
            painter.setBrush(QtGui.QColor("#6a4b35"))
            painter.drawEllipse(QtCore.QPointF(x_pos, y_pos), cup_radius + 7, cup_radius + 7)
            painter.setBrush(QtGui.QColor("#221914"))
            painter.drawEllipse(QtCore.QPointF(x_pos, y_pos), cup_radius - 5, cup_radius - 5)
            continue

        painter.setBrush(QtGui.QColor("#2c2c2f"))
        painter.drawEllipse(QtCore.QPointF(x_pos, y_pos), cup_radius, cup_radius)
        painter.setBrush(QtGui.QColor("#6b6b70"))
        painter.drawEllipse(QtCore.QPointF(x_pos - 9, y_pos - 9), 11, 11)

    target_x, target_y = cup_positions[4]
    painter.setPen(QtGui.QPen(QtGui.QColor("#ffb14d"), 19.0 * stroke_scale))
    painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
    painter.drawEllipse(QtCore.QPointF(target_x, target_y), 57, 57)


def draw_icon(output_png: Path, output_ico: Path) -> None:
    generate_icon_files(
        output_png=output_png,
        output_ico=output_ico,
        tile=TILE,
        glyph_drawer=draw_glyph,
        fill_ratio=FILL_RATIO,
        small_fill_ratio=SMALL_FILL_RATIO,
        optical_strength=0.0,
        optical_offset=(0.0, 0.008),
    )


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    return run_icon_cli(
        output_png=root / "assets" / "updown_control_icon.png",
        output_ico=root / "assets" / "updown_control_icon.ico",
        output_icns=root / "assets" / "updown_control_icon.icns",
        iconset_name="updown_control",
        tile=TILE,
        glyph_drawer=draw_glyph,
        fill_ratio=FILL_RATIO,
        small_fill_ratio=SMALL_FILL_RATIO,
        optical_strength=0.0,
        optical_offset=(0.0, 0.008),
    )


if __name__ == "__main__":
    raise SystemExit(main())
