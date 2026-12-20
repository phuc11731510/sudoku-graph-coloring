from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
)

from gui.theme import (
    FocusBangPhimFilter,
    cai_focus_bang_phim,
    nap_icon,
    nap_theme,
)


_BIEU_TUONG = {
    "info": "i",
    "success": "✓",
    "warning": "!",
    "error": "×",
}


class ThongBaoDialog(QDialog):
    """Hộp thoại thông báo đồng bộ giao diện QSS."""

    def __init__(
        self,
        parent,
        tieu_de,
        noi_dung,
        chi_tiet="",
        loai="info",
        co_huy=False,
        chu_nut_dong="Đóng",
        chu_nut_huy="Hủy",
    ):
        super().__init__(parent)
        self.setObjectName("messageDialog")
        self.setWindowTitle(tieu_de)
        self.setWindowIcon(nap_icon())
        self.setStyleSheet(nap_theme())
        self.setModal(True)
        self.setWindowFlag(
            Qt.WindowType.WindowContextHelpButtonHint,
            False
        )
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 18)
        layout.setSpacing(16)

        hang = QHBoxLayout()
        hang.setSpacing(14)

        nhan_loai = QLabel(_BIEU_TUONG.get(loai, "i"))
        nhan_loai.setObjectName("dialogBadge")
        nhan_loai.setProperty("loai", loai)
        nhan_loai.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nhan_loai.setFixedSize(46, 46)
        hang.addWidget(nhan_loai, 0, Qt.AlignmentFlag.AlignTop)

        cot_chu = QVBoxLayout()
        cot_chu.setSpacing(6)

        nhan_tieu_de = QLabel(tieu_de)
        nhan_tieu_de.setObjectName("dialogTitle")
        nhan_tieu_de.setWordWrap(True)
        cot_chu.addWidget(nhan_tieu_de)

        nhan_noi_dung = QLabel(noi_dung)
        nhan_noi_dung.setObjectName("dialogText")
        nhan_noi_dung.setWordWrap(True)
        cot_chu.addWidget(nhan_noi_dung)

        if chi_tiet:
            nhan_chi_tiet = QLabel(chi_tiet)
            nhan_chi_tiet.setObjectName("dialogDetail")
            nhan_chi_tiet.setWordWrap(True)
            cot_chu.addWidget(nhan_chi_tiet)

        hang.addLayout(cot_chu, 1)
        layout.addLayout(hang)

        hang_nut = QHBoxLayout()
        hang_nut.setSpacing(8)
        hang_nut.addStretch()
        if co_huy:
            btn_huy = QPushButton(chu_nut_huy)
            btn_huy.setObjectName("dialogButtonSecondary")
            btn_huy.clicked.connect(self.reject)
            hang_nut.addWidget(btn_huy)
        btn_dong = QPushButton(chu_nut_dong)
        btn_dong.setObjectName("dialogButton")
        btn_dong.setDefault(True)
        btn_dong.clicked.connect(self.accept)
        hang_nut.addWidget(btn_dong)
        layout.addLayout(hang_nut)

        self._bo_loc_focus = FocusBangPhimFilter(self)
        cai_focus_bang_phim(self, self._bo_loc_focus)

    @staticmethod
    def xac_nhan(
        parent,
        tieu_de,
        noi_dung,
        chi_tiet="",
        loai="warning",
        chu_nut_dong="Đồng ý",
        chu_nut_huy="Hủy",
    ):
        """Hộp thoại xác nhận hai nút; trả về True nếu người dùng đồng ý."""
        hop_thoai = ThongBaoDialog(
            parent,
            tieu_de,
            noi_dung,
            chi_tiet,
            loai,
            co_huy=True,
            chu_nut_dong=chu_nut_dong,
            chu_nut_huy=chu_nut_huy,
        )
        return (
            hop_thoai.exec() == QDialog.DialogCode.Accepted
        )

    @staticmethod
    def hien(parent, tieu_de, noi_dung, chi_tiet="", loai="info"):
        hop_thoai = ThongBaoDialog(
            parent,
            tieu_de,
            noi_dung,
            chi_tiet,
            loai
        )
        return hop_thoai.exec()

    @staticmethod
    def thong_bao(parent, tieu_de, noi_dung, chi_tiet=""):
        return ThongBaoDialog.hien(
            parent, tieu_de, noi_dung, chi_tiet, "info"
        )

    @staticmethod
    def thanh_cong(parent, tieu_de, noi_dung, chi_tiet=""):
        return ThongBaoDialog.hien(
            parent, tieu_de, noi_dung, chi_tiet, "success"
        )

    @staticmethod
    def canh_bao(parent, tieu_de, noi_dung, chi_tiet=""):
        return ThongBaoDialog.hien(
            parent, tieu_de, noi_dung, chi_tiet, "warning"
        )

    @staticmethod
    def loi(parent, tieu_de, noi_dung, chi_tiet=""):
        return ThongBaoDialog.hien(
            parent, tieu_de, noi_dung, chi_tiet, "error"
        )
