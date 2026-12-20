from functools import lru_cache
from pathlib import Path

from PySide6.QtGui import QIcon

_THU_MUC_GUI = Path(__file__).resolve().parent
_TEP_QSS = _THU_MUC_GUI / "theme.qss"
_THU_MUC_ASSETS = (_THU_MUC_GUI / "assets").as_posix()
_TEP_ICON_ICO = _THU_MUC_GUI / "assets" / "app_icon.ico"
_TEP_ICON_SVG = _THU_MUC_GUI / "assets" / "app_icon.svg"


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
