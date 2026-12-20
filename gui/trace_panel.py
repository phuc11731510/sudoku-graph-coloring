"""Thẻ sự kiện và dải nhánh hiện tại nằm ngay dưới bàn cờ."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from gui.solver_trace import FrameView, TraceView, tao_view_ban_dau


MAU_DUONG_DAN_THUONG = "#CBD5E1"
MAU_DUONG_DAN_DOAN = "#F59E0B"
MAU_CHIP_NEN = "#FFFBEB"
MAU_CHIP_NEN_MOI = "#FEF3C7"
MAU_CHIP_VIEN = "#FCD34D"
MAU_CHIP_VIEN_MOI = "#D97706"
MAU_CHIP_CHU_1 = "#78350F"
MAU_CHIP_CHU_2 = "#A16207"
MAU_CHIP_CHU_2_MOI = "#92400E"
MAU_CHU_GOI_Y = "#64748B"


class BranchStrip(QWidget):
    """Dải nhỏ vẽ đường đi hiện tại và các khung đoán đang mở."""

    def __init__(self) -> None:
        super().__init__()
        self._view: TraceView | None = None
        self.setObjectName("branchStrip")
        self.setFixedHeight(42)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

    def cap_nhat(self, view: TraceView) -> None:
        self._view = view
        if view.khung:
            dong = []
            khung_hien = view.khung
            an_bot = max(0, len(khung_hien) - 12)
            if an_bot:
                dong.append(f"… {an_bot} khung trước")
            for kh in khung_hien[an_bot:]:
                loai = "đoán" if kh.la_doan else "bắt buộc"
                if kh.mau != 0:
                    trang_thai = f"thử màu {kh.mau}"
                else:
                    trang_thai = "chờ thử màu khác"
                con = (
                    ", ".join(str(m) for m in kh.con_lai)
                    if kh.con_lai
                    else "—"
                )
                dong.append(
                    f"({kh.hang + 1},{kh.cot + 1}) {trang_thai} · "
                    f"còn {con} · {loai}"
                )
            self.setToolTip("\n".join(dong))
        else:
            self.setToolTip("")
        self.update()

    @staticmethod
    def _ve_dong_chu(
        painter: QPainter,
        rect: QRectF,
        chu: str,
        co_chu: int = 12,
        dam: bool = False,
    ) -> None:
        font = QFont("Segoe UI")
        font.setPixelSize(co_chu)
        if dam:
            font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(QColor(MAU_CHU_GOI_Y))
        painter.drawText(
            rect,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            chu,
        )

    def _ve_thong_bao(self, painter: QPainter, chu: str) -> None:
        self._ve_dong_chu(
            painter,
            QRectF(2, 0, self.width() - 4, self.height()),
            chu,
            12,
            False,
        )

    @staticmethod
    def _chu_cho_khung(khung: FrameView) -> tuple[str, str]:
        dinh_danh = f"({khung.hang + 1},{khung.cot + 1})"
        if khung.mau != 0:
            dong_1 = f"{dinh_danh} · thử {khung.mau}"
            if khung.con_lai:
                dong_2 = "còn " + ", ".join(
                    str(mau) for mau in khung.con_lai
                )
            else:
                dong_2 = "màu cuối"
        else:
            dong_1 = f"{dinh_danh} · chờ thử"
            dong_2 = "còn " + ", ".join(
                str(mau) for mau in khung.con_lai
            )
        return dong_1, dong_2

    def paintEvent(self, event) -> None:  # noqa: N802 (tên Qt)
        view = self._view
        if view is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        if view.che_do_nhanh:
            self._ve_thong_bao(
                painter,
                "Chạy nhanh bằng solve() — không ghi lịch sử từng bước.",
            )
            painter.end()
            return

        if view.loai_su_kien is None:
            self._ve_thong_bao(
                painter,
                "Chưa có bước nào — bấm Step hoặc Auto để bắt đầu.",
            )
            painter.end()
            return

        if not view.la_quay_lui:
            self._ve_thong_bao(
                painter,
                "Tham lam đi một nhánh duy nhất, không có lần đoán đang mở.",
            )
            painter.end()
            return

        khung = view.khung
        if not khung:
            self._ve_thong_bao(painter, "Chưa có nhánh nào đang mở.")
            painter.end()
            return

        # Thanh đường đi: mỗi khung là một đoạn, vàng là đoán, xám là bắt buộc.
        so_khung = len(khung)
        be_rong = max(1.0, self.width() - 4.0)
        buoc = be_rong / max(1, so_khung)
        rong_vach = max(2.0, buoc - 2.0)
        for i, kh in enumerate(khung):
            mau = QColor(
                MAU_DUONG_DAN_DOAN
                if kh.la_doan
                else MAU_DUONG_DAN_THUONG
            )
            if i == so_khung - 1:
                mau = QColor("#D97706" if kh.la_doan else "#64748B")
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(mau)
            painter.drawRoundedRect(
                QRectF(2.0 + i * buoc, 1.0, rong_vach, 6.0),
                2.0,
                2.0,
            )

        # Hàng chip: các khung đoán đang mở, mới nhất ở bên phải.
        cac_doan = [kh for kh in khung if kh.la_doan]
        if not cac_doan:
            self._ve_dong_chu(
                painter,
                QRectF(2, 12, self.width() - 4, self.height() - 12),
                "Hiện không có lần đoán nào đang mở — mọi bước đều bắt buộc.",
                12,
                False,
            )
            painter.end()
            return

        font_1 = QFont("Segoe UI")
        font_1.setPixelSize(11)
        font_1.setWeight(QFont.Weight.DemiBold)
        font_2 = QFont("Segoe UI")
        font_2.setPixelSize(10)
        do_rong_1 = QFontMetrics(font_1)
        do_rong_2 = QFontMetrics(font_2)

        top = 13.0
        cao = max(24.0, self.height() - top)
        x_phai = self.width() - 2.0
        so_an = 0
        for i in range(len(cac_doan) - 1, -1, -1):
            dong_1, dong_2 = self._chu_cho_khung(cac_doan[i])
            rong = max(
                78.0,
                max(
                    do_rong_1.horizontalAdvance(dong_1),
                    do_rong_2.horizontalAdvance(dong_2),
                )
                + 16.0,
            )
            rong = min(rong, 190.0)
            if x_phai - rong < 2.0:
                so_an = i + 1
                break
            x_trai = x_phai - rong
            moi_nhat = i == len(cac_doan) - 1
            painter.setPen(
                QPen(
                    QColor(
                        MAU_CHIP_VIEN_MOI if moi_nhat else MAU_CHIP_VIEN
                    ),
                    1.5 if moi_nhat else 1.0,
                )
            )
            painter.setBrush(
                QColor(MAU_CHIP_NEN_MOI if moi_nhat else MAU_CHIP_NEN)
            )
            painter.drawRoundedRect(
                QRectF(x_trai, top, rong, cao), 7.0, 7.0
            )
            painter.setFont(font_1)
            painter.setPen(QColor(MAU_CHIP_CHU_1))
            painter.drawText(
                QRectF(x_trai + 7, top + 2, rong - 14, 13),
                Qt.AlignmentFlag.AlignLeft
                | Qt.AlignmentFlag.AlignVCenter,
                dong_1,
            )
            painter.setFont(font_2)
            painter.setPen(
                QColor(
                    MAU_CHIP_CHU_2_MOI if moi_nhat else MAU_CHIP_CHU_2
                )
            )
            painter.drawText(
                QRectF(x_trai + 7, top + 14, rong - 14, 12),
                Qt.AlignmentFlag.AlignLeft
                | Qt.AlignmentFlag.AlignVCenter,
                dong_2,
            )
            x_phai = x_trai - 5.0

        if so_an > 0 and x_phai >= 16.0:
            painter.setFont(font_2)
            painter.setPen(QColor(MAU_CHU_GOI_Y))
            painter.drawText(
                QRectF(2, top, x_phai - 2, cao),
                Qt.AlignmentFlag.AlignLeft
                | Qt.AlignmentFlag.AlignVCenter,
                f"+{so_an}",
            )
        painter.end()


class TracePanel(QWidget):
    """Thẻ dòng sự kiện + nhánh hiện tại đặt dưới bàn cờ."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("tracePanel")
        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True,
        )
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.setFixedHeight(166)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        # Hàng đầu: tiêu đề, số bước, nút xem lại bước trước/sau.
        hang_dau = QHBoxLayout()
        hang_dau.setContentsMargins(0, 0, 0, 0)
        hang_dau.setSpacing(6)

        tieu_de = QLabel("DÒNG SỰ KIỆN")
        tieu_de.setObjectName("traceHeading")
        self.nhan_buoc = QLabel("Chưa bắt đầu")
        self.nhan_buoc.setObjectName("traceStep")
        hang_dau.addWidget(tieu_de)
        hang_dau.addWidget(self.nhan_buoc)
        hang_dau.addStretch()

        self.btn_truoc = QPushButton("‹")
        self.btn_truoc.setObjectName("traceNav")
        self.btn_truoc.setFixedSize(26, 24)
        self.btn_truoc.setToolTip("Xem lại bước trước")
        self.btn_truoc.setAccessibleName("Xem lại bước trước")
        self.btn_sau = QPushButton("›")
        self.btn_sau.setObjectName("traceNav")
        self.btn_sau.setFixedSize(26, 24)
        self.btn_sau.setToolTip("Xem bước sau")
        self.btn_sau.setAccessibleName("Xem bước sau")
        hang_dau.addWidget(self.btn_truoc)
        hang_dau.addWidget(self.btn_sau)
        layout.addLayout(hang_dau)

        # Hàng sự kiện: nhãn loại + câu giải thích + dòng chi tiết.
        hang_su_kien = QWidget()
        hang_su_kien.setObjectName("traceEventRow")
        hang_su_kien.setFixedHeight(56)
        bo_cuc_su_kien = QHBoxLayout(hang_su_kien)
        bo_cuc_su_kien.setContentsMargins(0, 0, 0, 0)
        bo_cuc_su_kien.setSpacing(10)

        self.nhan_loai = QLabel("SẴN SÀNG")
        self.nhan_loai.setObjectName("traceBadge")
        self.nhan_loai.setProperty("loai", "idle")
        self.nhan_loai.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.nhan_loai.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )
        bo_cuc_su_kien.addWidget(
            self.nhan_loai,
            0,
            Qt.AlignmentFlag.AlignTop,
        )

        cot_chu = QVBoxLayout()
        cot_chu.setContentsMargins(0, 0, 0, 0)
        cot_chu.setSpacing(0)
        self.nhan_cau = QLabel("")
        self.nhan_cau.setObjectName("traceText")
        self.nhan_cau.setWordWrap(True)
        self.nhan_cau.setTextFormat(Qt.TextFormat.PlainText)
        self.nhan_cau.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )
        self.nhan_chi_tiet = QLabel("")
        self.nhan_chi_tiet.setObjectName("traceDetail")
        self.nhan_chi_tiet.setTextFormat(Qt.TextFormat.PlainText)
        self.nhan_chi_tiet.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Fixed,
        )
        cot_chu.addWidget(self.nhan_cau)
        cot_chu.addWidget(self.nhan_chi_tiet)
        bo_cuc_su_kien.addLayout(cot_chu, 1)
        layout.addWidget(hang_su_kien)

        # Hàng nhánh: tiêu đề + tóm tắt.
        hang_nhanh = QHBoxLayout()
        hang_nhanh.setContentsMargins(0, 0, 0, 0)
        hang_nhanh.setSpacing(6)
        nhan_nhanh = QLabel("NHÁNH HIỆN TẠI")
        nhan_nhanh.setObjectName("branchHeading")
        self.nhan_tom_tat = QLabel("")
        self.nhan_tom_tat.setObjectName("branchSummary")
        hang_nhanh.addWidget(nhan_nhanh)
        hang_nhanh.addStretch()
        hang_nhanh.addWidget(self.nhan_tom_tat)
        layout.addLayout(hang_nhanh)

        self.branch_strip = BranchStrip()
        layout.addWidget(self.branch_strip)

        self.cap_nhat(tao_view_ban_dau(), False)
        self.dat_nut_lich_su(False, False)

    def _doi_nhan_nhan(self, nhan_loai: str) -> None:
        self.nhan_loai.setProperty("loai", nhan_loai)
        style = self.nhan_loai.style()
        style.unpolish(self.nhan_loai)
        style.polish(self.nhan_loai)

    def dat_ban_dau(self) -> None:
        """Đưa thẻ sự kiện và dải nhánh về trạng thái chưa bắt đầu."""
        self.cap_nhat(tao_view_ban_dau(), False)
        self.dat_nut_lich_su(False, False)

    def cap_nhat(self, view: TraceView, dang_xem_lai: bool = False) -> None:
        """Hiển thị một `TraceView` lên thẻ sự kiện và dải nhánh."""
        if view.che_do_nhanh:
            chu_buoc = "Chạy nhanh"
        elif view.so_buoc == 0 and view.loai_su_kien is None:
            chu_buoc = "Chưa bắt đầu"
            if dang_xem_lai:
                chu_buoc += " · đang xem lại"
        else:
            chu_buoc = f"Bước {view.so_buoc}"
            if dang_xem_lai:
                chu_buoc += " · đang xem lại"
        self.nhan_buoc.setText(chu_buoc)

        self.nhan_loai.setText(view.nhan)
        self._doi_nhan_nhan(view.nhan_loai)
        self.nhan_cau.setText(view.cau)
        self.nhan_cau.setToolTip(view.cau)
        self.nhan_chi_tiet.setText(view.chi_tiet)
        self.nhan_chi_tiet.setToolTip(view.chi_tiet)

        if view.che_do_nhanh:
            tom_tat = "Chạy nhanh — không ghi từng bước"
        elif view.loai_su_kien is None:
            tom_tat = "Chưa có bước nào"
        elif not view.la_quay_lui:
            tom_tat = "Một nhánh · không quay lui"
        else:
            bat_buoc = view.do_sau - view.so_doan_dang_mo
            tom_tat = (
                f"Sâu {view.do_sau} · "
                f"{view.so_doan_dang_mo} đoán · "
                f"{bat_buoc} bắt buộc"
            )
        self.nhan_tom_tat.setText(tom_tat)
        self.branch_strip.cap_nhat(view)

    def dat_nut_lich_su(self, co_truoc: bool, co_sau: bool) -> None:
        self.btn_truoc.setEnabled(bool(co_truoc))
        self.btn_sau.setEnabled(bool(co_sau))
