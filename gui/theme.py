from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QWidget

_THU_MUC_GUI = Path(__file__).resolve().parent
_TEP_QSS = _THU_MUC_GUI / "theme.qss"
_THU_MUC_ASSETS = (_THU_MUC_GUI / "assets").as_posix()
_TEP_ICON_ICO = _THU_MUC_GUI / "assets" / "app_icon.ico"
_TEP_ICON_SVG = _THU_MUC_GUI / "assets" / "app_icon.svg"

_LY_DO_BAN_PHIM = (
    Qt.FocusReason.TabFocusReason,
    Qt.FocusReason.BacktabFocusReason,
    Qt.FocusReason.ShortcutFocusReason,
)


def _dat_focus_bang_phim(obj, bat):
    gia_tri = "true" if bat else "false"
    if obj.property("focus_bang_phim") == gia_tri:
        return
    obj.setProperty("focus_bang_phim", gia_tri)
    style = obj.style()
    if style is not None:
        style.unpolish(obj)
        style.polish(obj)


class FocusBangPhimFilter(QObject):
    """Chỉ bật viền focus QSS khi focus đến từ bàn phím (Tab/Shift+Tab)."""

    def eventFilter(self, obj, event):
        loai = event.type()
        if loai == QEvent.Type.FocusIn:
            _dat_focus_bang_phim(
                obj,
                event.reason() in _LY_DO_BAN_PHIM,
            )
        elif loai == QEvent.Type.FocusOut:
            _dat_focus_bang_phim(obj, False)
        return False


def cai_focus_bang_phim(goc, bo_loc):
    """Gắn bộ lọc focus-bàn-phím cho mọi widget nhận focus trong cây `goc`."""
    for widget in [goc, *goc.findChildren(QWidget)]:
        if widget.focusPolicy() != Qt.FocusPolicy.NoFocus:
            widget.installEventFilter(bo_loc)


@lru_cache(maxsize=1)
def nap_theme():
    """Đọc giao diện QSS và thay đường dẫn tài nguyên SVG."""
    qss = _TEP_QSS.read_text(encoding="utf-8")
    return qss.replace("@ASSETS@", _THU_MUC_ASSETS)


@lru_cache(maxsize=1)
def nap_icon():
    """Biểu tượng cửa sổ và taskbar của ứng dụng (ưu tiên .ico cho Windows)."""
    if _TEP_ICON_ICO.exists():
        return QIcon(str(_TEP_ICON_ICO))
    return QIcon(str(_TEP_ICON_SVG))
