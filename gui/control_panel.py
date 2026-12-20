from PySide6.QtWidgets import (
    QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QFrame, QLineEdit,
    QCheckBox, QSizePolicy
)
from PySide6.QtCore import Qt

from sudoku_engine.search.vertex_selector import TieBreak
from sudoku_engine.support.puzzle_generator import Difficulty


class ControlPanel(QScrollArea):
    def __init__(self):
        super().__init__()

        self.setObjectName("controlPanel")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.setMinimumWidth(270)

        noi_dung = QWidget()
        noi_dung.setObjectName("controlContent")
        layout = QVBoxLayout(noi_dung)
        layout.setSpacing(10)
        layout.setContentsMargins(18, 18, 18, 18)

        tieu_de = QLabel("ĐIỀU KHIỂN")
        tieu_de.setObjectName("title")
        layout.addWidget(tieu_de)

        duong_ke = QFrame()
        duong_ke.setObjectName("line")
        duong_ke.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(duong_ke)

        self._tao_khu_vuc_nhap_de(layout)
        self._tao_khu_vuc_do_kho(layout)
        self._tao_khu_vuc_thuat_toan(layout)
        self._tao_khu_vuc_hien_thi(layout)

        layout.addStretch()
        self.setWidget(noi_dung)
        self.viewport().setObjectName("controlViewport")

        self.process_panel = self._tao_khu_vuc_qua_trinh()

    # ------------------------------------------------------------------
    # Cac khu vuc trong bang dieu khien
    # ------------------------------------------------------------------

    def _tao_khu_vuc_nhap_de(self, layout):
        nhan_de = QLabel("ĐỀ SUDOKU")
        nhan_de.setObjectName("section")
        layout.addWidget(nhan_de)

        self.input_de = QLineEdit()
        self.input_de.setPlaceholderText(
            "Dán 81 ký tự hoặc để trống để nhập tay..."
        )
        self.input_de.setMaxLength(81)
        layout.addWidget(self.input_de)

        self.btn_nhap_de = QPushButton("Nhập đề Sudoku")
        self.btn_nhap_de.setObjectName("load")
        self.btn_nhap_de.setToolTip(
            "Có chuỗi 81 ký tự: nạp đề từ chuỗi. "
            "Để trống: tạo bàn cờ trống để nhập đề bằng tay."
        )
        layout.addWidget(self.btn_nhap_de)

    def _tao_khu_vuc_do_kho(self, layout):
        nhan_do_kho = QLabel("ĐỘ KHÓ")
        nhan_do_kho.setObjectName("section")
        layout.addWidget(nhan_do_kho)

        self.combo_do_kho = QComboBox()
        self.combo_do_kho.addItem("Dễ", Difficulty.EASY)
        self.combo_do_kho.addItem("Trung bình", Difficulty.MEDIUM)
        self.combo_do_kho.addItem("Khó", Difficulty.HARD)
        self.combo_do_kho.addItem("Chuyên gia", Difficulty.EXPERT)
        self._cho_combo_co_gian(self.combo_do_kho)
        layout.addWidget(self.combo_do_kho)

        goi_y = QLabel(
            "Chọn độ khó rồi bấm NEW GAME để tạo đề mới."
        )
        goi_y.setObjectName("fieldHint")
        goi_y.setWordWrap(True)
        layout.addWidget(goi_y)

        self.btn_nap_de_mau = QPushButton("NEW GAME")
        self.btn_nap_de_mau.setObjectName("load")
        layout.addWidget(self.btn_nap_de_mau)

    def _tao_khu_vuc_thuat_toan(self, layout):
        nhan_thuat_toan = QLabel("THUẬT TOÁN")
        nhan_thuat_toan.setObjectName("section")
        layout.addWidget(nhan_thuat_toan)

        self.combo_thuat_toan = QComboBox()
        self.combo_thuat_toan.addItem("Chưa kết nối thuật toán")
        self._cho_combo_co_gian(self.combo_thuat_toan)
        layout.addWidget(self.combo_thuat_toan)

        self.khung_pha_hoa = QWidget()
        self.khung_pha_hoa.setObjectName("tieBreakBox")
        layout_pha_hoa = QVBoxLayout(self.khung_pha_hoa)
        layout_pha_hoa.setContentsMargins(0, 0, 0, 0)
        layout_pha_hoa.setSpacing(10)

        nhan_pha_hoa = QLabel("KIỂU PHÁ HÒA")
        nhan_pha_hoa.setObjectName("section")
        layout_pha_hoa.addWidget(nhan_pha_hoa)

        self.combo_pha_hoa = QComboBox()
        self.combo_pha_hoa.addItem(
            "Chỉ số nhỏ nhất",
            TieBreak.LOWEST_INDEX
        )
        self.combo_pha_hoa.addItem(
            "Nhiều ô kề chưa tô nhất",
            TieBreak.MOST_UNCOLORED_NEIGHBORS
        )
        self._cho_combo_co_gian(self.combo_pha_hoa)
        layout_pha_hoa.addWidget(self.combo_pha_hoa)

        layout.addWidget(self.khung_pha_hoa)
        self.khung_pha_hoa.setVisible(False)

    def _tao_khu_vuc_hien_thi(self, layout):
        khung_ung_vien = QFrame()
        khung_ung_vien.setObjectName("switchRow")
        bo_cuc = QHBoxLayout(khung_ung_vien)
        bo_cuc.setContentsMargins(12, 10, 10, 10)
        bo_cuc.setSpacing(10)

        nhom_chu = QVBoxLayout()
        nhom_chu.setSpacing(2)

        nhan = QLabel("Hiện số ứng viên")
        nhan.setObjectName("switchLabel")
        nhan.setWordWrap(True)
        nhan.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred
        )
        nhom_chu.addWidget(nhan)

        goi_y = QLabel("Các chữ số còn hợp lệ trong ô trống")
        goi_y.setObjectName("switchHint")
        goi_y.setWordWrap(True)
        goi_y.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred
        )
        nhom_chu.addWidget(goi_y)

        bo_cuc.addLayout(nhom_chu, 1)

        self.nhan_trang_thai_ung_vien = QLabel("Tắt")
        self.nhan_trang_thai_ung_vien.setObjectName("switchState")
        self.nhan_trang_thai_ung_vien.setProperty("bat", "false")
        self.nhan_trang_thai_ung_vien.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.nhan_trang_thai_ung_vien.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed
        )
        bo_cuc.addWidget(
            self.nhan_trang_thai_ung_vien,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )

        self.chk_ung_vien = QCheckBox()
        self.chk_ung_vien.setObjectName("candidateSwitch")
        self.chk_ung_vien.setChecked(False)
        self.chk_ung_vien.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chk_ung_vien.setAccessibleName("Hiện số ứng viên")
        self.chk_ung_vien.setToolTip(
            "Bật/tắt hiển thị các chữ số còn hợp lệ trong ô trống"
        )
        self.chk_ung_vien.toggled.connect(self._cap_nhat_nhan_cong_tac)
        bo_cuc.addWidget(
            self.chk_ung_vien,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(khung_ung_vien)

    def _cho_combo_co_gian(self, combo):
        combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        combo.setMinimumContentsLength(8)
        combo.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

    def _cap_nhat_nhan_cong_tac(self, bat):
        self.nhan_trang_thai_ung_vien.setText("Bật" if bat else "Tắt")
        self.nhan_trang_thai_ung_vien.setProperty(
            "bat",
            "true" if bat else "false"
        )
        style = self.nhan_trang_thai_ung_vien.style()
        style.unpolish(self.nhan_trang_thai_ung_vien)
        style.polish(self.nhan_trang_thai_ung_vien)

    def _tao_khu_vuc_qua_trinh(self):
        process_panel = QWidget()
        process_panel.setObjectName("processPanel")

        layout_qua_trinh = QVBoxLayout(process_panel)
        layout_qua_trinh.setSpacing(8)
        layout_qua_trinh.setContentsMargins(14, 14, 14, 14)

        nhan_dieu_khien = QLabel("QUÁ TRÌNH GIẢI")
        nhan_dieu_khien.setObjectName("section")
        layout_qua_trinh.addWidget(nhan_dieu_khien)

        self.btn_nua_buoc = QPushButton("Half-step")
        self.btn_nua_buoc.setToolTip(
            "Lần 1: xem trước ô sẽ chọn, màu sẽ tô/gỡ và lý do (nửa bước). "
            "Lần 2: thực hiện bước đó."
        )
        self.btn_step = QPushButton("Step")
        self.btn_step.setToolTip(
            "Thực hiện bước đang xem trước. Nếu chưa xem trước, lần bấm "
            "đầu sẽ chuẩn bị xem trước (chưa tô ngay)."
        )
        self.btn_auto = QPushButton("Auto")
        self.btn_auto.setToolTip(
            "Tự chạy các bước đầy đủ (bỏ qua pha xem trước)."
        )
        self.btn_pause = QPushButton("Pause")
        self.btn_reset = QPushButton("Reset")
        self.btn_giai_toi_cuoi = QPushButton("Finish")
        self.btn_giai_toi_cuoi.setToolTip(
            "Chạy bộ giải đang chọn từ đầu đến cuối ngay lập tức "
            "và mở bảng thống kê kết quả."
        )
        self.btn_kiem_tra = QPushButton("Check result")

        self.btn_nua_buoc.setObjectName("halfstep")
        self.btn_step.setObjectName("step")
        self.btn_auto.setObjectName("auto")
        self.btn_pause.setObjectName("pause")
        self.btn_reset.setObjectName("reset")
        self.btn_giai_toi_cuoi.setObjectName("finish")
        self.btn_kiem_tra.setObjectName("check")

        self.btn_nua_buoc.setEnabled(True)
        self.btn_step.setEnabled(True)
        self.btn_auto.setEnabled(True)
        self.btn_pause.setEnabled(False)

        layout_qua_trinh.addWidget(self.btn_nua_buoc)
        layout_qua_trinh.addWidget(self.btn_step)
        layout_qua_trinh.addWidget(self.btn_auto)
        layout_qua_trinh.addWidget(self.btn_pause)
        layout_qua_trinh.addWidget(self.btn_reset)
        layout_qua_trinh.addWidget(self.btn_giai_toi_cuoi)
        layout_qua_trinh.addWidget(self.btn_kiem_tra)

        return process_panel
