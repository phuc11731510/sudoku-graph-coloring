"""Thẻ sự kiện trực quan và dải nhánh hiện tại nằm ngay dưới bàn cờ."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QPainter,
    QPen,
)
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

MAU_TILE = {
    "idle": "#E2E8F0",
    "guess": "#D97706",
    "forced": "#059669",
    "backtrack": "#EA580C",
    "deadend": "#DC2626",
    "solution": "#16A34A",
    "finished": "#475569",
}
MAU_BADGE = {
    "idle": ("#E2E8F0", "#64748B", "#CBD5E1"),
    "guess": ("#FEF3C7", "#B45309", "#FCD34D"),
    "forced": ("#D1FAE5", "#047857", "#6EE7B7"),
    "backtrack": ("#FFEDD5", "#C2410C", "#FDBA74"),
    "deadend": ("#FEE2E2", "#B91C1C", "#FCA5A5"),
    "solution": ("#DCFCE7", "#166534", "#86EFAC"),
    "finished": ("#E2E8F0", "#334155", "#CBD5E1"),
}


def _font(co_chu: int, dam: bool = False) -> QFont:
    font = QFont("Segoe UI")
    font.setPixelSize(co_chu)
    if dam:
        font.setWeight(QFont.Weight.DemiBold)
    return font


def _mau_tile(view: TraceView) -> str:
    if view.loai_su_kien is None:
        return MAU_TILE["idle"]
    if view.thay_doi is not None:
        loai, _hang, _cot, _mau = view.thay_doi
        if loai == "assign":
            if not view.la_quay_lui:
                return "#2563EB"
            return (
                MAU_TILE["guess"]
                if view.nhan_loai == "guess"
                else MAU_TILE["forced"]
            )
        return (
            MAU_TILE["deadend"]
            if view.nhan == "NGÕ CỤT"
            else MAU_TILE["backtrack"]
        )
    if view.che_do_nhanh:
        if view.nhan_loai == "solution":
            return MAU_TILE["solution"]
        if view.nhan_loai == "deadend":
            return MAU_TILE["deadend"]
        return MAU_TILE["finished"]
    return MAU_TILE.get(view.nhan_loai, MAU_TILE["finished"])


def _glyph_tile(view: TraceView) -> str:
    if view.loai_su_kien is None:
        return "…"
    if view.thay_doi is not None:
        loai, _hang, _cot, mau = view.thay_doi
        return str(mau) if loai == "assign" else "↶"
    if view.nhan == "LỜI GIẢI" or view.nhan_loai == "solution":
        return "✓"
    if view.nhan_loai == "deadend":
        return "!"
    if view.nhan_loai == "backtrack":
        return "↶"
    return "■"


def _tieu_de_hanh_dong(view: TraceView, xem_truoc: bool) -> str:
    if view.che_do_nhanh:
        if view.nhan_loai == "solution":
            return "Chạy nhanh: đã giải xong"
        if view.nhan == "BỊ KẸT":
            return "Chạy nhanh: bị kẹt"
        if view.nhan == "VÔ NGHIỆM":
            return "Chạy nhanh: vô nghiệm"
        if view.nhan == "GIỚI HẠN":
            return "Chạy nhanh: chạm giới hạn"
        return "Chạy nhanh: kết thúc"
    if view.loai_su_kien is None:
        return "Chưa có thao tác"
    if view.thay_doi is not None:
        loai, hang, cot, mau = view.thay_doi
        if loai == "assign":
            return (
                f"{'Sắp tô' if xem_truoc else 'Đã tô'} "
                f"ô ({hang + 1},{cot + 1}) = {mau}"
            )
        return (
            f"{'Sắp gỡ' if xem_truoc else 'Đã gỡ'} "
            f"màu {mau} ở ô ({hang + 1},{cot + 1})"
        )
    if view.nhan == "LỜI GIẢI":
        return "Sắp chốt lời giải" if xem_truoc else "Đã tìm thấy lời giải"
    if view.nhan == "HOÀN TẤT":
        return "Sắp hoàn tất" if xem_truoc else "Đã giải xong"
    if view.nhan == "BỊ KẸT":
        return "Sắp dừng: bị kẹt" if xem_truoc else "Dừng: bị kẹt"
    if view.nhan == "VÔ NGHIỆM":
        return (
            "Sắp kết luận: vô nghiệm"
            if xem_truoc
            else "Kết luận: vô nghiệm"
        )
    if view.nhan == "GIỚI HẠN":
        return (
            "Sắp dừng: chạm giới hạn"
            if xem_truoc
            else "Dừng: chạm giới hạn"
        )
    if view.nhan == "KHÔNG HỢP LỆ":
        return "Đề không hợp lệ"
    return "Sắp kết thúc" if xem_truoc else "Đã kết thúc"


class EventVisual(QWidget):
    """Khối trực quan cho một sự kiện: ô hành động, màu, khả năng và lý do ngắn."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("eventVisual")
        self.setFixedHeight(58)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self._view: TraceView | None = None
        self._xem_truoc = False

    def cap_nhat(self, view: TraceView, xem_truoc: bool = False) -> None:
        self._view = view
        self._xem_truoc = bool(xem_truoc)
        tooltip = view.cau
        if view.chi_tiet:
            tooltip += "\n" + view.chi_tiet
        self.setToolTip(tooltip)
        self.setAccessibleName(
            _tieu_de_hanh_dong(view, xem_truoc) + " — " + view.cau
        )
        self.update()

    def _ve_pill(
        self,
        painter: QPainter,
        x: float,
        y: float,
        so: str,
        nen: str,
        chu: str,
        vien: str,
        rong: float = 21.0,
        gach: bool = False,
    ) -> None:
        rect = QRectF(x, y, rong, 21.0)
        painter.setPen(QPen(QColor(vien), 1.0))
        painter.setBrush(QColor(nen))
        painter.drawRoundedRect(rect, 6.0, 6.0)
        painter.setFont(_font(10, True))
        painter.setPen(QColor(chu))
        painter.drawText(
            rect,
            Qt.AlignmentFlag.AlignCenter,
            so,
        )
        if gach:
            painter.setPen(QPen(QColor(chu), 1.2))
            painter.drawLine(
                rect.left() + 4.0,
                rect.bottom() - 5.0,
                rect.right() - 4.0,
                rect.top() + 5.0,
            )

    def _ve_hang_ly_do(
        self,
        painter: QPainter,
        x: float,
        chu: str,
        rong_con: float,
    ) -> None:
        if not chu or rong_con <= 12:
            return
        font = _font(11, False)
        metrics = QFontMetrics(font)
        chu_ve = metrics.elidedText(
            chu, Qt.TextElideMode.ElideRight, int(rong_con)
        )
        painter.setFont(font)
        painter.setPen(QColor(MAU_CHU_GOI_Y))
        painter.drawText(
            QRectF(x, 28.0, rong_con, 24.0),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            chu_ve,
        )

    def paintEvent(self, event) -> None:  # noqa: N802 (tên Qt)
        view = self._view
        if view is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        rong = float(self.width())

        # Ô hành động bên trái
        o_tile = QRectF(2.0, 6.0, 42.0, 42.0)
        mau_tile = _mau_tile(view)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(mau_tile))
        painter.drawRoundedRect(o_tile, 12.0, 12.0)
        if self._xem_truoc:
            pen_xt = QPen(QColor("#4F46E5"), 1.8)
            pen_xt.setStyle(Qt.PenStyle.DashLine)
            pen_xt.setDashPattern([3.5, 2.0])
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(pen_xt)
            painter.drawRoundedRect(
                QRectF(0.8, 4.8, 44.4, 44.4),
                13.0,
                13.0,
            )
        glyph = _glyph_tile(view)
        font_glyph = _font(22 if len(glyph) == 1 else 18, True)
        painter.setFont(font_glyph)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(
            o_tile,
            Qt.AlignmentFlag.AlignCenter,
            glyph,
        )

        # Badge loại sự kiện ở góc phải hàng tiêu đề
        badge = view.nhan
        font_badge = _font(9, True)
        do_rong_badge = QFontMetrics(font_badge)
        rong_badge = min(
            rong - 60.0,
            max(46.0, do_rong_badge.horizontalAdvance(badge) + 14.0),
        )
        x_badge = max(58.0, rong - rong_badge - 2.0)
        o_badge = QRectF(x_badge, 2.0, rong_badge, 18.0)
        nen_b, chu_b, vien_b = MAU_BADGE.get(
            view.nhan_loai, MAU_BADGE["finished"]
        )
        painter.setPen(QPen(QColor(vien_b), 1.0))
        painter.setBrush(QColor(nen_b))
        painter.drawRoundedRect(o_badge, 8.0, 8.0)
        painter.setFont(font_badge)
        painter.setPen(QColor(chu_b))
        painter.drawText(
            o_badge,
            Qt.AlignmentFlag.AlignCenter,
            do_rong_badge.elidedText(
                badge,
                Qt.TextElideMode.ElideRight,
                int(rong_badge - 8.0),
            ),
        )

        # Tiêu đề hành động ngắn gọn
        x_chu = 58.0
        rong_tieu_de = max(0.0, x_badge - x_chu - 8.0)
        font_td = _font(13, True)
        do_rong_td = QFontMetrics(font_td)
        tieu_de = _tieu_de_hanh_dong(view, self._xem_truoc)
        painter.setFont(font_td)
        painter.setPen(QColor("#0F172A"))
        painter.drawText(
            QRectF(x_chu, 2.0, rong_tieu_de, 21.0),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            do_rong_td.elidedText(
                tieu_de,
                Qt.TextElideMode.ElideRight,
                max(10, int(rong_tieu_de)),
            ),
        )

        # Hàng thứ hai: các viên màu / lý do ngắn
        y_pill = 29.0
        if view.loai_su_kien is None:
            painter.setFont(_font(11, False))
            painter.setPen(QColor(MAU_CHU_GOI_Y))
            painter.drawText(
                QRectF(x_chu, 28.0, rong - x_chu - 4.0, 24.0),
                Qt.AlignmentFlag.AlignLeft
                | Qt.AlignmentFlag.AlignVCenter,
                "Bấm Half-step để xem ô sắp chọn",
            )
        elif view.thay_doi is not None:
            loai, _hang, _cot, mau = view.thay_doi
            if loai == "assign":
                x = x_chu
                if not view.la_quay_lui:
                    mau_chon = "#2563EB"
                elif view.nhan_loai == "guess":
                    mau_chon = "#D97706"
                else:
                    mau_chon = "#059669"
                for so in view.ung_vien:
                    if so == mau:
                        nen, chu, vien, gach = (
                            mau_chon,
                            "#FFFFFF",
                            mau_chon,
                            False,
                        )
                    elif so == view.mau_truoc and view.mau_truoc != 0:
                        nen, chu, vien, gach = (
                            "#FEE2E2",
                            "#B91C1C",
                            "#FCA5A5",
                            True,
                        )
                    else:
                        nen, chu, vien, gach = (
                            "#F8FAFC",
                            "#64748B",
                            "#E2E8F0",
                            False,
                        )
                    self._ve_pill(
                        painter, x, y_pill, str(so),
                        nen, chu, vien, gach=gach,
                    )
                    x += 24.0
                self._ve_hang_ly_do(
                    painter, x + 4.0, view.ly_do,
                    rong - x - 8.0,
                )
            else:
                self._ve_pill(
                    painter, x_chu, y_pill, str(mau),
                    "#FEE2E2", "#B91C1C", "#F87171",
                    rong=23.0, gach=True,
                )
                self._ve_hang_ly_do(
                    painter, x_chu + 31.0, view.ly_do,
                    rong - x_chu - 37.0,
                )
        else:
            self._ve_hang_ly_do(
                painter, x_chu, view.ly_do,
                rong - x_chu - 4.0,
            )

        painter.end()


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
        painter.setFont(_font(co_chu, dam))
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
                "Chưa có bước nào — bấm Half-step hoặc Auto để bắt đầu.",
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

        font_1 = _font(11, True)
        font_2 = _font(10, False)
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
    """Thẻ diễn biến trực quan + nhánh hiện tại đặt dưới bàn cờ."""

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
        self.nhan_buoc.setProperty("xem_truoc", "false")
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

        self.su_kien_visual = EventVisual()
        layout.addWidget(self.su_kien_visual)

        # Hàng nhánh: tiêu đề + tóm tắt.
        hang_nhanh = QHBoxLayout()
        hang_nhanh.setContentsMargins(0, 0, 0, 0)
        hang_nhanh.setSpacing(6)
        nhan_nhanh = QLabel("NHÁNH HIỆN TẠI")
        nhan_nhanh.setObjectName("branchHeading")
        self.nhan_tom_tat = QLabel("")
        self.nhan_tom_tat.setObjectName("branchSummary")
        self.nhan_tom_tat.setTextFormat(Qt.TextFormat.RichText)
        hang_nhanh.addWidget(nhan_nhanh)
        hang_nhanh.addStretch()
        hang_nhanh.addWidget(self.nhan_tom_tat)
        layout.addLayout(hang_nhanh)

        self.branch_strip = BranchStrip()
        layout.addWidget(self.branch_strip)

        self.cap_nhat(tao_view_ban_dau(), False, False)
        self.dat_nut_lich_su(False, False)

    def _doi_nhan_buoc(self, xem_truoc: bool) -> None:
        self.nhan_buoc.setProperty(
            "xem_truoc", "true" if xem_truoc else "false"
        )
        style = self.nhan_buoc.style()
        style.unpolish(self.nhan_buoc)
        style.polish(self.nhan_buoc)

    def dat_ban_dau(self) -> None:
        """Đưa thẻ sự kiện và dải nhánh về trạng thái chưa bắt đầu."""
        self.cap_nhat(tao_view_ban_dau(), False, False)
        self.dat_nut_lich_su(False, False)

    def cap_nhat(
        self,
        view: TraceView,
        dang_xem_lai: bool = False,
        xem_truoc: bool = False,
    ) -> None:
        """Hiển thị một `TraceView` lên khối trực quan và dải nhánh."""
        if view.che_do_nhanh:
            chu_buoc = "Chạy nhanh"
        elif view.so_buoc == 0 and view.loai_su_kien is None:
            chu_buoc = "Chưa bắt đầu"
            if dang_xem_lai:
                chu_buoc += " · đang xem lại"
        else:
            chu_buoc = f"Bước {view.so_buoc}"
            if xem_truoc:
                chu_buoc += " · xem trước"
            elif dang_xem_lai:
                chu_buoc += " · đang xem lại"
        self.nhan_buoc.setText(chu_buoc)
        self._doi_nhan_buoc(xem_truoc)

        self.su_kien_visual.cap_nhat(view, xem_truoc)

        if view.che_do_nhanh:
            tom_tat = "Chạy nhanh — không ghi từng bước"
        elif view.loai_su_kien is None:
            tom_tat = "Chưa có bước nào"
        elif not view.la_quay_lui:
            tom_tat = "Một nhánh · không quay lui"
        else:
            bat_buoc = view.do_sau - view.so_doan_dang_mo
            tom_tat = (
                "<span style='color:#475569'>Sâu "
                f"<b>{view.do_sau}</b></span>"
                " &nbsp; "
                "<span style='color:#B45309'>● "
                f"{view.so_doan_dang_mo} đoán</span>"
                " &nbsp; "
                "<span style='color:#64748B'>● "
                f"{bat_buoc} bắt buộc</span>"
            )
        self.nhan_tom_tat.setText(tom_tat)
        self.branch_strip.cap_nhat(view)

    def dat_nut_lich_su(self, co_truoc: bool, co_sau: bool) -> None:
        self.btn_truoc.setEnabled(bool(co_truoc))
        self.btn_sau.setEnabled(bool(co_sau))
