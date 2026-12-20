
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout,
    QVBoxLayout, QPushButton, QFrame, QLabel, QDialog
)
from PySide6.QtCore import QTimer, Qt

from gui.board_view import BoardView
from gui.control_panel import ControlPanel
from gui.stats_panel import StatsPanel
from gui.number_pad import NumberPad
from gui.dialogs import ThongBaoDialog
from gui.theme import nap_icon, nap_theme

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
from sudoku_engine.support.puzzle_generator import PuzzleGenerator

APP_USER_MODEL_ID = "Sudoku.GraphColoring.Desktop.1"


def dat_app_user_model_id():
    """Gán AppUserModelID để Windows dùng biểu tượng riêng trên taskbar thay vì icon Python."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            ctypes.c_wchar_p(APP_USER_MODEL_ID)
        )
    except Exception:
        pass


class MainWindow(QMainWindow):
    def __init__(self):
        dat_app_user_model_id()
        super().__init__()

        self.setWindowTitle("Sudoku - Graph Coloring")
        self.resize(1200, 800)
        self.setStyleSheet(nap_theme())

        bieu_tuong = nap_icon()
        self.setWindowIcon(bieu_tuong)
        if QApplication.instance() is not None:
            QApplication.instance().setWindowIcon(bieu_tuong)

        # Khoi tao cac thanh phan giao dien
        self.board = BoardView()
        self.control_panel = ControlPanel()
        self.number_pad = NumberPad()
        self.stats_panel = StatsPanel()

        # Nap danh sach thuat toan
        self.control_panel.combo_thuat_toan.clear()
        for loai in SolverFactory.allKinds():
            self.control_panel.combo_thuat_toan.addItem(
                SolverFactory.displayName(loai),
                loai
            )

        self.control_panel.combo_thuat_toan.currentIndexChanged.connect(
            self.cap_nhat_tuy_chon_pha_hoa
        )
        self.cap_nhat_tuy_chon_pha_hoa()

        # Thanh tieu de
        thanh_tieu_de = QFrame()
        thanh_tieu_de.setObjectName("appHeader")
        layout_tieu_de = QHBoxLayout(thanh_tieu_de)
        layout_tieu_de.setContentsMargins(4, 0, 4, 0)
        layout_tieu_de.setSpacing(12)

        nhan_bieu_tuong = QLabel()
        nhan_bieu_tuong.setObjectName("appIcon")
        nhan_bieu_tuong.setFixedSize(44, 44)
        nhan_bieu_tuong.setPixmap(bieu_tuong.pixmap(44, 44))
        layout_tieu_de.addWidget(nhan_bieu_tuong)

        nhom_ten = QVBoxLayout()
        nhom_ten.setSpacing(2)

        tieu_de = QLabel("Sudoku - Graph Coloring")
        tieu_de.setObjectName("appTitle")
        phu_de = QLabel(
            "Tô màu đồ thị · Quan sát từng bước và so sánh thuật toán"
        )
        phu_de.setObjectName("appSubtitle")
        nhom_ten.addWidget(tieu_de)
        nhom_ten.addWidget(phu_de)
        layout_tieu_de.addLayout(nhom_ten)
        layout_tieu_de.addStretch()

        self.btn_an_thong_ke = QPushButton("☰")
        self.btn_an_thong_ke.setObjectName("menuButton")
        self.btn_an_thong_ke.setFixedSize(42, 38)
        self.btn_an_thong_ke.setToolTip("Ẩn/hiện bảng thống kê")
        layout_tieu_de.addWidget(self.btn_an_thong_ke)

        # The ban co ben trai
        the_ban_co = QFrame()
        the_ban_co.setObjectName("boardCard")
        layout_ban_co = QVBoxLayout(the_ban_co)
        layout_ban_co.setContentsMargins(12, 12, 12, 12)
        layout_ban_co.addWidget(self.board)

        # Cot giua: qua trinh giai + bang chon so
        cot_giua_widget = QWidget()
        cot_giua_widget.setObjectName("middleColumn")
        cot_giua_widget.setFixedWidth(300)
        cot_giua = QVBoxLayout(cot_giua_widget)
        cot_giua.setContentsMargins(0, 0, 0, 0)
        cot_giua.setSpacing(12)

        self.control_panel.process_panel.setFixedWidth(300)
        self.number_pad.setFixedWidth(300)
        cot_giua.addWidget(self.control_panel.process_panel)
        cot_giua.addWidget(self.number_pad)
        cot_giua.addStretch()

        # Cot ben phai: thong ke + bang dieu khien
        cot_ben_phai_widget = QWidget()
        cot_ben_phai_widget.setObjectName("rightColumn")
        cot_ben_phai_widget.setFixedWidth(300)
        cot_ben_phai = QVBoxLayout(cot_ben_phai_widget)
        cot_ben_phai.setContentsMargins(0, 0, 0, 0)
        cot_ben_phai.setSpacing(12)

        the_dieu_khien = QFrame()
        the_dieu_khien.setObjectName("panelCard")
        layout_dieu_khien = QVBoxLayout(the_dieu_khien)
        layout_dieu_khien.setContentsMargins(0, 0, 0, 0)
        layout_dieu_khien.addWidget(self.control_panel)

        cot_ben_phai.addWidget(the_dieu_khien, 1)

        # Noi dung chinh
        noi_dung_chinh = QHBoxLayout()
        noi_dung_chinh.setContentsMargins(0, 0, 0, 0)
        noi_dung_chinh.setSpacing(14)
        noi_dung_chinh.addWidget(the_ban_co, 1)
        noi_dung_chinh.addWidget(cot_giua_widget, 0)
        noi_dung_chinh.addWidget(cot_ben_phai_widget, 0)

        # Widget goc
        widget_chinh = QWidget()
        widget_chinh.setObjectName("appRoot")
        layout_chinh = QVBoxLayout(widget_chinh)
        layout_chinh.setContentsMargins(16, 14, 16, 14)
        layout_chinh.setSpacing(12)
        layout_chinh.addWidget(thanh_tieu_de)
        layout_chinh.addLayout(noi_dung_chinh, 1)
        self.setCentralWidget(widget_chinh)
        self.statusBar().setSizeGripEnabled(False)

        # Cua so nho rieng cho bang thong ke (khong chiem cho bo cuc ben phai)
        self.stats_window = QDialog(self)
        self.stats_window.setObjectName("statsWindow")
        self.stats_window.setWindowTitle("Thống kê thuật toán")
        self.stats_window.setModal(False)
        self.stats_window.setWindowIcon(nap_icon())
        self.stats_window.setWindowFlag(
            Qt.WindowType.WindowContextHelpButtonHint,
            False
        )
        self.stats_window.setStyleSheet(nap_theme())

        bo_cuc_thong_ke = QVBoxLayout(self.stats_window)
        bo_cuc_thong_ke.setContentsMargins(12, 12, 12, 12)
        bo_cuc_thong_ke.addWidget(self.stats_panel)

        self.stats_window.hide()
        self._da_mo_thong_ke = False

        # Ngan hang de va bo sinh de theo do kho
        self.puzzle_bank = None
        self.puzzle_generator = None

        # Che do nhap de bang tay tren ban co trong
        self.nhap_de_tay = False

        # Bo giai Sudoku
        self.solver = None

        # Bo hen gio cho che do Auto
        self.timer = QTimer(self)
        self.timer.setInterval(300)
        self.timer.timeout.connect(self.chay_tu_dong)

        # Ket noi tin hieu cac nut
        self.control_panel.btn_reset.clicked.connect(
            self.reset_tat_ca
        )
        self.btn_an_thong_ke.clicked.connect(
            self.an_hien_thong_ke
        )
        self.control_panel.btn_kiem_tra.clicked.connect(
            self.kiem_tra_ket_qua
        )
        self.control_panel.btn_goi_y.clicked.connect(
            self.goi_y_sudoku
        )

        for so, nut in self.number_pad.nut_so.items():
            nut.clicked.connect(
                lambda checked=False, gia_tri=so:
                self.nhap_so_tu_ban_phim(gia_tri)
            )

        self.number_pad.btn_xoa_so.clicked.connect(
            self.xoa_so_dang_chon
        )
        self.control_panel.btn_nap_de_mau.clicked.connect(
            self.nap_de_mau
        )
        self.control_panel.btn_nhap_de.clicked.connect(
            self.nhap_de_sudoku
        )
        self.control_panel.btn_step.clicked.connect(
            self.buoc_tiep_theo
        )
        self.control_panel.btn_auto.clicked.connect(
            self.bat_tu_dong
        )
        self.control_panel.btn_pause.clicked.connect(
            self.tam_dung
        )

        # Cong tac hien so ung vien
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

    def _dat_nhap_de_tay(self, bat):
        self.nhap_de_tay = bool(bat)
        self.board.che_do_nhap_de = self.nhap_de_tay
        self.board.update()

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
        if self.stats_window.isVisible():
            self.stats_window.hide()
            return

        self.stats_window.adjustSize()
        if not self._da_mo_thong_ke:
            self._da_mo_thong_ke = True
            tam = self.frameGeometry().center()
            self.stats_window.move(
                tam.x() - self.stats_window.width() // 2,
                tam.y() - self.stats_window.height() // 2
            )

        self.stats_window.show()
        self.stats_window.raise_()
        self.stats_window.activateWindow()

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

        # Che do nhap de bang tay: cho phep xoa ca o da ghi thanh de
        if self.nhap_de_tay:
            if self.board.given_board[hang][cot] == 0:
                self.statusBar().showMessage("Ô này đang trống!", 2500)
                return
            self.board.given_board[hang][cot] = 0
            self.board.board[hang][cot] = 0
            self.board.user_cells.discard((hang, cot))
            self.board.update()
            self.statusBar().showMessage(
                "Đã xóa số khỏi đề nhập tay.", 2500
            )
            return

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

        # Che do nhap de bang tay: ghi/xoa truc tiep o cho san
        if self.nhap_de_tay:
            if self.board.given_board[hang][cot] == so:
                # Bam lai dung so cu -> xoa so
                self.board.given_board[hang][cot] = 0
                self.board.board[hang][cot] = 0
                self.board.user_cells.discard((hang, cot))
                self.board.update()
                self.statusBar().showMessage(
                    f"Đã xóa số ở hàng {hang + 1}, cột {cot + 1}.",
                    2500
                )
            else:
                self.board.given_board[hang][cot] = so
                self.board.board[hang][cot] = so
                self.board.user_cells.discard((hang, cot))
                self.board.update()
                self.statusBar().showMessage(
                    f"Đã ghi số {so} vào hàng {hang + 1}, cột {cot + 1}.",
                    2500
                )
            return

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

            if self.puzzle_generator is None:
                self.puzzle_generator = PuzzleGenerator(bank)

            do_kho = self.control_panel.combo_do_kho.currentData()
            de_moi = self.puzzle_generator.generate(do_kho)
            chuoi_de = de_moi.toString()

            self.control_panel.input_de.setText(chuoi_de)
            self.board.set_puzzle(chuoi_de)
            self._xoa_trang_thai_giai()
            self._dat_nhap_de_tay(False)

            self.statusBar().showMessage(
                "Đã tạo đề mới mức độ "
                + self.control_panel.combo_do_kho.currentText() + ".",
                3000
            )

        except Exception as loi:
            ThongBaoDialog.loi(
                self,
                "Lỗi tạo đề",
                "Không thể tạo đề Sudoku mới.",
                str(loi)
            )

    def nhap_de_sudoku(self):
        chuoi_de = self.control_panel.input_de.text().strip()

        if not chuoi_de:
            self.board.set_puzzle("." * 81)
            self._xoa_trang_thai_giai()
            self._dat_nhap_de_tay(True)
            self.statusBar().showMessage(
                "Bàn cờ trống: chọn ô rồi nhập số để nhập đề bằng tay. "
                "Bấm lại đúng số để xóa; bấm Step/Auto để bắt đầu giải.",
                6000
            )
            return

        try:
            self.board.set_puzzle(chuoi_de)
        except ValueError as loi:
            ThongBaoDialog.canh_bao(
                self,
                "Lỗi nhập đề",
                "Đề nhập vào không hợp lệ.",
                f"{loi} Cần nhập đúng 81 ký tự: số 0–9 cho ô đã điền và dấu chấm (.) cho ô trống."
            )
            return

        self._xoa_trang_thai_giai()
        self._dat_nhap_de_tay(False)

    def buoc_tiep_theo(self):
        try:
            if self.solver is None:
                if self.nhap_de_tay:
                    self._dat_nhap_de_tay(False)
                puzzle = Puzzle.fromString(self._chuoi_de_hien_tai())
                loai = self.control_panel.combo_thuat_toan.currentData()
                pha_hoa = self.control_panel.combo_pha_hoa.currentData()

                self.solver = SolverFactory.create(loai, pha_hoa)
                self.solver.begin(puzzle, SolveLimits.defaults())

                if self.solver.board() is None:
                    self._xoa_trang_thai_giai()
                    ThongBaoDialog.canh_bao(
                        self,
                        "Đề Sudoku không hợp lệ",
                        "Các ô cho sẵn đang mâu thuẫn với luật Sudoku.",
                        "Hãy kiểm tra lại các số trùng trong cùng hàng, cột hoặc khối 3×3."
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
                thong_bao = (
                    ThongBaoDialog.thanh_cong
                    if ket_qua.status == SolveStatus.SOLVED
                    else ThongBaoDialog.canh_bao
                )
                thong_bao(
                    self,
                    "Thuật toán đã kết thúc",
                    mo_ta,
                    f"Số nút: {self.solver.stats().nodes} · "
                    f"Số lần lùi: {self.solver.stats().backtracks}"
                )
                return

            self._cap_nhat_nut_dieu_khien()

        except Exception as loi:
            self._xoa_trang_thai_giai()
            ThongBaoDialog.loi(
                self,
                "Lỗi giải Sudoku",
                "Đã xảy ra lỗi trong quá trình giải.",
                str(loi)
            )

    def reset_tat_ca(self):
        self._xoa_trang_thai_giai()
        self.board.reset_board()

    def bat_tu_dong(self):
        if self.solver is not None and self.solver.isFinished():
            return

        if self.nhap_de_tay:
            self._dat_nhap_de_tay(False)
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
        so_o_trong = sum(
            1 for hang in bang for gia_tri in hang if gia_tri == 0
        )
        if so_o_trong > 0:
            ThongBaoDialog.thong_bao(
                self,
                "Chưa hoàn thành",
                "Bàn cờ vẫn còn ô trống.",
                f"Hiện còn {so_o_trong} ô trống. Bạn hãy tiếp tục giải nhé!"
            )
            return

        # Kiem tra cac so co bi trung khong
        cac_o_loi = self.board.tim_o_trung()

        if cac_o_loi:
            ThongBaoDialog.canh_bao(
                self,
                "Sudoku chưa hợp lệ",
                "Bàn cờ đang có các số bị trùng trong hàng, cột hoặc khối 3×3.",
                f"Có {len(cac_o_loi)} ô đang bị trùng số. Hãy sửa các ô được tô đỏ."
            )
            return

        # Neu du 81 o va khong co so trung
        ThongBaoDialog.thanh_cong(
            self,
            "Chúc mừng!",
            "Bạn đã giải Sudoku thành công!",
            "Bàn cờ đủ 81 số và không có hai ô kề nhau nào trùng số."
        )

    def goi_y_sudoku(self):
        # Dung tu dong va bo bo giai cu de goi y khong bi ghi de
        self._xoa_trang_thai_giai()
        self._dat_nhap_de_tay(False)

        bang = self.board.board

        cac_o_loi = self.board.tim_o_trung()
        if cac_o_loi:
            ThongBaoDialog.canh_bao(
                self,
                "Sudoku không hợp lệ",
                "Bàn cờ đang có số bị trùng.",
                f"Có {len(cac_o_loi)} ô trùng số. Hãy sửa lỗi trước khi gợi ý!"
            )
            return

        if not any(0 in hang for hang in bang):
            ThongBaoDialog.thong_bao(
                self,
                "Không còn ô trống",
                "Bàn cờ đã đủ 81 ô.",
                "Không còn ô trống nào để gợi ý."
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
                ThongBaoDialog.canh_bao(
                    self,
                    "Không có lời giải",
                    "Chương trình không tìm được lời giải cho bàn cờ hiện tại.",
                    "Bàn cờ có thể đang xung đột với các số người dùng đã nhập."
                )
                return

            loi_giai = ket_qua.firstSolution

            for i in range(9):
                for j in range(9):
                    if self.board.board[i][j] == 0:
                        self.board.board[i][j] = loi_giai[i * 9 + j]
                        self.board.hint_cells.add((i, j))
                        self.board.update()

                        ThongBaoDialog.thanh_cong(
                            self,
                            "Gợi ý Sudoku",
                            f"Đã điền ô hàng {i + 1}, cột {j + 1} "
                            f"bằng số {loi_giai[i * 9 + j]}.",
                            "Ô gợi ý được tô màu cam nhạt để dễ nhận ra."
                        )
                        return

        except Exception as loi:
            ThongBaoDialog.loi(
                self,
                "Lỗi gợi ý",
                "Không thể thực hiện gợi ý.",
                str(loi)
            )
            
if __name__ == "__main__":
    dat_app_user_model_id()
    app = QApplication(sys.argv)
    app.setApplicationName("Sudoku - Graph Coloring")
    app.setWindowIcon(nap_icon())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
