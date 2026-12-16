
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout,
    QLabel, QPushButton
)


class NumberPad(QWidget):
    def __init__(self):
        super().__init__()

        # Layout chinh
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(12, 12, 12, 12)

        # Tieu de
        tieu_de = QLabel("BẢNG CHỌN SỐ")
        tieu_de.setStyleSheet("""
            font-size: 13px;
            font-weight: bold;
            color: #77809C;
        """)
        layout.addWidget(tieu_de)

        # Tao luoi 3 hang, 3 cot
        layout_ban_phim = QGridLayout()
        layout_ban_phim.setSpacing(8)

        # Luu cac nut so
        self.nut_so = {}

        for so in range(1, 10):

            nut = QPushButton(str(so))
            nut.setObjectName("number")
            nut.setMinimumHeight(55)

            self.nut_so[so] = nut

            hang = (so - 1) // 3
            cot = (so - 1) % 3

            layout_ban_phim.addWidget(
                nut, hang, cot
            )

        layout.addLayout(layout_ban_phim)

        # Nut xoa so
        self.btn_xoa_so = QPushButton("Xóa số")
        self.btn_xoa_so.setObjectName("erase")
        self.btn_xoa_so.setMinimumHeight(48)

        layout.addWidget(self.btn_xoa_so)

        self.setLayout(layout)

        # Thiet ke
        self.setStyleSheet("""
            NumberPad {
                background-color: white;
                border-radius: 12px;
            }

            QPushButton#number {
                background-color: #E8EDF6;
                color: #4264A8;
                font-size: 26px;
                font-weight: normal;
                border: none;
                border-radius: 8px;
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
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }

            QPushButton#erase:hover {
                background-color: #F8CDD7;
            }
        """)
