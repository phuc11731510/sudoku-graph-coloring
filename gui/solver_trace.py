"""Mô hình dữ liệu cho dòng sự kiện và nhánh tìm kiếm của bộ giải.

Module thuần Python, không phụ thuộc PySide6: nhận `StepEvent` và bàn cờ trước/
sau mỗi bước để dựng câu giải thích, ngăn xếp các khung đoán và dữ liệu cho
lịch sử xem lại. Không sửa engine.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from sudoku_engine.results.solve_result import (
    SearchStats,
    SolveResult,
    SolveStatus,
)
from sudoku_engine.results.step_event import StepEvent, StepKind


@dataclass(frozen=True, slots=True)
class FrameView:
    """Một khung trên đường đi hiện tại của bộ giải quay lui."""

    hang: int
    cot: int
    mau: int
    con_lai: tuple[int, ...]
    la_doan: bool
    so_ung_vien: int


@dataclass(frozen=True, slots=True)
class TraceView:
    """Mọi thứ giao diện cần để vẽ thẻ sự kiện và dải nhánh."""

    so_buoc: int
    loai_su_kien: Optional[StepKind]
    nhan: str
    nhan_loai: str
    cau: str
    chi_tiet: str
    khung: tuple[FrameView, ...]
    do_sau: int
    so_doan_dang_mo: int
    la_quay_lui: bool
    thay_doi: Optional[tuple[str, int, int, int]]
    che_do_nhanh: bool = False
    ung_vien: tuple[int, ...] = ()
    mau_truoc: int = 0
    ly_do: str = ""


@dataclass(slots=True)
class HistoryEntry:
    """Một mốc lịch sử: bàn cờ, thống kê và mô tả sự kiện sau bước đó."""

    board: bytes
    stats: SearchStats
    view: TraceView


@dataclass(slots=True)
class _Frame:
    hang: int
    cot: int
    ung_vien: tuple[int, ...]
    da_thu: list[int]
    mau: int


def ung_vien_tai_o(bang: list[list[int]], hang: int, cot: int) -> tuple[int, ...]:
    """Các màu còn hợp lệ tại một ô theo hàng, cột và khối 3×3 của bàn cờ."""
    da_dung: set[int] = set()
    for k in range(9):
        da_dung.add(bang[hang][k])
        da_dung.add(bang[k][cot])
    hang_dau = (hang // 3) * 3
    cot_dau = (cot // 3) * 3
    for i in range(hang_dau, hang_dau + 3):
        for j in range(cot_dau, cot_dau + 3):
            da_dung.add(bang[i][j])
    da_dung.discard(0)
    return tuple(mau for mau in range(1, 10) if mau not in da_dung)


def _chuoi_mau(cac_mau: tuple[int, ...]) -> str:
    return ", ".join(str(mau) for mau in cac_mau) if cac_mau else "—"


def _chuoi_mau_gon(cac_mau: tuple[int, ...]) -> str:
    return ",".join(str(mau) for mau in cac_mau) if cac_mau else "—"


def tao_view_ban_dau(
    la_quay_lui: bool = True,
    ten_thuat_toan: str = "",
) -> TraceView:
    """Trạng thái ban đầu khi chưa có bước nào."""
    chi_tiet = (
        f"Thuật toán: {ten_thuat_toan}" if ten_thuat_toan else ""
    )
    return TraceView(
        0,
        None,
        "SẴN SÀNG",
        "idle",
        "Chưa bắt đầu — bấm Half-step để xem trước bước kế tiếp.",
        chi_tiet,
        (),
        0,
        0,
        la_quay_lui,
        None,
    )


class SolverTrace:
    """Theo dõi sự kiện, khung đoán và tạo câu giải thích từng bước."""

    def __init__(self, la_quay_lui: bool = True, ten_thuat_toan: str = "") -> None:
        self.la_quay_lui = bool(la_quay_lui)
        self.ten_thuat_toan = ten_thuat_toan
        self.so_buoc = 0
        self._frames: list[_Frame] = []

    def view_ban_dau(self) -> TraceView:
        return tao_view_ban_dau(self.la_quay_lui, self.ten_thuat_toan)

    def _frames_view(self) -> tuple[FrameView, ...]:
        ket_qua: list[FrameView] = []
        for f in self._frames:
            con_lai = tuple(
                mau for mau in f.ung_vien if mau not in f.da_thu
            )
            ket_qua.append(
                FrameView(
                    f.hang,
                    f.cot,
                    f.mau,
                    con_lai,
                    len(f.ung_vien) >= 2,
                    len(f.ung_vien),
                )
            )
        return tuple(ket_qua)

    def _cap_nhat_khung_assign(
        self,
        hang: int,
        cot: int,
        ung_vien_truoc: tuple[int, ...],
        mau: int,
    ) -> None:
        if not self.la_quay_lui:
            return
        if (
            self._frames
            and self._frames[-1].hang == hang
            and self._frames[-1].cot == cot
            and self._frames[-1].mau == 0
        ):
            # Cùng một ô vừa được bỏ màu và đang thử màu kế tiếp.
            khung = self._frames[-1]
            khung.da_thu.append(mau)
            khung.mau = mau
            return
        self._frames.append(
            _Frame(hang, cot, ung_vien_truoc, [mau], mau)
        )

    def _cap_nhat_khung_unassign(
        self,
        hang: int,
        cot: int,
        mau: int,
    ) -> None:
        if not self.la_quay_lui:
            return
        # Phòng vệ: bỏ các khung đã kiệt màu ở các nhánh sâu hơn.
        while self._frames and not (
            self._frames[-1].hang == hang
            and self._frames[-1].cot == cot
        ):
            self._frames.pop()
        if not self._frames:
            return
        khung = self._frames[-1]
        if mau not in khung.da_thu:
            khung.da_thu.append(mau)
        khung.mau = 0
        con_lai = [
            m for m in khung.ung_vien if m not in khung.da_thu
        ]
        if not con_lai:
            self._frames.pop()

    @staticmethod
    def _mo_ta_ket_thuc(
        trang_thai: Optional[SolveStatus],
    ) -> tuple[str, str, str]:
        if trang_thai == SolveStatus.SOLVED:
            return (
                "HOÀN TẤT",
                "solution",
                "Thuật toán kết thúc: đã tìm thấy lời giải.",
            )
        if trang_thai == SolveStatus.STUCK:
            return (
                "BỊ KẸT",
                "deadend",
                "Thuật toán kết thúc: bị kẹt vì ô kế tiếp không còn màu hợp lệ.",
            )
        if trang_thai == SolveStatus.UNSOLVABLE:
            return (
                "VÔ NGHIỆM",
                "finished",
                "Thuật toán kết thúc: đã duyệt hết và kết luận đề vô nghiệm.",
            )
        if trang_thai == SolveStatus.LIMIT_REACHED:
            return (
                "GIỚI HẠN",
                "finished",
                "Thuật toán kết thúc: đã chạm giới hạn tìm kiếm.",
            )
        if trang_thai == SolveStatus.INVALID_PUZZLE:
            return (
                "KHÔNG HỢP LỆ",
                "deadend",
                "Thuật toán kết thúc: đề Sudoku không hợp lệ.",
            )
        return ("KẾT THÚC", "finished", "Thuật toán kết thúc.")

    def ghi_nhan(
        self,
        event: StepEvent,
        board_truoc: list[list[int]],
        stats_truoc: SearchStats,
        stats_sau: SearchStats,
        trang_thai_ket_thuc: Optional[SolveStatus] = None,
    ) -> TraceView:
        """Ghi một sự kiện vừa xảy ra và trả về mô tả để hiển thị."""
        self.so_buoc += 1
        kind = event.kind
        vertex = event.vertex
        mau = event.color
        hang, cot = (
            divmod(vertex, 9) if vertex >= 0 else (-1, -1)
        )
        thay_doi: Optional[tuple[str, int, int, int]] = None
        ung_vien_truoc: tuple[int, ...] = ()
        mau_truoc = 0
        ly_do = ""

        if kind == StepKind.ASSIGN:
            ung_vien_truoc = ung_vien_tai_o(board_truoc, hang, cot)
            thay_doi = ("assign", hang, cot, mau)
            khung_cu = None
            if (
                self.la_quay_lui
                and self._frames
                and self._frames[-1].hang == hang
                and self._frames[-1].cot == cot
                and self._frames[-1].mau == 0
            ):
                khung_cu = self._frames[-1]
            da_thu_truoc = (
                tuple(khung_cu.da_thu)
                if khung_cu is not None
                else ()
            )
            con_thu = tuple(
                m for m in ung_vien_truoc if m not in da_thu_truoc
            )
            self._cap_nhat_khung_assign(
                hang, cot, ung_vien_truoc, mau
            )
            if self.la_quay_lui:
                if khung_cu is not None:
                    nhan = "ĐỔI MÀU"
                    nhan_loai = "guess"
                    mau_truoc = (
                        da_thu_truoc[-1]
                        if da_thu_truoc
                        else 0
                    )
                    if len(con_thu) <= 1:
                        cau = (
                            f"Màu {mau_truoc} ở ô "
                            f"(hàng {hang + 1}, cột {cot + 1}) "
                            f"không thành công → thử màu cuối "
                            f"{mau}."
                        )
                        ly_do = f"màu {mau_truoc} thất bại → màu cuối"
                    else:
                        cau = (
                            f"Màu {mau_truoc} ở ô "
                            f"(hàng {hang + 1}, cột {cot + 1}) "
                            f"không thành công → thử màu {mau}."
                        )
                        ly_do = f"màu {mau_truoc} thất bại → thử tiếp"
                    chi_tiet = (
                        f"Đã thử: {_chuoi_mau_gon(da_thu_truoc)} · "
                        f"còn thử: {_chuoi_mau_gon(con_thu)}"
                    )
                elif len(ung_vien_truoc) >= 2:
                    nhan = "ĐOÁN"
                    nhan_loai = "guess"
                    cau = (
                        f"Ô (hàng {hang + 1}, cột {cot + 1}) còn "
                        f"{len(ung_vien_truoc)} khả năng → thử màu "
                        f"{mau} (đoán)."
                    )
                    chi_tiet = (
                        "Ứng viên trước bước: "
                        + _chuoi_mau(ung_vien_truoc)
                    )
                    ly_do = f"còn {len(ung_vien_truoc)} khả năng"
                else:
                    nhan = "BẮT BUỘC"
                    nhan_loai = "forced"
                    cau = (
                        f"Ô (hàng {hang + 1}, cột {cot + 1}) chỉ còn "
                        f"1 khả năng → tô bắt buộc màu {mau}."
                    )
                    chi_tiet = (
                        "Ứng viên trước bước: "
                        + _chuoi_mau(ung_vien_truoc)
                    )
                    ly_do = "chỉ còn 1 khả năng"
            else:
                nhan = "TÔ MÀU"
                nhan_loai = (
                    "guess" if len(ung_vien_truoc) >= 2 else "forced"
                )
                if len(ung_vien_truoc) >= 2:
                    cau = (
                        f"Ô (hàng {hang + 1}, cột {cot + 1}) còn "
                        f"{len(ung_vien_truoc)} khả năng → tô màu nhỏ "
                        f"nhất {mau}."
                    )
                    ly_do = "chọn màu nhỏ nhất"
                else:
                    cau = (
                        f"Ô (hàng {hang + 1}, cột {cot + 1}) chỉ còn "
                        f"1 khả năng → tô màu {mau}."
                    )
                    ly_do = "chỉ còn 1 khả năng"
                chi_tiet = (
                    "Ứng viên trước bước: "
                    + _chuoi_mau(ung_vien_truoc)
                )

        elif kind == StepKind.UNASSIGN:
            thay_doi = ("unassign", hang, cot, mau)
            ngu_cut = stats_sau.deadEnds > stats_truoc.deadEnds
            khung_cu = None
            if (
                self.la_quay_lui
                and self._frames
                and self._frames[-1].hang == hang
                and self._frames[-1].cot == cot
            ):
                khung_cu = self._frames[-1]
            da_thu_sau: tuple[int, ...] = ()
            con_lai_sau: tuple[int, ...] = ()
            if khung_cu is not None:
                da_thu_sau = tuple(khung_cu.da_thu)
                if mau not in da_thu_sau:
                    da_thu_sau = da_thu_sau + (mau,)
                con_lai_sau = tuple(
                    m for m in khung_cu.ung_vien
                    if m not in da_thu_sau
                )
            self._cap_nhat_khung_unassign(hang, cot, mau)
            if ngu_cut:
                nhan = "NGÕ CỤT"
                nhan_loai = "deadend"
                if con_lai_sau:
                    cau = (
                        "Ngõ cụt ở nhánh sâu hơn → lùi, gỡ màu "
                        f"{mau} khỏi ô (hàng {hang + 1}, "
                        f"cột {cot + 1}) để thử màu khác."
                    )
                    ly_do = "ngõ cụt → thử màu khác"
                else:
                    cau = (
                        "Ngõ cụt ở nhánh sâu hơn → lùi, gỡ màu "
                        f"{mau} khỏi ô (hàng {hang + 1}, "
                        f"cột {cot + 1})."
                    )
                    ly_do = "ngõ cụt → lùi"
            elif khung_cu is not None and con_lai_sau:
                nhan = "LÙI"
                nhan_loai = "backtrack"
                cau = (
                    f"Nhánh thử màu {mau} ở ô "
                    f"(hàng {hang + 1}, cột {cot + 1}) không "
                    "thành công → gỡ màu để thử màu khác."
                )
                ly_do = "nhánh thất bại → thử màu khác"
            else:
                nhan = "LÙI"
                nhan_loai = "backtrack"
                cau = (
                    "Đã thử hết các khả năng của ô "
                    f"(hàng {hang + 1}, cột {cot + 1}) → lùi, "
                    f"gỡ màu {mau}."
                )
                ly_do = "hết khả năng → lùi"
            chi_tiet = (
                f"Tổng số lần lùi: {stats_sau.backtracks} · "
                f"số ngõ cụt: {stats_sau.deadEnds}"
            )

        elif kind == StepKind.SOLUTION_FOUND:
            nhan = "LỜI GIẢI"
            nhan_loai = "solution"
            cau = "Bàn cờ đã đủ 81 ô hợp lệ — tìm thấy lời giải."
            chi_tiet = (
                f"Số nút: {stats_sau.nodes} · "
                f"số lần lùi: {stats_sau.backtracks}"
            )
            ly_do = f"{stats_sau.nodes} nút · {stats_sau.backtracks} lùi"

        elif kind == StepKind.FINISHED:
            nhan, nhan_loai, cau = self._mo_ta_ket_thuc(
                trang_thai_ket_thuc
            )
            chi_tiet = (
                f"Số nút: {stats_sau.nodes} · "
                f"số lần lùi: {stats_sau.backtracks}"
            )
            ly_do = f"{stats_sau.nodes} nút · {stats_sau.backtracks} lùi"

        else:
            nhan = "SỰ KIỆN"
            nhan_loai = "idle"
            cau = "Sự kiện không xác định."
            chi_tiet = ""

        khung = self._frames_view()
        return TraceView(
            so_buoc=self.so_buoc,
            loai_su_kien=kind,
            nhan=nhan,
            nhan_loai=nhan_loai,
            cau=cau,
            chi_tiet=chi_tiet,
            khung=khung,
            do_sau=len(khung),
            so_doan_dang_mo=sum(1 for f in khung if f.la_doan),
            la_quay_lui=self.la_quay_lui,
            thay_doi=thay_doi,
            ung_vien=ung_vien_truoc,
            mau_truoc=mau_truoc,
            ly_do=ly_do,
        )

    def view_ket_qua_nhanh(self, ket_qua: SolveResult) -> TraceView:
        """Thẻ sự kiện cho lần chạy nhanh bằng `solve()`."""
        stats = ket_qua.stats
        thoi_gian_ms = ket_qua.elapsedNanos / 1_000_000.0
        if ket_qua.status == SolveStatus.SOLVED:
            nhan, nhan_loai = "HOÀN TẤT", "solution"
            cau = "Đã giải xong — tìm thấy lời giải."
        elif ket_qua.status == SolveStatus.STUCK:
            nhan, nhan_loai = "BỊ KẸT", "deadend"
            cau = "Bộ giải bị kẹt vì có ô không còn màu hợp lệ."
        elif ket_qua.status == SolveStatus.UNSOLVABLE:
            nhan, nhan_loai = "VÔ NGHIỆM", "finished"
            cau = "Đã duyệt hết không gian tìm kiếm — đề vô nghiệm."
        elif ket_qua.status == SolveStatus.LIMIT_REACHED:
            nhan, nhan_loai = "GIỚI HẠN", "finished"
            cau = "Đã chạm giới hạn tìm kiếm trước khi có lời giải."
        elif ket_qua.status == SolveStatus.INVALID_PUZZLE:
            nhan, nhan_loai = "KHÔNG HỢP LỆ", "deadend"
            cau = "Đề Sudoku không hợp lệ."
        else:
            nhan, nhan_loai = "KẾT THÚC", "finished"
            cau = "Thuật toán đã kết thúc."
        chi_tiet = (
            f"Số nút: {stats.nodes} · lần lùi: {stats.backtracks} · "
            f"thời gian: {thoi_gian_ms:.2f} ms"
        )
        return TraceView(
            so_buoc=0,
            loai_su_kien=StepKind.FINISHED,
            nhan=nhan,
            nhan_loai=nhan_loai,
            cau=cau,
            chi_tiet=chi_tiet,
            khung=(),
            do_sau=0,
            so_doan_dang_mo=0,
            la_quay_lui=self.la_quay_lui,
            thay_doi=None,
            che_do_nhanh=True,
            ly_do=(
                f"{stats.nodes} nút · {stats.backtracks} lùi · "
                f"{thoi_gian_ms:.2f} ms"
            ),
        )
