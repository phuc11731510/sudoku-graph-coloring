
import sys
import random
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow,
    QWidget, QHBoxLayout, QVBoxLayout,
    QMessageBox , QPushButton
)
from PySide6.QtCore import QTimer

from gui.board_view import BoardView
from gui.control_panel import ControlPanel
from gui.stats_panel import StatsPanel
from gui.number_pad import NumberPad

from sudoku_engine.support.puzzle_bank import PuzzleBank
from sudoku_engine.support.solver_factory import (
    SolverFactory,
    SolverKind
)
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import (
    SolveLimits,
    SolveStatus
)
from sudoku_engine.support.puzzle_generator import (
    PuzzleGenerator,
    Difficulty
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sudoku - Graph Coloring")
        self.resize(1100, 750)

        # Widget chinh
        widget_chinh = QWidget()
        layout_chinh = QHBoxLayout()

       
        self.board = BoardView()
        self.control_panel = ControlPanel()
        self.number_pad = NumberPad()

        # Nap danh sach thuat toan
        self.control_panel.combo_thuat_toan.clear()

        for loai in SolverFactory.allKinds():
            ten = SolverFactory.displayName(loai)

            self.control_panel.combo_thuat_toan.addItem(
            ten,
            loai
            )

        # Cap nhat o chon kieu pha hoa theo thuat toan dang chon
        self.control_panel.combo_thuat_toan.currentIndexChanged.connect(
            self.cap_nhat_tuy_chon_pha_hoa
        )
        self.cap_nhat_tuy_chon_pha_hoa()

        # Bang thong ke
        self.stats_panel = StatsPanel()

        # Trang thai ban dau: bang thong ke dang an
        self.thong_ke_dang_mo = False

        # An bang thong ke khi khoi dong chuong trinh
        self.stats_panel.hide()

        # Tao thanh chua nut ba gach
        thanh_thong_ke = QWidget()
        layout_thanh_thong_ke = QHBoxLayout()

        layout_thanh_thong_ke.setContentsMargins(0, 5, 0, 5)

        # Tao nut ba gach
        self.btn_an_thong_ke = QPushButton("☰")
        self.btn_an_thong_ke.setFixedSize(40, 35)
        self.btn_an_thong_ke.setToolTip("Ẩn/hiện bảng thống kê")

        self.btn_an_thong_ke.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #526BAA;
                font-size: 22px;
                border: none;
                border-radius: 6px;
            }

            QPushButton:hover {
                background-color: #E8EDFF;
            }
        """)

        layout_thanh_thong_ke.addStretch()
        layout_thanh_thong_ke.addWidget(self.btn_an_thong_ke)

        thanh_thong_ke.setLayout(layout_thanh_thong_ke)
        
        
        # ==========================
        # KHU VUC BAN CO VA BAN PHIM
        # ==========================

        khu_vuc_ban_co = QHBoxLayout()
        khu_vuc_ban_co.setSpacing(12)
        khu_vuc_ban_co.setContentsMargins(0, 0, 0, 0)

        # Gioi han chieu rong ban phim
        self.number_pad.setFixedWidth(300)

        # Tao cot giua chua qua trinh giai va ban phim
        cot_giua = QVBoxLayout()
        cot_giua.setSpacing(8)

        # Qua trinh giai nam tren ban phim
        self.control_panel.process_panel.setFixedWidth(300)
        cot_giua.addWidget(self.control_panel.process_panel)

        # Ban phim so nam ben duoi
        cot_giua.addWidget(self.number_pad)

        # Ban co nam ben trai
        khu_vuc_ban_co.addWidget(self.board, 1)

        # Them cot giua vao ben phai ban co
        khu_vuc_ban_co.addLayout(cot_giua, 0)


        # ==========================
        # COT BEN PHAI
        # ==========================

        cot_ben_phai = QVBoxLayout()
        cot_ben_phai.setSpacing(8)

        # Dua thanh thong ke len goc tren ben phai
        cot_ben_phai.addWidget(thanh_thong_ke, 0)

        # Bang thong ke nam ngay ben duoi nut ba gach
        cot_ben_phai.addWidget(self.stats_panel, 2)

        # Tao khoang cach nho truoc bang dieu khien
        cot_ben_phai.addSpacing(15)

        # Bang dieu khien nam phia duoi
        cot_ben_phai.addWidget(self.control_panel, 3)


        # ==========================
        # GHEP CAC KHU VUC
        # ==========================

        layout_chinh.setContentsMargins(12, 12, 12, 12)
        layout_chinh.setSpacing(12)

        # Cum ban co va ban phim chiem dien tich lon
        layout_chinh.addLayout(khu_vuc_ban_co, 4)

        # Cot dieu khien nam ben phai
        layout_chinh.addLayout(cot_ben_phai, 1)

        widget_chinh.setLayout(layout_chinh)
        self.setCentralWidget(widget_chinh)


        # Luu ngan hang de Sudoku
        self.puzzle_bank = None
        self.cac_de_mau = []

        # Bo sinh de theo do kho
        self.puzzle_generator = None

        # Bo giai Sudoku
        self.solver = None

        # Tao bo hen gio cho che do Auto
        self.timer = QTimer(self)

        # Moi 300 mili giay thuc hien mot buoc
        self.timer.setInterval(300)

        # Ket noi bo hen gio voi ham chay tu dong
        self.timer.timeout.connect(self.chay_tu_dong)
    
        # Ket noi nut Reset
        self.control_panel.btn_reset.clicked.connect(
        self.reset_tat_ca
        )

        # Ket noi nut an/hien bang thong ke
        self.btn_an_thong_ke.clicked.connect(
            self.an_hien_thong_ke
        )

        self.control_panel.btn_kiem_tra.clicked.connect(
            self.kiem_tra_ket_qua
        )

        # Ket noi nut Goi y
        self.control_panel.btn_goi_y.clicked.connect(
            self.goi_y_sudoku
        )

        # Ket noi cac nut so
        for so, nut in self.number_pad.nut_so.items():

            nut.clicked.connect(
                lambda checked=False, gia_tri=so:
                self.nhap_so_tu_ban_phim(gia_tri)
            )

        self.number_pad.btn_xoa_so.clicked.connect(
            self.xoa_so_dang_chon
        )
                # Ket noi nut Nap de mau
        self.control_panel.btn_nap_de_mau.clicked.connect(
            self.nap_de_mau
        )

        self.control_panel.btn_nhap_de.clicked.connect(
        self.nhap_de_sudoku
        )

        # Ket noi nut Step
        self.control_panel.btn_step.clicked.connect(
            self.buoc_tiep_theo
        )

        self.control_panel.btn_auto.clicked.connect(
            self.bat_tu_dong
        )

        self.control_panel.btn_pause.clicked.connect(
            self.tam_dung
        )

        # Ket noi nut tao de theo do kho
        self.control_panel.btn_tao_de.clicked.connect(
            self.tao_de_theo_do_kho
        )

        # Ket noi cong tac hien so ung vien
        self.control_panel.chk_ung_vien.toggled.connect(
            self.cap_nhat_hien_ung_vien
        )
        self.board.hien_ung_vien = self.control_panel.chk_ung_vien.isChecked()

        self._cap_nhat_nut_dieu_khien()

    @staticmethod
    def _mo_ta_ket_qua(status):
        return {
            SolveStatus.SOLVED: (
                "Đã giải xong",
                "Đã tìm thấy lời giải."
            ),
            SolveStatus.UNSOLVABLE: (
                "Vô nghiệm",
                "Đã duyệt hết không gian tìm kiếm và kết luận đề vô nghiệm."
            ),
            SolveStatus.STUCK: (
                "Bị kẹt",
                "Bộ giải bị kẹt vì có ô không còn màu hợp lệ."
            ),
            SolveStatus.LIMIT_REACHED: (
                "Chạm giới hạn",
                "Đã chạm giới hạn tìm kiếm trước khi tìm ra lời giải."
            ),
            SolveStatus.INVALID_PUZZLE: (
                "Đề không hợp lệ",
                "Đề Sudoku không hợp lệ."
            )
        }.get(status, (str(status), str(status)))

    def _cap_nhat_nut_dieu_khien(self):
        dang_giai = self.solver is not None and not self.solver.isFinished()
        da_ket_thuc = self.solver is not None and self.solver.isFinished()
        dang_tu_dong = self.timer.isActive()
        khoa_thuat_toan = dang_giai or dang_tu_dong

        self.control_panel.btn_step.setEnabled(
            not da_ket_thuc and not dang_tu_dong
        )
        self.control_panel.btn_auto.setEnabled(
            not da_ket_thuc and not dang_tu_dong
        )
        self.control_panel.btn_pause.setEnabled(dang_tu_dong)
        self.control_panel.combo_thuat_toan.setEnabled(
            not khoa_thuat_toan
        )
        self.control_panel.combo_pha_hoa.setEnabled(
            not khoa_thuat_toan
        )
        self.board.khoa_nhap = khoa_thuat_toan

    def _xoa_trang_thai_giai(self):
        self.timer.stop()
        self.solver = None
        self.stats_panel.reset_thong_ke()
        self._cap_nhat_nut_dieu_khien()

    def _chuoi_de_hien_tai(self):
        return "".join(
            "." if so == 0 else str(so)
            for hang in self.board.board
            for so in hang
        )

    def cap_nhat_hien_ung_vien(self, bat):

        self.board.hien_ung_vien = bat
        self.board.update()

    def cap_nhat_tuy_chon_pha_hoa(self, _chi_so=None):

        # Chi DSATUR moi co luat pha hoa
        loai = self.control_panel.combo_thuat_toan.currentData()
        la_dsatur = loai in (
            SolverKind.DSATUR_BACKTRACKING,
            SolverKind.GREEDY_DSATUR
        )

        self.control_panel.khung_pha_hoa.setVisible(la_dsatur)

    def an_hien_thong_ke(self):

        # Dao trang thai hien thi
        self.thong_ke_dang_mo = not self.thong_ke_dang_mo

        # An hoac hien bang thong ke
        self.stats_panel.setVisible(
            self.thong_ke_dang_mo
        )

    def xoa_so_dang_chon(self):

        if self.board.khoa_nhap:
            self.statusBar().showMessage(
                "Đang giải, không thể sửa bàn cờ. "
                "Hãy bấm Reset nếu muốn sửa.",
                2500
            )
            return

        # Lay o dang duoc chon
        o_dang_chon = self.board.selected_cell

        if o_dang_chon is None:
            self.statusBar().showMessage(
                "Vui lòng chọn ô cần xóa!",
                2500
            )
            return

        hang, cot = o_dang_chon

        # Khong cho xoa o de bai
        if self.board.given_board[hang][cot] != 0:
            self.statusBar().showMessage(
                "Không thể xóa ô đề bài!",
                2500
            )
            return

        # Khong cho xoa o thuat toan da dien
        if (hang, cot) in self.board.solver_cells:
            self.statusBar().showMessage(
                "Không thể xóa ô do thuật toán điền!",
                2500
            )
            return

        # Khong cho xoa o goi y
        if (hang, cot) in self.board.hint_cells:
            self.statusBar().showMessage(
                "Không thể xóa ô đã được gợi ý!",
                2500
            )
            return

        # Kiem tra o co so hay chua
        if self.board.board[hang][cot] == 0:
            self.statusBar().showMessage(
                "Ô này đang trống!",
                2500
            )
            return

        # Xoa so
        self.board.board[hang][cot] = 0

        # Xoa khoi danh sach o nguoi dung da nhap
        self.board.user_cells.discard((hang, cot))

        # Cap nhat giao dien
        self.board.update()

        self.statusBar().showMessage(
            "Đã xóa số thành công!",
            2500
        )

    def nhap_so_tu_ban_phim(self, so):

        if self.board.khoa_nhap:
            self.statusBar().showMessage(
                "Đang giải, không thể sửa bàn cờ. "
                "Hãy bấm Reset nếu muốn sửa.",
                2500
            )
            return

        # Lay o dang duoc chon tren ban Sudoku
        o_dang_chon = self.board.selected_cell

        # Neu chua chon o nao
        if o_dang_chon is None:
            self.statusBar().showMessage(
                "Vui lòng chọn một ô trên bàn Sudoku!",
                2500
            )
            return

        hang, cot = o_dang_chon

        # Khong cho phep sua o de bai ban dau
        if self.board.given_board[hang][cot] != 0:
            self.statusBar().showMessage(
                "Đây là ô đề bài, không thể thay đổi!",
                2500
            )
            return

        # Khong cho phep sua o do thuat toan dien
        if (hang, cot) in self.board.solver_cells:
            self.statusBar().showMessage(
                "Đây là ô do thuật toán điền!",
                2500
            )
            return

        # Khong cho phep sua o duoc goi y
        if (hang, cot) in self.board.hint_cells:
            self.statusBar().showMessage(
                "Đây là ô đã được gợi ý!",
                2500
            )
            return

        # Dua so vao o dang chon
        self.board.board[hang][cot] = so

        # Danh dau day la o do nguoi dung nhap
        self.board.user_cells.add((hang, cot))

        # Cap nhat lai giao dien
        self.board.update()

        # Thong bao
        self.statusBar().showMessage(
            f"Đã nhập số {so} vào hàng {hang + 1}, cột {cot + 1}.",
            2500
        )
        
    def nap_de_mau(self):
        try:
            bank = self.nap_ngan_hang_de()

            # Nap danh sach de neu chua co (ke ca khi ngan hang da doc truoc do)
            if not self.cac_de_mau:
                cac_layer = bank.layers()

                if not cac_layer:
                    raise ValueError("Ngân hàng đề đang trống!")

                self.cac_de_mau = bank.inLayers(
                    cac_layer[0],
                    cac_layer[-1]
                )

            de_duoc_chon = random.choice(self.cac_de_mau)
            chuoi_de = de_duoc_chon.toString()

            self.control_panel.input_de.setText(chuoi_de)
            self.board.set_puzzle(chuoi_de)
            self._xoa_trang_thai_giai()

        except Exception as loi:
            QMessageBox.warning(
                self,
                "Lỗi nạp đề",
                str(loi)
            )

    def nhap_de_sudoku(self):
        chuoi_de = self.control_panel.input_de.text().strip()

        try:
            self.board.set_puzzle(chuoi_de)
        except ValueError as loi:
            QMessageBox.warning(
                self,
                "Lỗi nhập đề",
                str(loi)
            )
            return

        self._xoa_trang_thai_giai()

    def buoc_tiep_theo(self):
        try:
            if self.solver is None:
                puzzle = Puzzle.fromString(self._chuoi_de_hien_tai())
                loai = self.control_panel.combo_thuat_toan.currentData()
                pha_hoa = self.control_panel.combo_pha_hoa.currentData()

                self.solver = SolverFactory.create(loai, pha_hoa)
                self.solver.begin(puzzle, SolveLimits.defaults())

                if self.solver.board() is None:
                    self._xoa_trang_thai_giai()
                    QMessageBox.warning(
                        self,
                        "Lỗi Sudoku",
                        "Đề Sudoku không hợp lệ!"
                    )
                    return

            if not self.solver.isFinished():
                self.solver.step()
                du_lieu = self.solver.board().colorArray()
                self.board.board = [
                    du_lieu[i * 9:(i + 1) * 9]
                    for i in range(9)
                ]
                self.board.solver_cells = {
                    (i // 9, i % 9)
                    for i in range(81)
                    if self.board.given_board[i // 9][i % 9] == 0
                    and (i // 9, i % 9) not in self.board.user_cells
                    and du_lieu[i] != 0
                }
                self.board.update()
                self.stats_panel.cap_nhat(
                    self.solver.stats(),
                    len(self.board.solver_cells),
                    "Đang giải"
                )

            if self.solver.isFinished():
                ket_qua = self.solver.result()
                nhan, mo_ta = self._mo_ta_ket_qua(ket_qua.status)
                self.stats_panel.cap_nhat(
                    self.solver.stats(),
                    len(self.board.solver_cells),
                    nhan
                )
                self.timer.stop()
                self._cap_nhat_nut_dieu_khien()
                QMessageBox.information(
                    self,
                    "Thông báo",
                    "Thuật toán đã kết thúc. " + mo_ta
                )
                return

            self._cap_nhat_nut_dieu_khien()

        except Exception as loi:
            self._xoa_trang_thai_giai()
            QMessageBox.warning(
                self,
                "Lỗi giải Sudoku",
                str(loi)
            )

    def reset_tat_ca(self):
        self._xoa_trang_thai_giai()
        self.board.reset_board()

    def bat_tu_dong(self):
        if self.solver is not None and self.solver.isFinished():
            return

        self.timer.start()
        self._cap_nhat_nut_dieu_khien()

    def tam_dung(self):
        self.timer.stop()
        self._cap_nhat_nut_dieu_khien()

    def chay_tu_dong(self):
        self.buoc_tiep_theo()

        if self.solver is None or self.solver.isFinished():
            self.tam_dung()

    def nap_ngan_hang_de(self):
        # Neu chua doc ngan hang de thi doc
        if self.puzzle_bank is None:

            thu_muc_du_an = Path(__file__).resolve().parent.parent
            duong_dan = (
                thu_muc_du_an / "data" / "puzzle_bank.txt"
            )
            self.puzzle_bank = PuzzleBank.fromFile(
                str(duong_dan)
            )

        return self.puzzle_bank

    
    def kiem_tra_ket_qua(self):

        # Lay bang Sudoku hien tai
        bang = self.board.board

        # Kiem tra con o trong hay khong
        for hang in bang:
            if 0 in hang:
                QMessageBox.information(
                    self,
                    "Chưa hoàn thành",
                    "Bàn cờ vẫn còn ô trống. "
                    "Bạn hãy tiếp tục giải nhé!"
                )
                return

        # Kiem tra cac so co bi trung khong
        cac_o_loi = self.board.tim_o_trung()

        if cac_o_loi:
            QMessageBox.warning(
                self,
                "Sudoku chưa hợp lệ",
                "Bàn cờ đang có các số bị trùng "
                "trong hàng, cột hoặc khối 3x3."
            )
            return

        # Neu du 81 o va khong co so trung
        QMessageBox.information(
            self,
            "Chúc mừng!",
            "Bạn đã giải Sudoku thành công!"
        )

    def goi_y_sudoku(self):
        # Dung tu dong va bo bo giai cu de goi y khong bi ghi de
        self._xoa_trang_thai_giai()

        bang = self.board.board

        if self.board.tim_o_trung():
            QMessageBox.warning(
                self,
                "Sudoku không hợp lệ",
                "Bàn cờ đang có số bị trùng. "
                "Hãy sửa lỗi trước khi gợi ý!"
            )
            return

        if not any(0 in hang for hang in bang):
            QMessageBox.information(
                self,
                "Thông báo",
                "Bàn cờ đã đủ 81 ô, không còn ô trống để gợi ý!"
            )
            return

        try:
            puzzle = Puzzle.fromString(self._chuoi_de_hien_tai())
            bo_giai = SolverFactory.create(
                SolverKind.DSATUR_BACKTRACKING
            )
            ket_qua = bo_giai.solve(
                puzzle,
                SolveLimits.defaults()
            )

            if ket_qua.status != SolveStatus.SOLVED:
                QMessageBox.warning(
                    self,
                    "Không có lời giải",
                    "Chương trình không tìm được lời giải "
                    "cho bàn cờ Sudoku này!"
                )
                return

            loi_giai = ket_qua.firstSolution

            for i in range(9):
                for j in range(9):
                    if self.board.board[i][j] == 0:
                        self.board.board[i][j] = loi_giai[i * 9 + j]
                        self.board.hint_cells.add((i, j))
                        self.board.update()

                        QMessageBox.information(
                            self,
                            "Gợi ý Sudoku",
                            f"Chương trình đã gợi ý ô hàng {i + 1}, "
                            f"cột {j + 1}."
                        )
                        return

        except Exception as loi:
            QMessageBox.warning(
                self,
                "Lỗi gợi ý",
                str(loi)
            )
            
    def tao_de_theo_do_kho(self):

        try:
            # Buoc 1: Lay ngan hang de
            bank = self.nap_ngan_hang_de()

            # Buoc 2: Khoi tao bo sinh de neu chua co
            if self.puzzle_generator is None:
                self.puzzle_generator = PuzzleGenerator(bank)
                
            # Buoc 3: Lay do kho nguoi dung dang chon
            danh_sach_do_kho = [
                Difficulty.EASY,
                Difficulty.MEDIUM,
                Difficulty.HARD,
                Difficulty.EXPERT
            ]

            vi_tri = self.control_panel.combo_do_kho.currentIndex()

            do_kho = danh_sach_do_kho[vi_tri]

            # Buoc 4: Sinh de Sudoku
            de_moi = self.puzzle_generator.generate(do_kho)

            # Buoc 5: Chuyen de thanh chuoi 81 ky tu
            chuoi_de = de_moi.toString()

            # Buoc 6: Dung bo giai cu va dat lai trang thai
            self.control_panel.input_de.setText(chuoi_de)
            self.board.set_puzzle(chuoi_de)
            self._xoa_trang_thai_giai()

            QMessageBox.information(
                self,
                "Tạo đề thành công",
                "Đã tạo đề Sudoku mức độ: "
                + self.control_panel.combo_do_kho.currentText()
            )

        except Exception as loi:

            QMessageBox.warning(
                self,
                "Lỗi tạo đề",
                str(loi)
            )

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
