
from dataclasses import dataclass

from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor, QFont, QBrush
from PySide6.QtCore import Qt, QRectF, Signal

# Tỉ lệ cạnh bàn cờ so với cạnh ngắn của vùng vẽ (dùng chung cho vẽ và bắt chuột)
TY_LE_BAN_CO = 0.92


@dataclass(frozen=True, slots=True)
class XemTruocO:
    """Thông tin bước sắp thực hiện để vẽ trực tiếp lên bàn cờ (nửa bước)."""

    loai: str  # "assign" | "unassign" | "blocked" | "finish"
    hang: int = -1
    cot: int = -1
    mau: int = 0
    ung_vien: tuple[int, ...] = ()
    o_ket: tuple[tuple[int, int], ...] = ()

# Bang mau giao dien ban co (tap trung mot cho de de chinh)
MAU_NGOAI = "#FFFFFF"
MAU_NEN_O = "#FFFFFF"
MAU_HANG_COT = "#F1F6FF"
MAU_NEN_BO_GIAI = "#ECFDF5"
MAU_CUNG_SO = "#FFD43B"
MAU_O_CHON = "#2563EB"
MAU_VIEN_O_CHON = "#1E3A8A"
MAU_LOI = "#DC2626"
MAU_CHU_CHO_SAN = "#0F172A"
MAU_CHU_NGUOI_DUNG = "#1D4ED8"
MAU_CHU_BO_GIAI = "#047857"
MAU_CHU_CUNG_SO = "#0F172A"
MAU_CHU_O_CHON = "#FFFFFF"
MAU_CHU_LOI = "#FFFFFF"
MAU_UNG_VIEN = "#64748B"
MAU_UNG_VIEN_O_CHON = "#DBEAFE"
MAU_NEN_UNG_VIEN_TRUNG = "#FFF9E8"
MAU_UNG_VIEN_TRUNG = "#FFE8A3"
MAU_CHU_UNG_VIEN_TRUNG = "#92400E"
MAU_LUOI_MANH = "#D7DFEB"
MAU_LUOI_DAM = "#334155"
MAU_VIEN_VUA_TO = "#059669"
MAU_VIEN_VUA_GO = "#DC2626"
MAU_BONG_GO = "#DC2626"
MAU_CHAM_DOAN = "#F59E0B"
MAU_XEM_TRUOC_VIEN = "#4F46E5"
MAU_XEM_TRUOC_NEN = "#EEF2FF"
MAU_XEM_TRUOC_CHU = "#64748B"
MAU_XEM_GO_VIEN = "#DC2626"
MAU_XEM_GO_NEN = "#FEE2E2"
MAU_XEM_GO_CHU = "#B91C1C"


class BoardView(QWidget):
    # Tín hiệu chuyển thao tác nhập/xóa/lệnh cho MainWindow xử lý tập trung
    yeuCauNhapSo = Signal(int)
    yeuCauXoa = Signal()
    yeuCauLenh = Signal(str)

    def __init__(self):
        super().__init__()

        # Du lieu Sudoku ban dau
        self.given_board = [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9]
        ]

        self.board = [
            hang.copy() for hang in self.given_board
        ]

        # Cac o do thuat toan dien
        self.solver_cells = set()

        # Bat/tat hien thi so ung vien trong cac o trong
        self.hien_ung_vien = False

        # Che do nhap de bang tay: sua truc tiep cac o cho san tren ban co
        self.che_do_nhap_de = False

        # Cac o do nguoi dung nhap
        self.user_cells = set()

        # O vua thay doi o buoc gan nhat: ("assign"/"unassign", hang, cot, mau)
        self.last_change = None

        # Cac o dang la khung doan tren duong di hien tai (ve cham vang nho)
        self.guess_cells = set()

        # Xem truoc (nua buoc) se to/gỡ o nao: XemTruocO | None
        self.preview = None

        # Cho phep nhan phim tren ban co
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # O dang duoc chon
        self.selected_cell = None

        # Khoa nhap lieu khi bo giai dang chay (MainWindow bat/tat)
        self.khoa_nhap = False

        # Kich thuoc toi thieu
        self.setMinimumSize(450, 450)

        # Con tro chuot
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _tinh_ung_vien(self):
        # Ma tran 9x9: o trong -> tuple mau ung vien; o da dien -> ()
        hang_da_dung = [0] * 9
        cot_da_dung = [0] * 9
        khoi_da_dung = [0] * 9

        for i in range(9):
            for j in range(9):
                gia_tri = self.board[i][j]
                if gia_tri == 0:
                    continue
                bit = 1 << gia_tri
                hang_da_dung[i] |= bit
                cot_da_dung[j] |= bit
                khoi_da_dung[(i // 3) * 3 + j // 3] |= bit

        tat_ca_mau = (1 << 10) - 2  # bit 1..9
        ung_vien = [[()] * 9 for _ in range(9)]

        for i in range(9):
            for j in range(9):
                if self.board[i][j] != 0:
                    continue
                da_dung = (
                    hang_da_dung[i]
                    | cot_da_dung[j]
                    | khoi_da_dung[(i // 3) * 3 + j // 3]
                )
                con_lai = tat_ca_mau & ~da_dung
                if con_lai:
                    ung_vien[i][j] = tuple(
                        so for so in range(1, 10)
                        if con_lai & (1 << so)
                    )

        return ung_vien

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Ve khu vuc trong cua BoardView (nam trong the trang)
        painter.fillRect(self.rect(), QColor(MAU_NGOAI))

        # Tinh kich thuoc ban co
        kich_thuoc = min(self.width(), self.height()) * TY_LE_BAN_CO
        o = kich_thuoc / 9
        x = (self.width() - kich_thuoc) / 2
        y = (self.height() - kich_thuoc) / 2

        # Ve nen trang cua ban co
        ban_co = QRectF(x, y, kich_thuoc, kich_thuoc)
        painter.fillRect(ban_co, QColor(MAU_NEN_O))

        # Tim cac o co so bi trung
        cac_o_loi = self.tim_o_trung()

        # Lay gia tri o dang chon
        so_dang_chon = None
        if self.selected_cell is not None:
            hang_chon, cot_chon = self.selected_cell
            so_dang_chon = self.board[hang_chon][cot_chon]

        # Tinh ung vien khi can ve hoac khi can lam noi cac o co ung vien trung so
        ung_vien = None
        if self.hien_ung_vien or so_dang_chon not in (None, 0):
            ung_vien = self._tinh_ung_vien()

        # Xem truoc buoc sap thuc hien (nua buoc)
        xem_truoc = self.preview
        o_xem_truoc = (
            (xem_truoc.hang, xem_truoc.cot)
            if xem_truoc is not None and xem_truoc.loai in ("assign", "unassign")
            else None
        )
        cac_o_bi_chan = (
            xem_truoc.o_ket
            if xem_truoc is not None and xem_truoc.loai == "blocked"
            else ()
        )

        # Ve mau nen cac o
        for i in range(9):
            for j in range(9):
                o_vuong = QRectF(x + j * o, y + i * o, o, o)
                gia_tri = self.board[i][j]
                mau_nen = QColor(MAU_NEN_O)

                # Lam noi bat cung hang, cot va khoi 3x3
                if self.selected_cell is not None:
                    hang_chon, cot_chon = self.selected_cell
                    cung_hang = i == hang_chon
                    cung_cot = j == cot_chon
                    cung_khoi = (
                        i // 3 == hang_chon // 3
                        and j // 3 == cot_chon // 3
                    )
                    if cung_hang or cung_cot or cung_khoi:
                        mau_nen = QColor(MAU_HANG_COT)

                # O do thuat toan dien
                if (i, j) in self.solver_cells:
                    mau_nen = QColor(MAU_NEN_BO_GIAI)

                # O trong co ung vien trung so voi o dang chon: to nen rat nhe
                if (
                    gia_tri == 0
                    and so_dang_chon not in (None, 0)
                    and ung_vien is not None
                    and so_dang_chon in ung_vien[i][j]
                ):
                    mau_nen = QColor(MAU_NEN_UNG_VIEN_TRUNG)

                # Cac o cung so voi o dang chon: to vang ro
                if (
                    self.selected_cell != (i, j)
                    and so_dang_chon not in (None, 0)
                    and gia_tri == so_dang_chon
                ):
                    mau_nen = QColor(MAU_CUNG_SO)

                # O dang duoc chon
                if self.selected_cell == (i, j):
                    mau_nen = QColor(MAU_O_CHON)

                # O co so bi trung - uu tien mau do
                if (i, j) in cac_o_loi:
                    mau_nen = QColor(MAU_LOI)

                # Nen xem truoc (nua buoc) de nhan ra o sap tac dong
                if xem_truoc is not None:
                    if o_xem_truoc == (i, j):
                        mau_nen = QColor(
                            MAU_XEM_TRUOC_NEN
                            if xem_truoc.loai == "assign"
                            else MAU_XEM_GO_NEN
                        )
                    elif (i, j) in cac_o_bi_chan:
                        mau_nen = QColor(MAU_XEM_GO_NEN)

                painter.fillRect(o_vuong, mau_nen)

        # Ve cac con so
        phong_chu = max(13, int(o * 0.42))
        font_chu = QFont("Segoe UI", phong_chu)

        for i in range(9):
            for j in range(9):
                gia_tri = self.board[i][j]
                if gia_tri == 0:
                    continue

                o_vuong = QRectF(x + j * o, y + i * o, o, o)
                cung_so = (
                    so_dang_chon not in (None, 0)
                    and gia_tri == so_dang_chon
                )

                if (i, j) in cac_o_loi:
                    mau_chu = QColor(MAU_CHU_LOI)
                    do_dam = QFont.Weight.Bold
                elif (
                    xem_truoc is not None
                    and xem_truoc.loai == "unassign"
                    and o_xem_truoc == (i, j)
                ):
                    mau_chu = QColor(MAU_XEM_GO_CHU)
                    do_dam = QFont.Weight.Bold
                elif self.selected_cell == (i, j):
                    mau_chu = QColor(MAU_CHU_O_CHON)
                    do_dam = QFont.Weight.Bold
                elif cung_so:
                    mau_chu = QColor(MAU_CHU_CUNG_SO)
                    do_dam = QFont.Weight.Bold
                elif (i, j) in self.solver_cells:
                    mau_chu = QColor(MAU_CHU_BO_GIAI)
                    do_dam = QFont.Weight.DemiBold
                elif (i, j) in self.user_cells:
                    mau_chu = QColor(MAU_CHU_NGUOI_DUNG)
                    do_dam = QFont.Weight.DemiBold
                else:
                    mau_chu = QColor(MAU_CHU_CHO_SAN)
                    do_dam = QFont.Weight.Bold

                font_chu.setWeight(do_dam)
                painter.setFont(font_chu)
                painter.setPen(mau_chu)
                painter.drawText(
                    o_vuong,
                    Qt.AlignmentFlag.AlignCenter,
                    str(gia_tri)
                )

        # Cham vang nho o goc tren-phai cac o dang la khung doan
        if self.guess_cells:
            ban_kinh = max(2.0, o * 0.055)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(MAU_CHAM_DOAN))
            for i in range(9):
                for j in range(9):
                    if (i, j) not in self.guess_cells:
                        continue
                    if self.board[i][j] == 0:
                        continue
                    tam_x = x + (j + 1) * o - o * 0.17
                    tam_y = y + i * o + o * 0.17
                    painter.drawEllipse(
                        QRectF(
                            tam_x - ban_kinh,
                            tam_y - ban_kinh,
                            2 * ban_kinh,
                            2 * ban_kinh,
                        )
                    )
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))

        # Xem truoc o se to (nua buoc): ve cac kha nang, to dam mau se chon
        if (
            xem_truoc is not None
            and xem_truoc.loai == "assign"
            and o_xem_truoc is not None
        ):
            hang_xt, cot_xt = o_xem_truoc
            le_xt = o * 0.06
            o_con_xt = (o - 2 * le_xt) / 3
            font_xt = QFont(
                "Segoe UI", max(7, int(o * 0.19))
            )
            font_xt_dam = QFont(
                "Segoe UI", max(7, int(o * 0.19))
            )
            font_xt_dam.setWeight(QFont.Weight.Bold)
            goc_x = x + cot_xt * o + le_xt
            goc_y = y + hang_xt * o + le_xt
            for so in xem_truoc.ung_vien:
                hang_con = (so - 1) // 3
                cot_con = (so - 1) % 3
                o_con = QRectF(
                    goc_x + cot_con * o_con_xt,
                    goc_y + hang_con * o_con_xt,
                    o_con_xt,
                    o_con_xt,
                )
                if so == xem_truoc.mau:
                    painter.save()
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QColor(MAU_XEM_TRUOC_VIEN))
                    painter.drawRoundedRect(
                        o_con.adjusted(1.5, 1.5, -1.5, -1.5),
                        4,
                        4,
                    )
                    painter.restore()
                    painter.setFont(font_xt_dam)
                    painter.setPen(QColor("#FFFFFF"))
                else:
                    painter.setFont(font_xt)
                    painter.setPen(QColor(MAU_XEM_TRUOC_CHU))
                painter.drawText(
                    o_con,
                    Qt.AlignmentFlag.AlignCenter,
                    str(so),
                )
            if not xem_truoc.ung_vien:
                painter.setFont(font_xt_dam)
                painter.setPen(QColor(MAU_XEM_TRUOC_VIEN))
                painter.drawText(
                    QRectF(
                        x + cot_xt * o,
                        y + hang_xt * o,
                        o,
                        o,
                    ),
                    Qt.AlignmentFlag.AlignCenter,
                    str(xem_truoc.mau),
                )

        # Ve cac so ung vien trong cac o trong (chi khi bat)
        if self.hien_ung_vien:
            if ung_vien is None:
                ung_vien = self._tinh_ung_vien()

            phong_chu_ung_vien = max(7, int(o * 0.19))
            font_ung_vien = QFont("Segoe UI", phong_chu_ung_vien)
            font_ung_vien_dam = QFont("Segoe UI", phong_chu_ung_vien)
            font_ung_vien_dam.setWeight(QFont.Weight.Bold)

            le = o * 0.06
            kich_thuoc_con = (o - 2 * le) / 3

            for i in range(9):
                for j in range(9):
                    if (
                        xem_truoc is not None
                        and xem_truoc.loai == "assign"
                        and o_xem_truoc == (i, j)
                    ):
                        continue
                    cac_so = ung_vien[i][j]
                    if not cac_so:
                        continue

                    mau_ung_vien = (
                        MAU_UNG_VIEN_O_CHON
                        if self.selected_cell == (i, j)
                        else MAU_UNG_VIEN
                    )
                    painter.setFont(font_ung_vien)
                    painter.setPen(QColor(mau_ung_vien))

                    goc_x = x + j * o + le
                    goc_y = y + i * o + le

                    for so in cac_so:
                        hang_con = (so - 1) // 3
                        cot_con = (so - 1) % 3
                        o_con = QRectF(
                            goc_x + cot_con * kich_thuoc_con,
                            goc_y + hang_con * kich_thuoc_con,
                            kich_thuoc_con,
                            kich_thuoc_con
                        )

                        trung_so = (
                            so_dang_chon not in (None, 0)
                            and so == so_dang_chon
                        )

                        if trung_so:
                            painter.save()
                            painter.setPen(Qt.PenStyle.NoPen)
                            painter.setBrush(QColor(MAU_UNG_VIEN_TRUNG))
                            painter.drawRoundedRect(
                                o_con.adjusted(1.5, 1.5, -1.5, -1.5),
                                3,
                                3
                            )
                            painter.restore()
                            painter.setFont(font_ung_vien_dam)
                            painter.setPen(QColor(MAU_CHU_UNG_VIEN_TRUNG))
                        else:
                            painter.setFont(font_ung_vien)
                            painter.setPen(QColor(mau_ung_vien))

                        painter.drawText(
                            o_con,
                            Qt.AlignmentFlag.AlignCenter,
                            str(so)
                        )

        # Ve duong ke ban co
        for i in range(10):
            if i % 3 == 0:
                painter.setPen(QPen(QColor(MAU_LUOI_DAM), 2.5))
            else:
                painter.setPen(QPen(QColor(MAU_LUOI_MANH), 1))

            painter.drawLine(
                int(x), int(y + i * o),
                int(x + kich_thuoc), int(y + i * o)
            )
            painter.drawLine(
                int(x + i * o), int(y),
                int(x + i * o), int(y + kich_thuoc)
            )

        # Danh dau o vua thay doi o buoc gan nhat (tach khoi o dang chon)
        if self.last_change is not None:
            loai_doi, hang_doi, cot_doi, mau_doi = self.last_change
            o_doi = QRectF(x + cot_doi * o, y + hang_doi * o, o, o)
            if loai_doi == "assign":
                pen = QPen(QColor(MAU_VIEN_VUA_TO), 2.5)
                pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
            else:
                pen = QPen(QColor(MAU_VIEN_VUA_GO), 2.2)
                pen.setStyle(Qt.PenStyle.DashLine)
                pen.setDashPattern([3.0, 2.0])
                # Bong so vua bi go (chi ve khi khong bat luoi ung vien)
                if (
                    self.board[hang_doi][cot_doi] == 0
                    and not self.hien_ung_vien
                ):
                    font_bong = QFont("Segoe UI", max(13, int(o * 0.40)))
                    font_bong.setWeight(QFont.Weight.DemiBold)
                    painter.setFont(font_bong)
                    mau_bong = QColor(MAU_BONG_GO)
                    mau_bong.setAlpha(90)
                    painter.setPen(mau_bong)
                    painter.drawText(
                        o_doi,
                        Qt.AlignmentFlag.AlignCenter,
                        str(mau_doi)
                    )
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.setPen(pen)
            painter.drawRect(o_doi.adjusted(1.5, 1.5, -1.5, -1.5))

        # Vien xem truoc (nua buoc): nét đứt tím cho ô sắp tô, đỏ cho ô sắp gỡ/ô bị chặn
        if xem_truoc is not None:
            if o_xem_truoc is not None and xem_truoc.loai in ("assign", "unassign"):
                hang_xt, cot_xt = o_xem_truoc
                o_xt = QRectF(
                    x + cot_xt * o,
                    y + hang_xt * o,
                    o,
                    o,
                )
                pen_xt = QPen(
                    QColor(
                        MAU_XEM_TRUOC_VIEN
                        if xem_truoc.loai == "assign"
                        else MAU_XEM_GO_VIEN
                    ),
                    2.6,
                )
                pen_xt.setStyle(Qt.PenStyle.DashLine)
                pen_xt.setDashPattern([4.0, 2.5])
                painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
                painter.setPen(pen_xt)
                painter.drawRect(o_xt.adjusted(1.5, 1.5, -1.5, -1.5))
            elif xem_truoc.loai == "blocked":
                pen_xt = QPen(QColor(MAU_XEM_GO_VIEN), 2.2)
                pen_xt.setStyle(Qt.PenStyle.DashLine)
                pen_xt.setDashPattern([3.0, 2.5])
                for hang_xt, cot_xt in cac_o_bi_chan:
                    o_xt = QRectF(
                        x + cot_xt * o,
                        y + hang_xt * o,
                        o,
                        o,
                    )
                    painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
                    painter.setPen(pen_xt)
                    painter.drawRect(o_xt.adjusted(1.5, 1.5, -1.5, -1.5))
                    painter.setPen(QPen(QColor(MAU_XEM_GO_VIEN), 2.4))
                    le_x = o * 0.28
                    painter.drawLine(
                        o_xt.left() + le_x,
                        o_xt.top() + le_x,
                        o_xt.right() - le_x,
                        o_xt.bottom() - le_x,
                    )
                    painter.drawLine(
                        o_xt.right() - le_x,
                        o_xt.top() + le_x,
                        o_xt.left() + le_x,
                        o_xt.bottom() - le_x,
                    )

        # Ve vien o dang chon
        if self.selected_cell is not None:
            hang_chon, cot_chon = self.selected_cell
            cung_o_vua_doi = (
                self.last_change is not None
                and self.last_change[1] == hang_chon
                and self.last_change[2] == cot_chon
            )
            cung_o_xem_truoc = (
                o_xem_truoc == (hang_chon, cot_chon)
            )
            vien = (
                4.0
                if (cung_o_vua_doi or cung_o_xem_truoc)
                else 1.5
            )
            vien_rect = QRectF(
                x + cot_chon * o + vien,
                y + hang_chon * o + vien,
                o - 2 * vien,
                o - 2 * vien
            )
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.setPen(QPen(QColor(MAU_VIEN_O_CHON), 2))
            painter.drawRect(vien_rect)

        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:

            kich_thuoc = min(
                self.width(),
                self.height()
            ) * TY_LE_BAN_CO

            o = kich_thuoc / 9
            x = (self.width() - kich_thuoc) / 2
            y = (self.height() - kich_thuoc) / 2
            vi_tri_x = event.position().x()
            vi_tri_y = event.position().y()

            if (
                x <= vi_tri_x < x + kich_thuoc
                and y <= vi_tri_y < y + kich_thuoc
            ):
                cot = int((vi_tri_x - x) / o)
                hang = int((vi_tri_y - y) / o)
                o_chon_moi = (hang, cot)

                # Bam lai dung o dang chon thi bo chon (tat tô sáng)
                if self.selected_cell == o_chon_moi:
                    self.selected_cell = None
                else:
                    self.selected_cell = o_chon_moi
            else:
                self.selected_cell = None

            # Cho phep ban co nhan phim
            self.setFocus()
            self.update()

    def _di_chuyen_o(self, phim):
        if self.selected_cell is None:
            self.selected_cell = (0, 0)
        else:
            hang, cot = self.selected_cell
            if phim == Qt.Key.Key_Left:
                cot = max(0, cot - 1)
            elif phim == Qt.Key.Key_Right:
                cot = min(8, cot + 1)
            elif phim == Qt.Key.Key_Up:
                hang = max(0, hang - 1)
            else:
                hang = min(8, hang + 1)
            self.selected_cell = (hang, cot)
        self.update()

    def keyPressEvent(self, event):
        phim = event.key()
        mods = event.modifiers()
        co_ctrl = bool(
            mods & (
                Qt.KeyboardModifier.ControlModifier
                | Qt.KeyboardModifier.AltModifier
                | Qt.KeyboardModifier.MetaModifier
            )
        )

        # Esc: MainWindow quyet dinh dung Auto hay bo chon o
        if phim == Qt.Key.Key_Escape and not co_ctrl:
            self.yeuCauLenh.emit("esc")
            return

        # Phim mui ten di chuyen o dang chon (ke ca khi ban co dang khoa)
        if phim in (
            Qt.Key.Key_Left,
            Qt.Key.Key_Right,
            Qt.Key.Key_Up,
            Qt.Key.Key_Down,
        ) and not co_ctrl:
            self._di_chuyen_o(phim)
            return

        if co_ctrl:
            super().keyPressEvent(event)
            return

        # Phim tat dieu khien khi ban co co focus
        if phim == Qt.Key.Key_Space:
            self.yeuCauLenh.emit("step")
            return
        if phim == Qt.Key.Key_A:
            self.yeuCauLenh.emit("auto")
            return
        if phim == Qt.Key.Key_P:
            self.yeuCauLenh.emit("pause")
            return

        # Nhap so tu 1 den 9
        if Qt.Key.Key_1 <= phim <= Qt.Key.Key_9:
            self.yeuCauNhapSo.emit(phim - Qt.Key.Key_0)
            return

        # Xoa so da nhap
        if phim in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self.yeuCauXoa.emit()
            return

        super().keyPressEvent(event)


    def tim_o_trung(self):
        cac_o_loi = set()

        for i in range(9):
            for j in range(9):

                gia_tri = self.board[i][j]

                # Bo qua o trong
                if gia_tri == 0:
                    continue

                # Kiem tra trung hang
                trung_hang = sum(
                    self.board[i][cot] == gia_tri
                    for cot in range(9)
                ) > 1

                # Kiem tra trung cot
                trung_cot = sum(
                    self.board[hang][j] == gia_tri
                    for hang in range(9)
                ) > 1

                # Xac dinh khoi 3x3
                dau_hang = (i // 3) * 3
                dau_cot = (j // 3) * 3

                # Kiem tra trung khoi 3x3
                trung_khoi = False

                for hang in range(dau_hang, dau_hang + 3):
                    for cot in range(dau_cot, dau_cot + 3):

                        if (hang, cot) == (i, j):
                            continue

                        if self.board[hang][cot] == gia_tri:
                            trung_khoi = True

                # Neu vi pham bat ky dieu kien nao
                if trung_hang or trung_cot or trung_khoi:
                    cac_o_loi.add((i, j))

        return cac_o_loi

    @staticmethod
    def kiem_tra_chuoi_de(chuoi_de):
        if len(chuoi_de) != 81:
            raise ValueError(
                "Đề Sudoku phải có đúng 81 ký tự!"
            )

        if any(
            ky_tu not in ".0123456789"
            for ky_tu in chuoi_de
        ):
            raise ValueError(
                "Đề Sudoku chỉ được chứa các số từ 0 đến 9 và dấu chấm!"
            )

    def set_puzzle(self, chuoi_de):
        self.kiem_tra_chuoi_de(chuoi_de)

        bang_moi = []

        for i in range(9):
            hang = []

            for j in range(9):
                ky_tu = chuoi_de[i * 9 + j]

                if ky_tu == ".":
                    hang.append(0)
                else:
                    hang.append(int(ky_tu))

            bang_moi.append(hang)

        self.given_board = bang_moi

        self.board = [
            hang.copy() for hang in self.given_board
        ]

        self.solver_cells.clear()
        self.selected_cell = None
        self.user_cells.clear()
        self.last_change = None
        self.guess_cells.clear()
        self.preview = None
        self.update()

    def reset_board(self):
        self.board = [
            hang.copy() for hang in self.given_board
        ]

        self.solver_cells.clear()
        self.selected_cell = None
        self.user_cells.clear()
        self.last_change = None
        self.guess_cells.clear()
        self.preview = None
        self.update()
