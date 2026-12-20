

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout,
    QLabel, QPushButton
)


class NumberPad(QWidget):
    def __init__(self):
        super().__init__()

        self.setObjectName("numberPad")

        # Layout chinh
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(14, 14, 14, 14)

        # Tieu de
        tieu_de = QLabel("BẢNG CHỌN SỐ")
        tieu_de.setObjectName("padTitle")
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

            layout_ban_phim.addWidget(nut, hang, cot)

        layout.addLayout(layout_ban_phim)

        # Nut xoa so
        self.btn_xoa_so = QPushButton("Xóa số")
        self.btn_xoa_so.setObjectName("erase")
        self.btn_xoa_so.setMinimumHeight(48)
        layout.addWidget(self.btn_xoa_so)

        self.setLayout(layout)
