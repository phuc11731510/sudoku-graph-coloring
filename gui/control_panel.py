
from PySide6.QtWidgets import (
    QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton,
    QComboBox, QFrame, QLineEdit, QCheckBox
)
from PySide6.QtCore import Qt

from sudoku_engine.search.vertex_selector import TieBreak


class ControlPanel(QScrollArea):
    def __init__(self):
        super().__init__()

        # Cau hinh khu vuc cuon
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.setMinimumWidth(270)

        # Widget chua noi dung
        noi_dung = QWidget()
        layout = QVBoxLayout(noi_dung)

        layout.setSpacing(10)
        layout.setContentsMargins(18, 18, 18, 18)

        # Tieu de
        tieu_de = QLabel("ĐIỀU KHIỂN")
        tieu_de.setObjectName("title")
        layout.addWidget (tieu_de)

        

        # Duong phan cach
        duong_ke = QFrame()
        duong_ke.setFrameShape(QFrame.Shape.HLine)
        duong_ke.setObjectName("line")
        layout.addWidget(duong_ke)

        # ==========================
        # NHAP DE SUDOKU
        # ==========================

        nhan_de = QLabel("ĐỀ SUDOKU")
        nhan_de.setObjectName("section")
        layout.addWidget(nhan_de)

        self.input_de = QLineEdit()
        self.input_de.setPlaceholderText(
            "Nhập đề gồm 81 ký tự..."
        )
        self.input_de.setMaxLength(81)
        layout.addWidget(self.input_de)

        self.btn_nap_de_mau = QPushButton("NEW GAME")
        self.btn_nap_de_mau.setObjectName("load")
        layout.addWidget(self.btn_nap_de_mau)

        self.btn_nhap_de = QPushButton("Nhập đề Sudoku")
        self.btn_nhap_de.setObjectName("load")
        layout.addWidget(self.btn_nhap_de)

        # ==========================
        # CHON DO KHO
        # ==========================

        nhan_do_kho = QLabel("ĐỘ KHÓ")
        nhan_do_kho.setObjectName("section")
        layout.addWidget(nhan_do_kho)

        self.combo_do_kho = QComboBox()
        self.combo_do_kho.addItems([
            "Dễ",
            "Trung bình",
            "Khó",
            "Chuyên gia"
        ])
        layout.addWidget(self.combo_do_kho)

        self.btn_tao_de = QPushButton(
            "Độ khó"
        )
        self.btn_tao_de.setObjectName("load")
        layout.addWidget(self.btn_tao_de)

        # ==========================
        # CHON THUAT TOAN
        # ==========================

        nhan_thuat_toan = QLabel("THUẬT TOÁN")
        nhan_thuat_toan.setObjectName("section")
        layout.addWidget(nhan_thuat_toan)

        self.combo_thuat_toan = QComboBox()
        self.combo_thuat_toan.addItem(
            "Chưa kết nối thuật toán"
        )
        layout.addWidget(self.combo_thuat_toan)

        # ==========================
        # CHON KIEU PHA HOA (DSATUR)
        # ==========================

        self.khung_pha_hoa = QWidget()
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
        layout_pha_hoa.addWidget(self.combo_pha_hoa)

        layout.addWidget(self.khung_pha_hoa)

        # Mac dinh an; chi hien khi chon thuat toan DSATUR
        self.khung_pha_hoa.setVisible(False)

        # ==========================
        # HIEN THI
        # ==========================

        self.chk_ung_vien = QCheckBox("Hiện số ứng viên")
        self.chk_ung_vien.setChecked(False)
        self.chk_ung_vien.setToolTip(
            "Hiện các chữ số còn hợp lệ trong ô trống"
        )
        layout.addWidget(self.chk_ung_vien)

        # Hoan tat noi dung cua khu vuc cuon
        layout.addStretch()

        # Gan noi dung vao QScrollArea
        self.setWidget(noi_dung)
    
       # ==========================
        # KHU VUC QUA TRINH GIAI
        # ==========================

        # Tao widget rieng cho qua trinh giai
        self.process_panel = QWidget()

        # Layout cua khu vuc qua trinh giai
        layout_qua_trinh = QVBoxLayout(self.process_panel)
        layout_qua_trinh.setSpacing(8)
        layout_qua_trinh.setContentsMargins(12, 12, 12, 12)

        # Tieu de
        nhan_dieu_khien = QLabel("QUÁ TRÌNH GIẢI")
        nhan_dieu_khien.setObjectName("section")
        layout_qua_trinh.addWidget(nhan_dieu_khien)

        # Tao cac nut dieu khien
        self.btn_step = QPushButton("Step")
        self.btn_auto = QPushButton("Auto")
        self.btn_pause = QPushButton("Pause")
        self.btn_reset = QPushButton("Reset")
        self.btn_kiem_tra = QPushButton(" Kiểm tra kết quả")
        self.btn_goi_y = QPushButton("💡  Gợi ý")

        # Gan mau cho cac nut
        self.btn_goi_y.setObjectName("hint")
        self.btn_kiem_tra.setObjectName("check")
        self.btn_step.setObjectName("step")
        self.btn_auto.setObjectName("auto")
        self.btn_pause.setObjectName("pause")
        self.btn_reset.setObjectName("reset")

        # Trang thai ban dau
        self.btn_step.setEnabled(True)
        self.btn_auto.setEnabled(True)
        self.btn_pause.setEnabled(False)

        # Dua cac nut vao khu vuc rieng
        layout_qua_trinh.addWidget(self.btn_step)
        layout_qua_trinh.addWidget(self.btn_auto)
        layout_qua_trinh.addWidget(self.btn_pause)
        layout_qua_trinh.addWidget(self.btn_reset)
        layout_qua_trinh.addWidget(self.btn_kiem_tra)
        layout_qua_trinh.addWidget(self.btn_goi_y)

        # Thiet ke rieng cho khu vuc qua trinh giai
        self.process_panel.setStyleSheet("""
            QWidget {
                background-color: #F7F8FC;
                font-family: Arial;
            }

            QLabel#section {
                font-size: 11px;
                font-weight: bold;
                color: #77809C;
            }

            QPushButton {
                border: none;
                border-radius: 9px;
                padding: 8px;
                font-size: 12px;
                font-weight: bold;
                min-height: 18px;
            }

            QPushButton#step {
                background-color: #DDE8FF;
                color: #4264A8;
            }

            QPushButton#auto {
                background-color: #DDF3E8;
                color: #37845D;
            }

            QPushButton#pause {
                background-color: #FFF0D9;
                color: #A87932;
            }

            QPushButton#reset {
                background-color: #FCE1E7;
                color: #B64F6B;
            }

            QPushButton#check {
                background-color: #E4EAFB;
                color: #435C9A;
            }

            QPushButton#hint {
                background-color: #FFF3CD;
                color: #856404;
            }
        """)
        # ==========================
        # THIET KE GIAO DIEN
        # ==========================

        self.setStyleSheet("""
            QScrollArea {
                background-color: #F7F8FC;
                border: none;
            }

            QWidget {
                background-color: #F7F8FC;
                font-family: Arial;
                color: #30364F;
            }

            QLabel#title {
                font-size: 21px;
                font-weight: bold;
                color: #34416D;
            }

            QLabel#subtitle {
                font-size: 12px;
                color: #8991A8;
            }

            QLabel#section {
                font-size: 11px;
                font-weight: bold;
                color: #77809C;
                margin-top: 5px;
            }

            QFrame#line {
                color: #DDE2F0;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #DDE2F0;
                border-radius: 9px;
                padding: 9px;
                font-size: 12px;
                min-height: 20px;
            }

            QComboBox {
                background-color: white;
                border: 1px solid #DDE2F0;
                border-radius: 9px;
                padding: 9px;
                font-size: 12px;
                min-height: 20px;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                selection-background-color: #DDE8FF;
                selection-color: #34416D;
            }

            QCheckBox {
                color: #30364F;
                font-size: 12px;
                spacing: 8px;
                padding: 4px 0;
            }

            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 10px;
                font-size: 13px;
                font-weight: bold;
                min-height: 20px;
            }

            QPushButton#load {
                background-color: #E8EAFE;
                color: #5266A5;
            }

            QPushButton#step {
                background-color: #DDE8FF;
                color: #4264A8;
            }

            QPushButton#auto {
                background-color: #DDF3E8;
                color: #37845D;
            }

            QPushButton#pause {
                background-color: #FFF0D9;
                color: #A87932;
            }

            QPushButton#reset {
                background-color: #FCE1E7;
                color: #B64F6B;
            }

            QPushButton:disabled {
                background-color: #E9EAF0;
                color: #A5A8B3;
            }

            QPushButton:hover:enabled {
                border: 2px solid #AAB9DF;
            }

            QScrollBar:vertical {
                background-color: #F7F8FC;
                width: 7px;
                margin: 2px;
            }

            QScrollBar::handle:vertical {
                background-color: #C5CDE0;
                border-radius: 3px;
                min-height: 25px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QPushButton#check {
                background-color: #E4EAFB;
                color: #435C9A;
            }

            QPushButton#hint {
                background-color: #FFF3CD;
                color: #856404;
            }

                        QPushButton#number {
                background-color: #E8EDF6;
                color: #4264A8;
                font-size: 28px;
                font-weight: normal;
                border: none;
                border-radius: 8px;
                min-height: 65px;
            }

            QPushButton#number:hover {
                background-color: #D5E3F8;
                border: 2px solid #AABFE3;
            }

            QPushButton#number:pressed {
                background-color: #C3D6F2;
            }

            QPushButton#erase {
                background-color: #FCE1E7;
                color: #B64F6B;
                font-size: 14px;
                border-radius: 8px;
                min-height: 45px;
            }

            QPushButton#erase:hover {
                background-color: #F8CDD7;
                border: 2px solid #E8A9B9;
            }
        """)
