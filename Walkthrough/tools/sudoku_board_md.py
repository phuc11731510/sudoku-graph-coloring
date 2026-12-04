"""Tạo mã HTML của một lưới Sudoku 9x9 để dán thẳng vào file markdown.

Mỗi ô có kiểu riêng:
  given : ô cho sẵn (chữ đậm)
  fill  : ô do thuật toán điền (chữ xanh)
  wrong : ô điền sai (chữ đỏ, nền đỏ nhạt)
  q     : ô cần chú ý, thường là dấu ? (nền vàng)
Màu chữ mặc định lấy theo giao diện của trình xem, nên đọc được cả nền sáng lẫn nền tối.
"""

THIN = "1px solid rgba(128,128,128,0.55)"
THICK = "3px solid"


def _cell(text, kind, r, c):
    border = [
        "border:%s" % THIN,
    ]
    if c in (2, 5):
        border.append("border-right:%s" % THICK)
    if r in (2, 5):
        border.append("border-bottom:%s" % THICK)
    style = ["padding:0", "width:2.2em", "height:2.2em", "text-align:center", "vertical-align:middle",
             "background:transparent", "font:1.05em Consolas,'Cascadia Mono',monospace"] + border
    # Màu chữ đặt trong thẻ span riêng để đường viền ô giữ màu mặc định của giao diện.
    if kind == "given":
        style.append("font-weight:bold")
    elif kind == "fill":
        style.append("font-weight:bold")
        text = '<span style="color:#4dabf7">%s</span>' % text
    elif kind == "wrong":
        style.append("font-weight:bold")
        style.append("background:rgba(255,107,107,0.25)")
        text = '<span style="color:#ff6b6b">%s</span>' % text
    elif kind == "q":
        style.append("font-weight:bold")
        style.append("background:rgba(255,212,59,0.45)")
    return '<td style="%s">%s</td>' % (";".join(style), text)


def board_html(values, kinds=None, labels=False):
    """values: chuỗi 81 ký tự ('.' hoặc '0' là ô trống, '?' là ô cần chú ý).
    kinds: dict {chỉ số ô 0..80: kiểu}. Ô có chữ số mà không có kiểu thì coi là 'given'."""
    kinds = kinds or {}
    lines = ['<table style="border-collapse:collapse;border:3px solid;margin:8px 0;background:transparent">']
    if labels:
        lab = "border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em"
        head = ['<td style="%s"></td>' % lab] + ['<td style="%s">C%d</td>' % (lab, c + 1) for c in range(9)]
        lines.append("<tr>%s</tr>" % "".join(head))
    for r in range(9):
        cells = []
        if labels:
            cells.append('<td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R%d</td>' % (r + 1))
        for c in range(9):
            i = r * 9 + c
            ch = values[i]
            if ch in ".0":
                text, kind = "", kinds.get(i)
                if kind is None:
                    kind = "blank"
            elif ch == "?":
                text, kind = "?", kinds.get(i, "q")
            else:
                text, kind = ch, kinds.get(i, "given")
            cells.append(_cell(text, kind, r, c))
        lines.append("<tr>%s</tr>" % "".join(cells))
    lines.append("</table>")
    return "\n".join(lines)
