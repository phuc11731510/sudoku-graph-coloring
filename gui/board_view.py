
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor, QFont, QBrush
from PySide6.QtCore import Qt, QRectF


class BoardView(QWidget):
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

        # Cac o duoc chuong trinh goi y
        self.hint_cells = set()

        # Bang mau cho 9 gia tri Sudoku
        self.bang_mau = {
            1: "#FADBD8",
            2: "#FDEBD0",
            3: "#FCF3CF",
            4: "#D5F5E3",
            5: "#D6EAF8",
            6: "#D6DBDF",
            7: "#E8DAEF",
            8: "#D4E6F1",
            9: "#F5CBA7"
        }

        # Bat/tat hien thi so ung vien trong cac o trong
        self.hien_ung_vien = False

        # Cac o do nguoi dung nhap
        self.user_cells = set()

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

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        # Mau nen toan bo khu vuc
        painter.fillRect(
            self.rect(),
            QColor("#F4F6FA")
        )

        # Tinh kich thuoc ban co
        kich_thuoc = min(
            self.width(),
            self.height()
        ) * 0.90

        o = kich_thuoc / 9

        x = (self.width() - kich_thuoc) / 2
        y = (self.height() - kich_thuoc) / 2

        # Ve nen trang cua ban co
        ban_co = QRectF(
            x, y, kich_thuoc, kich_thuoc
        )

        painter.fillRect(
            ban_co,
            QColor("#FFFFFF")
        )
        # Tim cac o co so bi trung
        cac_o_loi = self.tim_o_trung()

        # Lay gia tri o dang chon
        so_dang_chon = None

        if self.selected_cell is not None:
            hang_chon, cot_chon = self.selected_cell
            so_dang_chon = self.board[hang_chon][cot_chon]

        # Ve mau nen cac o
        for i in range(9):
            for j in range(9):

                x_o = x + j * o
                y_o = y + i * o

                o_vuong = QRectF(
                    x_o, y_o, o, o
                )

                gia_tri = self.board[i][j]

                # Mac dinh nen trang
                mau_nen = QColor("#FFFFFF")

                # To mau theo gia tri Sudoku
                if gia_tri != 0:
                    mau_nen = QColor(
                        self.bang_mau[gia_tri]
                    )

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
                        mau_nen = QColor("#E8F0FE")

                # O do thuat toan dien
                if (i, j) in self.solver_cells:
                    mau_nen = QColor("#DDF2E1")

                # O duoc goi y
                if (i, j) in self.hint_cells:
                    mau_nen = QColor("#FFF0B3")

                # Cac o cung so voi o dang chon: to vang ro
                if (
                    self.selected_cell != (i, j)
                    and so_dang_chon not in (None, 0)
                    and gia_tri == so_dang_chon
                ):
                    mau_nen = QColor("#FFE082")

                # O dang duoc chon
                if self.selected_cell == (i, j):
                    mau_nen = QColor("#A8C7FA")

                # O co so bi trung - uu tien mau do
                if (i, j) in cac_o_loi:
                    mau_nen = QColor("#862626")

                painter.fillRect(
                    o_vuong,
                    mau_nen
                )

        # Ve cac con so
        for i in range(9):
            for j in range(9):

                gia_tri = self.board[i][j]

                if gia_tri == 0:
                    continue

                o_vuong = QRectF(
                    x + j * o,
                    y + i * o,
                    o,
                    o
                )

                # Phan biet o dang chon, cung so, so bo giai va so goi y
                cung_so = (
                    so_dang_chon not in (None, 0)
                    and gia_tri == so_dang_chon
                )

                if self.selected_cell == (i, j):
                    mau_chu = QColor("#0B2545")
                    do_dam = QFont.Weight.Bold
                elif cung_so:
                    mau_chu = QColor("#1F2937")
                    do_dam = QFont.Weight.Bold
                elif (i, j) in self.solver_cells:
                    mau_chu = QColor("#16834A")
                    do_dam = QFont.Weight.Medium
                elif (i, j) in self.hint_cells:
                    mau_chu = QColor("#92400E")
                    do_dam = QFont.Weight.Medium
                else:
                    mau_chu = QColor("#263238")
                    do_dam = QFont.Weight.Bold

                phong_chu = max(
                    12, int(o * 0.40)
                )

                font = QFont("Arial", phong_chu)
                font.setWeight(do_dam)

                painter.setFont(font)
                painter.setPen(mau_chu)

                painter.drawText(
                    o_vuong,
                    Qt.AlignmentFlag.AlignCenter,
                    str(gia_tri)
                )

        # Ve cac so ung vien trong cac o trong (chi khi bat)
        if self.hien_ung_vien:
            ung_vien = self._tinh_ung_vien()
            phong_chu_ung_vien = max(7, int(o * 0.19))
            font_ung_vien = QFont("Arial", phong_chu_ung_vien)
            painter.setFont(font_ung_vien)
            painter.setPen(QColor("#475569"))

            le = o * 0.06
            kich_thuoc_con = (o - 2 * le) / 3

            for i in range(9):
                for j in range(9):
                    cac_so = ung_vien[i][j]
                    if not cac_so:
                        continue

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
                        painter.drawText(
                            o_con,
                            Qt.AlignmentFlag.AlignCenter,
                            str(so)
                        )

        # Ve duong ke ban co
        for i in range(10):

            if i % 3 == 0:
                pen = QPen(
                    QColor("#344054"),
                    2.5
                )
            else:
                pen = QPen(
                    QColor("#D0D5DD"),
                    1
                )

            painter.setPen(pen)

            # Duong ngang
            painter.drawLine(
                int(x),
                int(y + i * o),
                int(x + kich_thuoc),
                int(y + i * o)
            )

            # Duong doc
            painter.drawLine(
                int(x + i * o),
                int(y),
                int(x + i * o),
                int(y + kich_thuoc)
            )

        # Ve vien o dang chon
        if self.selected_cell is not None:
            hang_chon, cot_chon = self.selected_cell
            vien = QRectF(
                x + cot_chon * o + 1.5,
                y + hang_chon * o + 1.5,
                o - 3,
                o - 3
            )
            painter.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            painter.setPen(QPen(QColor("#2563EB"), 2))
            painter.drawRect(vien)

        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:

            kich_thuoc = min(
                self.width(),
                self.height()
            ) * 0.90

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
                self.selected_cell = (hang, cot)
            else:
                self.selected_cell = None

            # Cho phep ban co nhan phim
            self.setFocus()
            self.update()

    def keyPressEvent(self, event):

        # Khong cho sua ban co khi bo giai dang chay
        if self.khoa_nhap:
            return

        # Neu chua chon o thi khong lam gi
        if self.selected_cell is None:
            return

        hang, cot = self.selected_cell

        # Khong cho sua o co san trong de
        if self.given_board[hang][cot] != 0:
            return

        # Khong cho sua o do thuat toan da dien
        if (hang, cot) in self.solver_cells:
            return
        # Khong cho sua o da duoc goi y
        if (hang, cot) in self.hint_cells:
            return

        phim = event.key()

        # Nhap so tu 1 den 9
        if Qt.Key.Key_1 <= phim <= Qt.Key.Key_9:

            gia_tri = phim - Qt.Key.Key_0

            self.board[hang][cot] = gia_tri
            self.user_cells.add((hang, cot))

            self.update()

        # Xoa so da nhap
        elif phim in (
            Qt.Key.Key_Backspace,
            Qt.Key.Key_Delete
        ):

            self.board[hang][cot] = 0
            self.user_cells.discard((hang, cot))

            self.update()

        else:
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

    def set_puzzle(self, chuoi_de):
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
        self.hint_cells.clear()
        self.update()

    def reset_board(self):
        self.board = [
            hang.copy() for hang in self.given_board
        ]

        self.solver_cells.clear()
        self.selected_cell = None
        self.user_cells.clear()
        self.hint_cells.clear()
        self.update()
