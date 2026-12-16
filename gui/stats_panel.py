
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel
)


class StatsPanel(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        # Tieu de
        tieu_de = QLabel("THỐNG KÊ")
        tieu_de.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #34416D;
        """)
        layout.addWidget(tieu_de)

        # Trang thai
        self.label_status = QLabel("Trạng thái: Chưa bắt đầu")
        self.label_status.setStyleSheet("""
            background-color: #E8EDFF;
            color: #526BAA;
            padding: 10px;
            border-radius: 8px;
            font-weight: bold;
        """)
        layout.addWidget(self.label_status)

        # Cac thong so
        self.label_nodes = QLabel("Số nút đã duyệt: 0")
        self.label_backtracks = QLabel("Số lần quay lui: 0")
        self.label_moves = QLabel("Số ô đã tô màu: 0")
        self.label_choices = QLabel("Số lần lựa chọn: 0")
        self.label_forced = QLabel("Số bước bắt buộc: 0")
        self.label_deadends = QLabel("Số ngõ cụt: 0")
        self.label_depth = QLabel("Độ sâu tối đa: 0")

        layout.addWidget(self.label_nodes)
        layout.addWidget(self.label_backtracks)
        layout.addWidget(self.label_moves)
        layout.addWidget(self.label_choices)
        layout.addWidget(self.label_forced)
        layout.addWidget(self.label_deadends)
        layout.addWidget(self.label_depth)

        # Ghi chu
        ghi_chu = QLabel(
            "Các thông số được cập nhật theo từng bước giải."
        )
        ghi_chu.setWordWrap(True)
        ghi_chu.setStyleSheet("""
            color: #9299AD;
            font-size: 11px;
        """)
        layout.addWidget(ghi_chu)

        self.setLayout(layout)

        self.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 12px;
                color: #4B526B;
                font-size: 12px;
            }
        """)

    # Cap nhat thong ke
    def cap_nhat(self, stats, so_o_da_to, trang_thai):
        self.label_status.setText(
            "Trạng thái: " + trang_thai
        )

        self.label_nodes.setText(
            f"Số nút đã duyệt: {stats.nodes}"
        )

        self.label_backtracks.setText(
            f"Số lần quay lui: {stats.backtracks}"
        )

        self.label_moves.setText(
            f"Số ô đã tô màu: {so_o_da_to}"
        )

        self.label_choices.setText(
            f"Số lần lựa chọn: {stats.choicePoints}"
        )

        self.label_forced.setText(
            f"Số bước bắt buộc: {stats.forcedMoves}"
        )

        self.label_deadends.setText(
            f"Số ngõ cụt: {stats.deadEnds}"
        )

        self.label_depth.setText(
            f"Độ sâu tối đa: {stats.maxDepth}"
        )

    # Dua thong ke ve 0
    def reset_thong_ke(self):
        self.cap_nhat(
            type("ThongKe", (), {
                "nodes": 0,
                "backtracks": 0,
                "choicePoints": 0,
                "forcedMoves": 0,
                "deadEnds": 0,
                "maxDepth": 0
            })(),
            0,
            "Chưa bắt đầu"
        )
