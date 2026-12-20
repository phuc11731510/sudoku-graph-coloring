
import sys
from copy import copy
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout,
    QVBoxLayout, QPushButton, QFrame, QLabel, QDialog
)
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QKeySequence, QShortcut

from gui.board_view import BoardView, XemTruocO
from gui.control_panel import ControlPanel
from gui.stats_panel import StatsPanel
from gui.number_pad import NumberPad
from gui.trace_panel import TracePanel
from gui.solver_trace import (
    HistoryEntry,
    SolverTrace,
    TraceView,
    ung_vien_tai_o,
)
from gui.dialogs import ThongBaoDialog
from gui.theme import (
    FocusBangPhimFilter,
    cai_focus_bang_phim,
    nap_icon,
    nap_theme,
)

from sudoku_engine.support.puzzle_bank import PuzzleBank
from sudoku_engine.support.solver_factory import (
    SolverFactory,
    SolverKind
)
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import (
    SearchStats,
    SolveLimits,
    SolveStatus
)
from sudoku_engine.results.step_event import StepKind
from sudoku_engine.support.puzzle_generator import PuzzleGenerator

APP_USER_MODEL_ID = "Sudoku.GraphColoring.Desktop.1"
LICH_SU_BUOC_TOI_DA = 1000
THONG_BAO_KHOA_BAN_CO = (
    "Bàn cờ đang khóa khi giải hoặc xem lại kết quả. "
    "Hãy bấm Reset nếu muốn sửa."
)


@dataclass(slots=True)
class BuocSuaO:
    """Một thao tác sửa ô của người dùng để hoàn tác / làm lại."""

    hang: int
    cot: int
    board_cu: int
    board_moi: int
    given_cu: int
    given_moi: int
    user_cu: bool
    user_moi: bool


@dataclass(slots=True)
class BuocCho:
    """Bước đã chạy trên bộ giải nhưng chưa áp dụng (đang xem trước)."""

    mucs: list[HistoryEntry]
    view: TraceView
    ket_thuc: bool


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
        self.trace_panel = TracePanel()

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

        # The ban co ben trai: ban co + dong su kien / nhanh hien tai
        the_ban_co = QFrame()
        the_ban_co.setObjectName("boardCard")
        layout_ban_co = QVBoxLayout(the_ban_co)
        layout_ban_co.setContentsMargins(12, 12, 12, 12)
        layout_ban_co.setSpacing(8)
        layout_ban_co.addWidget(self.board, 1)
        layout_ban_co.addWidget(self.trace_panel, 0)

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

        # Cot ben phai: bang dieu khien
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

        # Bo giai Sudoku, vet tung buoc va lich su xem lai
        self.solver = None
        self.trace = None
        self.buoc_cho = None
        self.lich_su = []
        self.vi_tri_lich_su = -1

        # Hoan tac / lam lai thao tac sua o cua nguoi dung
        self.lich_su_sua = []
        self.lich_su_lam_lai = []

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
        self.control_panel.btn_giai_toi_cuoi.clicked.connect(
            self.giai_toi_cuoi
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
        self.control_panel.btn_nua_buoc.clicked.connect(
            self.nua_buoc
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

        self.trace_panel.btn_truoc.clicked.connect(
            self.buoc_truoc_lich_su
        )
        self.trace_panel.btn_sau.clicked.connect(
            self.buoc_sau_lich_su
        )

        # Ban co chuyen phim cho MainWindow xu ly tap trung
        self.board.yeuCauNhapSo.connect(self.nhap_so_tu_ban_phim)
        self.board.yeuCauXoa.connect(self.xoa_so_dang_chon)
        self.board.yeuCauLenh.connect(self.xu_ly_lenh_ban_co)

        # Phim tat toan cuc
        self.phim_hoan_tac = QShortcut(
            QKeySequence("Ctrl+Z"), self
        )
        self.phim_hoan_tac.setContext(
            Qt.ShortcutContext.ApplicationShortcut
        )
        self.phim_hoan_tac.activated.connect(self.hoan_tac)
        self.phim_lam_lai = QShortcut(
            QKeySequence("Ctrl+Y"), self
        )
        self.phim_lam_lai.setContext(
            Qt.ShortcutContext.ApplicationShortcut
        )
        self.phim_lam_lai.activated.connect(self.lam_lai)
        self.phim_dat_lai = QShortcut(
            QKeySequence("Ctrl+R"), self
        )
        self.phim_dat_lai.setContext(
            Qt.ShortcutContext.ApplicationShortcut
        )
        self.phim_dat_lai.activated.connect(self.reset_tat_ca)

        # Cong tac hien so ung vien
        self.control_panel.chk_ung_vien.toggled.connect(
            self.cap_nhat_hien_ung_vien
        )
        self.board.hien_ung_vien = self.control_panel.chk_ung_vien.isChecked()

        self._dat_thu_tu_tab()
        self._bo_loc_focus = FocusBangPhimFilter(self)
        cai_focus_bang_phim(self, self._bo_loc_focus)
        self._cap_nhat_nut_dieu_khien()
        self.board.setFocus()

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

    def _dat_thu_tu_tab(self):
        thu_tu = [
            self.btn_an_thong_ke,
            self.board,
            self.trace_panel.btn_truoc,
            self.trace_panel.btn_sau,
            self.control_panel.btn_nua_buoc,
            self.control_panel.btn_step,
            self.control_panel.btn_auto,
            self.control_panel.btn_pause,
            self.control_panel.btn_reset,
            self.control_panel.btn_giai_toi_cuoi,
            self.control_panel.btn_kiem_tra,
        ]
        thu_tu.extend(
            self.number_pad.nut_so[so] for so in range(1, 10)
        )
        thu_tu.append(self.number_pad.btn_xoa_so)
        thu_tu.extend([
            self.control_panel.input_de,
            self.control_panel.btn_nhap_de,
            self.control_panel.combo_do_kho,
            self.control_panel.btn_nap_de_mau,
            self.control_panel.combo_thuat_toan,
            self.control_panel.combo_pha_hoa,
            self.control_panel.chk_ung_vien,
        ])
        for truoc, sau in zip(thu_tu, thu_tu[1:]):
            QWidget.setTabOrder(truoc, sau)

    def _dang_xem_lich_su(self):
        return (
            bool(self.lich_su)
            and 0 <= self.vi_tri_lich_su < len(self.lich_su) - 1
        )

    def _da_ket_thuc_hien_tai(self):
        return (
            self.solver is not None
            and self.solver.isFinished()
            and self.buoc_cho is None
            and not self._dang_xem_lich_su()
        )

    def _cap_nhat_nut_dieu_khien(self):
        dang_tu_dong = self.timer.isActive()
        dang_xem_lai = self._dang_xem_lich_su()
        co_buoc_cho = self.buoc_cho is not None
        da_ket_thuc = self._da_ket_thuc_hien_tai()
        co_the_tien = not da_ket_thuc
        khoa = (self.solver is not None) or dang_tu_dong

        # Nút Half-step bật cả khi đang xem lại lịch sử (bấm sẽ về mốc mới
        # nhất rồi xem trước bước kế tiếp), chỉ tắt khi đang Auto hoặc bộ
        # giải đã kết thúc thật sự (không còn bước chờ để chốt).
        solver_da_xong = (
            self.solver is not None
            and self.solver.isFinished()
            and self.buoc_cho is None
        )
        self.control_panel.btn_nua_buoc.setEnabled(
            not dang_tu_dong and not solver_da_xong
        )
        gia_tri_cho_chot = "true" if co_buoc_cho else "false"
        if self.control_panel.btn_nua_buoc.property("cho_chot") != gia_tri_cho_chot:
            self.control_panel.btn_nua_buoc.setProperty(
                "cho_chot", gia_tri_cho_chot
            )
            style_half = self.control_panel.btn_nua_buoc.style()
            style_half.unpolish(self.control_panel.btn_nua_buoc)
            style_half.polish(self.control_panel.btn_nua_buoc)
        if solver_da_xong:
            goi_y_nua = "Bộ giải đã kết thúc — bấm Reset để làm lại."
        elif co_buoc_cho:
            goi_y_nua = "Bấm lần nữa để thực hiện bước đang xem trước."
        elif dang_xem_lai:
            goi_y_nua = (
                "Về mốc mới nhất và xem trước bước kế tiếp."
            )
        else:
            goi_y_nua = (
                "Xem trước ô sẽ chọn, màu sẽ tô/gỡ và lý do (nửa bước). "
                "Bấm lần nữa hoặc Step để thực hiện."
            )
        self.control_panel.btn_nua_buoc.setToolTip(goi_y_nua)
        self.control_panel.btn_step.setEnabled(
            not dang_tu_dong and co_the_tien
        )
        self.control_panel.btn_auto.setEnabled(
            not dang_tu_dong and co_the_tien
        )
        self.control_panel.btn_pause.setEnabled(dang_tu_dong)
        self.control_panel.btn_giai_toi_cuoi.setEnabled(
            not da_ket_thuc
        )
        self.control_panel.combo_thuat_toan.setEnabled(not khoa)
        self.control_panel.combo_pha_hoa.setEnabled(not khoa)
        self.board.khoa_nhap = khoa

        self.trace_panel.dat_nut_lich_su(
            bool(self.lich_su)
            and self.vi_tri_lich_su > 0
            and not dang_tu_dong
            and not co_buoc_cho,
            bool(self.lich_su)
            and self.vi_tri_lich_su < len(self.lich_su) - 1
            and not dang_tu_dong
            and not co_buoc_cho,
        )

    def _xoa_trang_thai_giai(self):
        self.timer.stop()
        self.solver = None
        self.trace = None
        self.buoc_cho = None
        self.lich_su = []
        self.vi_tri_lich_su = -1
        self._xoa_lich_su_sua()
        self.board.last_change = None
        self.board.guess_cells.clear()
        self.board.preview = None
        self.board.update()
        self.stats_panel.reset_thong_ke()
        self.trace_panel.dat_ban_dau()
        self._cap_nhat_nut_dieu_khien()

    def _dat_nhap_de_tay(self, bat):
        self.nhap_de_tay = bool(bat)
        self.board.che_do_nhap_de = self.nhap_de_tay
        self.board.update()

    def _chuoi_de_goc(self):
        bang = [hang.copy() for hang in self.board.given_board]
        for hang, cot in self.board.user_cells:
            bang[hang][cot] = self.board.board[hang][cot]
        return "".join(
            "." if so == 0 else str(so)
            for hang in bang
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

    # ------------------------------------------------------------------
    # Hoan tac / lam lai thao tac nhap cua nguoi dung
    # ------------------------------------------------------------------

    def _xoa_lich_su_sua(self):
        self.lich_su_sua.clear()
        self.lich_su_lam_lai.clear()

    def _dat_gia_tri_o(
        self,
        hang,
        cot,
        gia_tri_board,
        gia_tri_given,
        la_nguoi_dung,
    ):
        board_cu = self.board.board[hang][cot]
        given_cu = self.board.given_board[hang][cot]
        user_cu = (hang, cot) in self.board.user_cells
        user_moi = bool(la_nguoi_dung)
        if (board_cu, given_cu, user_cu) == (
            gia_tri_board,
            gia_tri_given,
            user_moi,
        ):
            return False

        self.board.board[hang][cot] = gia_tri_board
        self.board.given_board[hang][cot] = gia_tri_given
        if user_moi:
            self.board.user_cells.add((hang, cot))
        else:
            self.board.user_cells.discard((hang, cot))
        self.board.update()
        self.lich_su_sua.append(
            BuocSuaO(
                hang,
                cot,
                board_cu,
                gia_tri_board,
                given_cu,
                gia_tri_given,
                user_cu,
                user_moi,
            )
        )
        self.lich_su_lam_lai.clear()
        return True

    def _ap_dung_buoc_sua(self, buoc, hoan_tac):
        if hoan_tac:
            gia_tri_board = buoc.board_cu
            gia_tri_given = buoc.given_cu
            la_nguoi_dung = buoc.user_cu
        else:
            gia_tri_board = buoc.board_moi
            gia_tri_given = buoc.given_moi
            la_nguoi_dung = buoc.user_moi
        self.board.board[buoc.hang][buoc.cot] = gia_tri_board
        self.board.given_board[buoc.hang][buoc.cot] = gia_tri_given
        if la_nguoi_dung:
            self.board.user_cells.add((buoc.hang, buoc.cot))
        else:
            self.board.user_cells.discard((buoc.hang, buoc.cot))
        self.board.selected_cell = (buoc.hang, buoc.cot)
        self.board.update()

    def hoan_tac(self):
        fw = QApplication.focusWidget()
        if fw is self.control_panel.input_de:
            self.control_panel.input_de.undo()
            return
        if self.board.khoa_nhap:
            self.statusBar().showMessage(
                "Không thể hoàn tác khi bàn cờ đang khóa.",
                2500
            )
            return
        if not self.lich_su_sua:
            self.statusBar().showMessage(
                "Không có thao tác để hoàn tác.",
                2500
            )
            return
        buoc = self.lich_su_sua.pop()
        self.lich_su_lam_lai.append(buoc)
        self._ap_dung_buoc_sua(buoc, True)
        self.statusBar().showMessage(
            "Đã hoàn tác thao tác nhập.",
            2500
        )

    def lam_lai(self):
        fw = QApplication.focusWidget()
        if fw is self.control_panel.input_de:
            self.control_panel.input_de.redo()
            return
        if self.board.khoa_nhap:
            self.statusBar().showMessage(
                "Không thể làm lại khi bàn cờ đang khóa.",
                2500
            )
            return
        if not self.lich_su_lam_lai:
            self.statusBar().showMessage(
                "Không có thao tác để làm lại.",
                2500
            )
            return
        buoc = self.lich_su_lam_lai.pop()
        self.lich_su_sua.append(buoc)
        self._ap_dung_buoc_sua(buoc, False)
        self.statusBar().showMessage(
            "Đã làm lại thao tác nhập.",
            2500
        )

    # ------------------------------------------------------------------
    # Nhap / xoa so bang ban phim hoac bang so
    # ------------------------------------------------------------------

    def xoa_so_dang_chon(self):

        if self.board.khoa_nhap:
            self.statusBar().showMessage(
                THONG_BAO_KHOA_BAN_CO,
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
            self._dat_gia_tri_o(hang, cot, 0, 0, False)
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

        # Kiem tra o co so hay chua
        if self.board.board[hang][cot] == 0:
            self.statusBar().showMessage(
                "Ô này đang trống!",
                2500
            )
            return

        # Xoa so va ghi lich su hoan tac
        self._dat_gia_tri_o(hang, cot, 0, 0, False)
        self.statusBar().showMessage(
            "Đã xóa số thành công!",
            2500
        )

    def nhap_so_tu_ban_phim(self, so):

        if self.board.khoa_nhap:
            self.statusBar().showMessage(
                THONG_BAO_KHOA_BAN_CO,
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
                self._dat_gia_tri_o(hang, cot, 0, 0, False)
                self.statusBar().showMessage(
                    f"Đã xóa số ở hàng {hang + 1}, cột {cot + 1}.",
                    2500
                )
            else:
                self._dat_gia_tri_o(hang, cot, so, so, False)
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

        # Dua so vao o dang chon va ghi lich su hoan tac
        self._dat_gia_tri_o(hang, cot, so, 0, True)
        self.statusBar().showMessage(
            f"Đã nhập số {so} vào hàng {hang + 1}, cột {cot + 1}.",
            2500
        )

    # ------------------------------------------------------------------
    # Xac nhan truoc khi thay doi / xoa trang thai hien tai
    # ------------------------------------------------------------------

    def _co_thay_doi_can_xac_nhan(self):
        if self.solver is not None:
            return True
        if self.board.user_cells:
            return True
        if self.nhap_de_tay and any(
            any(hang) for hang in self.board.given_board
        ):
            return True
        return False

    def _xac_nhan_mat_trang_thai(self, tieu_de, noi_dung, chi_tiet):
        if not self._co_thay_doi_can_xac_nhan():
            return True
        dang_chay = self.timer.isActive()
        if dang_chay:
            self.timer.stop()
            self._cap_nhat_nut_dieu_khien()
        dong_y = ThongBaoDialog.xac_nhan(
            self,
            tieu_de,
            noi_dung,
            chi_tiet,
        )
        if not dong_y and dang_chay:
            self.timer.start()
            self._cap_nhat_nut_dieu_khien()
        return dong_y

    # ------------------------------------------------------------------
    # Nap de / Reset
    # ------------------------------------------------------------------

    def nap_de_mau(self):
        if not self._xac_nhan_mat_trang_thai(
            "Tạo đề mới?",
            "Bàn cờ hiện tại sẽ bị thay thế.",
            "Các số đã nhập, kết quả giải và lịch sử bước hiện tại "
            "sẽ bị xóa. Bạn có muốn tiếp tục?",
        ):
            return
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

        if chuoi_de:
            try:
                self.board.kiem_tra_chuoi_de(chuoi_de)
            except ValueError as loi:
                ThongBaoDialog.canh_bao(
                    self,
                    "Lỗi nhập đề",
                    "Đề nhập vào không hợp lệ.",
                    f"{loi} Cần nhập đúng 81 ký tự: số 0–9 cho ô đã điền "
                    "và dấu chấm (.) cho ô trống."
                )
                return

        if not self._xac_nhan_mat_trang_thai(
            "Thay thế bàn cờ?",
            "Bàn cờ hiện tại sẽ bị thay thế.",
            "Các số đã nhập, kết quả giải và lịch sử bước hiện tại "
            "sẽ bị xóa. Bạn có muốn tiếp tục?",
        ):
            return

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

        self.board.set_puzzle(chuoi_de)
        self._xoa_trang_thai_giai()
        self._dat_nhap_de_tay(False)

    def reset_tat_ca(self):
        if not self._xac_nhan_mat_trang_thai(
            "Đặt lại bàn cờ?",
            "Bàn cờ sẽ quay về đề hiện tại.",
            "Bộ giải, thống kê, lịch sử bước và các số người dùng đã nhập "
            "sẽ bị xóa. Các số của đề (kể cả nhập tay) được giữ lại.",
        ):
            return
        self._xoa_trang_thai_giai()
        self.board.reset_board()

    # ------------------------------------------------------------------
    # Vòng chạy bộ giải, dòng sự kiện và lịch sử xem lại
    # ------------------------------------------------------------------

    @staticmethod
    def _board_bytes_tu_bang(bang):
        return bytes(so for hang in bang for so in hang)

    @staticmethod
    def _bang_tu_du_lieu(du_lieu):
        return [
            list(du_lieu[i * 9:(i + 1) * 9])
            for i in range(9)
        ]

    def _solver_cells_tu_board_bytes(self, du_lieu):
        return {
            (i // 9, i % 9)
            for i in range(81)
            if self.board.given_board[i // 9][i % 9] == 0
            and (i // 9, i % 9) not in self.board.user_cells
            and du_lieu[i] != 0
        }

    def _khoi_tao_trace_va_lich_su(self, loai, ten_thuat_toan):
        la_quay_lui = loai in (
            SolverKind.PLAIN_BACKTRACKING,
            SolverKind.DSATUR_BACKTRACKING,
        )
        self.trace = SolverTrace(la_quay_lui, ten_thuat_toan)
        self._xoa_lich_su_sua()
        self.lich_su = []
        self.vi_tri_lich_su = 0
        view = self.trace.view_ban_dau()
        self.lich_su.append(
            HistoryEntry(
                self._board_bytes_tu_bang(self.board.board),
                SearchStats(),
                view,
            )
        )
        self.trace_panel.cap_nhat(view, False, False)

    def _them_muc_lich_su(self, muc):
        self.lich_su.append(muc)
        if len(self.lich_su) > LICH_SU_BUOC_TOI_DA:
            self.lich_su.pop(0)
        self.vi_tri_lich_su = len(self.lich_su) - 1

    def _hien_thi_muc_lich_su(self, vi_tri):
        if not self.lich_su:
            return
        vi_tri = max(0, min(vi_tri, len(self.lich_su) - 1))
        self.vi_tri_lich_su = vi_tri
        muc = self.lich_su[vi_tri]

        self.board.preview = None
        self.board.board = self._bang_tu_du_lieu(muc.board)
        self.board.solver_cells = self._solver_cells_tu_board_bytes(
            muc.board
        )
        self.board.guess_cells = {
            (khung.hang, khung.cot)
            for khung in muc.view.khung
            if khung.la_doan and khung.mau != 0
        }
        self.board.last_change = muc.view.thay_doi
        self.board.update()

        dang_xem_lai = self._dang_xem_lich_su()
        self.trace_panel.cap_nhat(muc.view, dang_xem_lai, False)

        if self.solver is None:
            trang_thai = "Chưa bắt đầu"
        elif self.solver.isFinished() and not dang_xem_lai:
            trang_thai = self._mo_ta_ket_qua(
                self.solver.result().status
            )[0]
        elif dang_xem_lai:
            trang_thai = "Đang xem lại"
        else:
            trang_thai = "Đang giải"

        self.stats_panel.cap_nhat(
            muc.stats,
            len(self.board.solver_cells),
            trang_thai,
        )
        self._cap_nhat_nut_dieu_khien()

    def _tao_muc_lich_su(self, event, board_truoc, stats_truoc):
        stats_sau = copy(self.solver.stats())
        mang_mau = self.solver.board().colorArray()
        board_sau_bang = self._bang_tu_du_lieu(mang_mau)
        trang_thai = (
            self.solver.result().status
            if self.solver.isFinished()
            else None
        )
        view = self.trace.ghi_nhan(
            event,
            board_truoc,
            stats_truoc,
            stats_sau,
            trang_thai,
        )
        return HistoryEntry(
            self._board_bytes_tu_bang(board_sau_bang),
            copy(stats_sau),
            view,
        )

    def _dam_bao_solver(self):
        """Tạo bộ giải + trace + mốc ban đầu nếu chưa có; trả False nếu đề sai."""
        if self.solver is not None:
            return True
        if self.nhap_de_tay:
            self._dat_nhap_de_tay(False)
        puzzle = Puzzle.fromString(self._chuoi_de_goc())
        loai = self.control_panel.combo_thuat_toan.currentData()
        pha_hoa = self.control_panel.combo_pha_hoa.currentData()
        bo_giai = SolverFactory.create(loai, pha_hoa)
        bo_giai.begin(puzzle, SolveLimits.defaults())
        if bo_giai.board() is None:
            self._xoa_trang_thai_giai()
            ThongBaoDialog.canh_bao(
                self,
                "Đề Sudoku không hợp lệ",
                "Các ô cho sẵn đang mâu thuẫn với luật Sudoku.",
                "Hãy kiểm tra lại các số trùng trong cùng hàng, "
                "cột hoặc khối 3×3."
            )
            return False
        self.solver = bo_giai
        self._khoi_tao_trace_va_lich_su(
            loai,
            self.control_panel.combo_thuat_toan.currentText(),
        )
        return True

    def _tao_buoc_cho(self):
        """Chạy sự kiện kế tiếp trên bộ giải nhưng chưa đưa lên bàn cờ."""
        board_truoc = [hang.copy() for hang in self.board.board]
        stats_truoc = copy(self.solver.stats())
        event = self.solver.step()
        mucs = [
            self._tao_muc_lich_su(event, board_truoc, stats_truoc)
        ]

        # Quay lui phát SOLUTION_FOUND rồi mới FINISHED: gom cả hai vào
        # cùng một lần bấm để chốt kết quả ngay, không cần bấm thêm lần nữa.
        if (
            event.kind == StepKind.SOLUTION_FOUND
            and not self.solver.isFinished()
        ):
            board_truoc_2 = self._bang_tu_du_lieu(
                self.solver.board().colorArray()
            )
            stats_truoc_2 = copy(self.solver.stats())
            event_2 = self.solver.step()
            mucs.append(
                self._tao_muc_lich_su(
                    event_2, board_truoc_2, stats_truoc_2
                )
            )

        self.buoc_cho = BuocCho(
            mucs=mucs,
            view=mucs[0].view,
            ket_thuc=self.solver.isFinished(),
        )

    def _tao_xem_truoc(self, view):
        if view.thay_doi is not None:
            loai, hang, cot, mau = view.thay_doi
            if loai == "assign":
                return XemTruocO(
                    "assign", hang, cot, mau, view.ung_vien
                )
            return XemTruocO("unassign", hang, cot, mau)
        if view.nhan_loai == "deadend":
            cac_o = []
            for i in range(9):
                for j in range(9):
                    if (
                        self.board.board[i][j] == 0
                        and not ung_vien_tai_o(
                            self.board.board, i, j
                        )
                    ):
                        cac_o.append((i, j))
            if cac_o:
                return XemTruocO(
                    "blocked", o_ket=tuple(cac_o)
                )
        return XemTruocO("finish")

    def _hien_thi_buoc_cho(self):
        cho = self.buoc_cho
        if cho is None:
            return
        self.board.preview = self._tao_xem_truoc(cho.view)
        self.board.last_change = None
        self.board.update()
        self.trace_panel.cap_nhat(cho.view, False, True)
        if self.lich_su:
            muc = self.lich_su[self.vi_tri_lich_su]
            self.stats_panel.cap_nhat(
                muc.stats,
                len(self.board.solver_cells),
                "Đang xem trước",
            )
        self._cap_nhat_nut_dieu_khien()
        self.statusBar().showMessage(
            "Đang xem trước — bấm Half-step lần nữa hoặc Step để thực hiện.",
            5000,
        )

    def _hien_thong_bao_ket_thuc(self):
        if self.solver is None:
            return
        ket_qua = self.solver.result()
        nhan, mo_ta = self._mo_ta_ket_qua(ket_qua.status)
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
            f"Số nút: {ket_qua.stats.nodes} · "
            f"Số lần lùi: {ket_qua.stats.backtracks}"
        )

    def _hoan_tat_buoc_cho(self):
        cho = self.buoc_cho
        if cho is None:
            return
        self.buoc_cho = None
        self.board.preview = None
        for muc in cho.mucs:
            self._them_muc_lich_su(muc)
        if cho.ket_thuc:
            self.timer.stop()
        self._hien_thi_muc_lich_su(len(self.lich_su) - 1)
        if cho.ket_thuc:
            self.timer.stop()
            self._hien_thong_bao_ket_thuc()

    def nua_buoc(self):
        """Half-step: lần 1 xem trước, lần 2 chốt bước đang xem trước.

        Nếu đang xem lại lịch sử (solver chưa kết thúc) thì trước tiên
        quay về mốc mới nhất rồi xem trước bước kế tiếp.
        """
        try:
            if self.timer.isActive():
                return
            if (
                self.solver is not None
                and self.solver.isFinished()
                and self.buoc_cho is None
            ):
                return
            if self.buoc_cho is not None:
                self._hoan_tat_buoc_cho()
                return
            if self._dang_xem_lich_su():
                self._hien_thi_muc_lich_su(len(self.lich_su) - 1)
            if self._da_ket_thuc_hien_tai():
                return
            if not self._dam_bao_solver():
                return
            if self.solver.isFinished():
                return
            self._tao_buoc_cho()
            if self.buoc_cho is not None:
                self._hien_thi_buoc_cho()
        except Exception as loi:
            self._xoa_trang_thai_giai()
            ThongBaoDialog.loi(
                self,
                "Lỗi giải Sudoku",
                "Đã xảy ra lỗi trong quá trình giải.",
                str(loi)
            )

    def buoc_tiep_theo(self):
        """Step: thực hiện bước đang xem trước; nếu chưa có thì chuẩn bị trước."""
        try:
            # Đang xem lại lịch sử: đi tiếp trong lịch sử đã ghi
            if self._dang_xem_lich_su():
                self._hien_thi_muc_lich_su(self.vi_tri_lich_su + 1)
                return

            if self.buoc_cho is not None:
                self._hoan_tat_buoc_cho()
                return

            if self._da_ket_thuc_hien_tai():
                return
            if not self._dam_bao_solver():
                return
            if self.solver.isFinished():
                return

            # Chưa có xem trước: chuẩn bị nửa bước, chưa tô ngay
            self._tao_buoc_cho()
            if self.buoc_cho is not None:
                self._hien_thi_buoc_cho()

        except Exception as loi:
            self._xoa_trang_thai_giai()
            ThongBaoDialog.loi(
                self,
                "Lỗi giải Sudoku",
                "Đã xảy ra lỗi trong quá trình giải.",
                str(loi)
            )

    def _buoc_day_du(self):
        """Một bước đầy đủ không dừng ở xem trước (dùng cho Auto)."""
        if self.buoc_cho is not None:
            self._hoan_tat_buoc_cho()
            return
        if not self._dam_bao_solver():
            return
        if self.solver.isFinished():
            return
        self._tao_buoc_cho()
        if self.buoc_cho is not None:
            self._hoan_tat_buoc_cho()

    def buoc_truoc_lich_su(self):
        if self.timer.isActive() or self.buoc_cho is not None:
            return
        if not self.lich_su or self.vi_tri_lich_su <= 0:
            return
        self._hien_thi_muc_lich_su(self.vi_tri_lich_su - 1)

    def buoc_sau_lich_su(self):
        if self.timer.isActive() or self.buoc_cho is not None:
            return
        if (
            not self.lich_su
            or self.vi_tri_lich_su >= len(self.lich_su) - 1
        ):
            return
        self._hien_thi_muc_lich_su(self.vi_tri_lich_su + 1)

    def giai_toi_cuoi(self):
        """Chạy nhanh toàn bộ bộ giải đang chọn bằng solve() để xem thống kê."""
        self.timer.stop()
        try:
            self.buoc_cho = None
            self.board.preview = None
            if self.nhap_de_tay:
                self._dat_nhap_de_tay(False)
            puzzle = Puzzle.fromString(self._chuoi_de_goc())
            loai = self.control_panel.combo_thuat_toan.currentData()
            pha_hoa = self.control_panel.combo_pha_hoa.currentData()
            bo_giai = SolverFactory.create(loai, pha_hoa)
            ket_qua = bo_giai.solve(puzzle, SolveLimits.defaults())

            if ket_qua.status == SolveStatus.INVALID_PUZZLE:
                self._xoa_trang_thai_giai()
                ThongBaoDialog.canh_bao(
                    self,
                    "Đề Sudoku không hợp lệ",
                    "Các ô cho sẵn đang mâu thuẫn với luật Sudoku.",
                    "Hãy kiểm tra lại các số trùng trong cùng hàng, "
                    "cột hoặc khối 3×3."
                )
                return

            self._xoa_lich_su_sua()
            self.solver = bo_giai
            la_quay_lui = loai in (
                SolverKind.PLAIN_BACKTRACKING,
                SolverKind.DSATUR_BACKTRACKING,
            )
            self.trace = SolverTrace(
                la_quay_lui,
                self.control_panel.combo_thuat_toan.currentText(),
            )
            self.lich_su = []
            self.vi_tri_lich_su = -1

            du_lieu = bo_giai.board().colorArray()
            self.board.board = self._bang_tu_du_lieu(du_lieu)
            self.board.solver_cells = self._solver_cells_tu_board_bytes(
                bytes(du_lieu)
            )
            self.board.guess_cells.clear()
            self.board.last_change = None
            self.board.preview = None
            self.board.update()

            view = self.trace.view_ket_qua_nhanh(ket_qua)
            self.trace_panel.cap_nhat(view, False, False)
            self.trace_panel.dat_nut_lich_su(False, False)

            nhan, _ = self._mo_ta_ket_qua(ket_qua.status)
            self.stats_panel.cap_nhat(
                ket_qua.stats,
                len(self.board.solver_cells),
                nhan,
            )
            self._cap_nhat_nut_dieu_khien()

            if not self.stats_window.isVisible():
                self.an_hien_thong_ke()

            thoi_gian_ms = ket_qua.elapsedNanos / 1_000_000.0
            self.statusBar().showMessage(
                f"Finish: {nhan} · {ket_qua.stats.nodes} nút · "
                f"{ket_qua.stats.backtracks} lần lùi · "
                f"{thoi_gian_ms:.2f} ms.",
                6000
            )

        except Exception as loi:
            self._xoa_trang_thai_giai()
            ThongBaoDialog.loi(
                self,
                "Lỗi giải Sudoku",
                "Không thể giải tới cuối.",
                str(loi)
            )

    # ------------------------------------------------------------------
    # Auto / Pause / phim tat
    # ------------------------------------------------------------------

    def bat_tu_dong(self):
        if self._da_ket_thuc_hien_tai():
            return

        if self.nhap_de_tay:
            self._dat_nhap_de_tay(False)
        self.timer.start()
        self._cap_nhat_nut_dieu_khien()

    def tam_dung(self):
        self.timer.stop()
        self._cap_nhat_nut_dieu_khien()

    def chay_tu_dong(self):
        try:
            if self.buoc_cho is not None:
                self._hoan_tat_buoc_cho()
            elif self._dang_xem_lich_su():
                self._hien_thi_muc_lich_su(self.vi_tri_lich_su + 1)
            else:
                self._buoc_day_du()
        except Exception as loi:
            self._xoa_trang_thai_giai()
            ThongBaoDialog.loi(
                self,
                "Lỗi giải Sudoku",
                "Đã xảy ra lỗi trong quá trình giải.",
                str(loi)
            )

        if self.solver is None or self._da_ket_thuc_hien_tai():
            self.tam_dung()

    def xu_ly_esc(self):
        if self.timer.isActive():
            self.tam_dung()
            return
        if self.board.selected_cell is not None:
            self.board.selected_cell = None
            self.board.update()

    def xu_ly_lenh_ban_co(self, lenh):
        if lenh == "esc":
            self.xu_ly_esc()
        elif lenh == "step":
            if self.control_panel.btn_step.isEnabled():
                self.buoc_tiep_theo()
        elif lenh == "auto":
            if self.control_panel.btn_auto.isEnabled():
                self.bat_tu_dong()
        elif lenh == "pause":
            if self.control_panel.btn_pause.isEnabled():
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


if __name__ == "__main__":
    dat_app_user_model_id()
    app = QApplication(sys.argv)
    app.setApplicationName("Sudoku - Graph Coloring")
    app.setWindowIcon(nap_icon())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
