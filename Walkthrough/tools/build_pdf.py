"""Chuyển walkthrough.md thành walkthrough.pdf, giao diện giống khi xem trước trong VS Code (nền tối).

Cách chạy:
    py "D:\\Sudoku final project graph theory\\Walkthrough\\tools\\build_pdf.py"
    py build_pdf.py sang      # bản nền sáng, tiết kiệm mực khi in

Cần: thư viện markdown-it-py và trình duyệt Google Chrome (dùng chế độ in không giao diện).
Kết quả nằm cạnh walkthrough.md. Các file .html tạm được xóa sau khi in.
"""
import html
import re
import subprocess
import sys
import time
from pathlib import Path

from markdown_it import MarkdownIt
from markdown_it.token import Token
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "walkthrough.md"
LIGHT = len(sys.argv) > 1 and sys.argv[1] == "sang"
DST = HERE.parent / ("walkthrough_sang.pdf" if LIGHT else "walkthrough.pdf")
TMP_HTML = HERE / "_walkthrough_print.html"
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def slugify(text):
    t = re.sub(r"[^\w\- ]", "", text.strip().lower(), flags=re.UNICODE)
    return t.replace(" ", "-")


md = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


def heading_open(self, tokens, idx, options, env):
    tok = tokens[idx]
    inline = tokens[idx + 1]
    text = "".join(ch.content for ch in (inline.children or []) if ch.type in ("text", "code_inline"))
    base = slugify(text)
    used = env.setdefault("ids", {})
    n = used.get(base, 0)
    used[base] = n + 1
    hid = base if n == 0 else "%s-%d" % (base, n)
    return '<%s id="%s">' % (tok.tag, hid)


md.add_render_rule("heading_open", heading_open)


def keep_paragraph_with_board(state):
    """Giữ đoạn văn dẫn ngay trước một lưới Sudoku nằm cùng trang với lưới đó."""
    tokens = state.tokens
    for i in range(len(tokens) - 1, 2, -1):
        t = tokens[i]
        if t.type == "html_block" and t.content.lstrip().startswith("<table style="):
            if tokens[i - 1].type == "paragraph_close" and tokens[i - 3].type == "paragraph_open":
                end = Token("html_block", "", 0)
                end.content = "</div>\n"
                tokens.insert(i + 1, end)
                start = Token("html_block", "", 0)
                start.content = '<div class="keep">\n'
                tokens.insert(i - 3, start)


md.core.ruler.push("keep_paragraph_with_board", keep_paragraph_with_board)

# Tô màu cú pháp cho khối mã có ghi ngôn ngữ (cpp, python...), giống cách xem trước trong VS Code.
HIGHLIGHT_STYLE = "default" if LIGHT else "github-dark"
LANG_ALIASES = {"cpp": "cpp", "c++": "cpp", "c": "c", "python": "python", "py": "python", "cmake": "cmake",
                "bash": "bash", "sh": "bash", "json": "json"}


def fence(self, tokens, idx, options, env):
    token = tokens[idx]
    lang = token.info.strip().split()[0] if token.info.strip() else ""
    code = token.content
    name = LANG_ALIASES.get(lang.lower())
    if name:
        try:
            lexer = get_lexer_by_name(name)
            formatter = HtmlFormatter(nowrap=True, noclasses=True, style=HIGHLIGHT_STYLE)
            return "<pre><code>%s</code></pre>\n" % highlight(code, lexer, formatter)
        except Exception:
            pass
    return "<pre><code>%s</code></pre>\n" % html.escape(code)


md.add_render_rule("fence", fence)

DARK = dict(bg="#0d1117", fg="#e6edf3", muted="#9198a1", line="#30363d", soft="#161b22", zebra="#12171e",
            accent="#4493f8", quote="#0f1b2e", code="#161b22")
BRIGHT = dict(bg="#ffffff", fg="#1f2328", muted="#59636e", line="#d1d9e0", soft="#f6f8fa", zebra="#fafbfc",
              accent="#0969da", quote="#ddf4ff", code="#f6f8fa")

CSS = """
@page { size: A4; margin: 13mm 12mm; background: %(bg)s; }
html { background: %(bg)s; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: %(bg)s; color: %(fg)s; margin: 0;
  font: 10.5pt/1.6 "Segoe UI", system-ui, -apple-system, Arial, sans-serif; }
h1, h2, h3, h4, h5 { color: %(fg)s; line-height: 1.3; break-after: avoid; }
h1 { font-size: 1.9em; border-bottom: 1px solid %(line)s; padding-bottom: .3em; margin: 0 0 .7em; }
h2 { font-size: 1.5em; border-bottom: 1px solid %(line)s; padding-bottom: .3em; margin: 1.6em 0 .7em; }
h3 { font-size: 1.25em; margin: 1.4em 0 .6em; }
h4 { font-size: 1.07em; margin: 1.3em 0 .5em; }
p { margin: 0 0 .85em; }
a { color: %(accent)s; text-decoration: none; }
strong { color: %(fg)s; }
hr { border: 0; border-top: 1px solid %(line)s; margin: 1.6em 0; }
code { font: .9em Consolas, "Cascadia Mono", monospace; background: %(code)s; border: 1px solid %(line)s;
  border-radius: 4px; padding: .1em .35em; overflow-wrap: anywhere; }
pre { background: %(code)s; border: 1px solid %(line)s; border-radius: 6px; padding: 8pt 10pt; margin: 0 0 .9em;
  white-space: pre-wrap; overflow-wrap: anywhere; font: 9pt/1.45 Consolas, "Cascadia Mono", monospace; break-inside: avoid; }
pre code { background: none; border: 0; padding: 0; font: inherit; }
blockquote { margin: 0 0 1em; padding: .3em 1em; border-left: 3pt solid %(accent)s; background: %(quote)s;
  border-radius: 0 6px 6px 0; }
blockquote h2 { border: 0; font-size: 1.15em; margin: .5em 0 .4em; }
blockquote p { margin: .2em 0; }
ul, ol { margin: 0 0 .9em; padding-left: 1.5em; }
li { margin: .15em 0; }
table { border-collapse: collapse; width: 100%%; margin: 0 0 1em; font-size: 9pt; }
th, td { border: 1px solid %(line)s; padding: 3.5pt 6pt; vertical-align: top; text-align: left; overflow-wrap: break-word; }
td code, th code { overflow-wrap: break-word; white-space: nowrap; }
th { background: %(soft)s; font-weight: 600; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: %(zebra)s; }
.keep { break-inside: avoid; }
table[style] { width: auto; font-size: 10.5pt; break-inside: avoid; margin: .6em 0 1em; }
table[style] td, table[style] th { overflow-wrap: normal; }
"""


def build_html():
    text = SRC.read_text(encoding="utf-8")
    body = md.render(text, {})
    theme = BRIGHT if LIGHT else DARK
    page = ('<!doctype html><html lang="vi"><head><meta charset="utf-8">'
            "<title>Walkthrough: Sudoku bằng tô màu đồ thị</title><style>%s</style></head><body>%s</body></html>"
            % (CSS % theme, body))
    TMP_HTML.write_text(page, encoding="utf-8")
    return body


def find_chrome():
    for p in CHROME_CANDIDATES:
        if Path(p).exists():
            return p
    raise SystemExit("Không tìm thấy Chrome hoặc Edge để in PDF.")


def main():
    body = build_html()
    chrome = find_chrome()
    if DST.exists():
        DST.unlink()
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--generate-pdf-document-outline", "--virtual-time-budget=20000",
           "--print-to-pdf=%s" % DST, TMP_HTML.as_uri()]
    subprocess.run(cmd, check=False, capture_output=True, timeout=300)
    # Chrome có thể ghi file PDF chậm hơn một chút so với lúc lệnh kết thúc, nên chờ file ổn định kích thước.
    last, stable = -1, 0
    for _ in range(120):
        size = DST.stat().st_size if DST.exists() else -1
        stable = stable + 1 if size == last and size > 0 else 0
        if stable >= 3:
            break
        last = size
        time.sleep(0.5)
    TMP_HTML.unlink(missing_ok=True)
    if not DST.exists():
        raise SystemExit("In PDF thất bại.")
    print("Đã tạo %s (%d bảng, %d lưới Sudoku, %.1f MB)" % (
        DST, body.count("<table>"), body.count('<table style='), DST.stat().st_size / 1e6))


if __name__ == "__main__":
    main()
