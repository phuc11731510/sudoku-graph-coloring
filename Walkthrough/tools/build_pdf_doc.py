"""Chuyển một file markdown bất kỳ thành PDF khổ A4, dòng chữ hẹp (khoảng 70 đến 75 ký tự mỗi dòng) để dễ đọc.

Cách chạy:
    py build_pdf_doc.py ĐƯỜNG_DẪN_FILE.md            # nền sáng (mặc định), lưu cạnh file .md
    py build_pdf_doc.py ĐƯỜNG_DẪN_FILE.md toi        # nền tối giống xem trước trong VS Code

Khác với build_pdf.py (dùng cho walkthrough.md, lề hẹp nên mỗi dòng chứa nhiều chữ):
  - lề trái và phải rộng, cỡ chữ lớn hơn, nên cột chữ hẹp hơn;
  - bảng và khối mã được phép tràn ra hai bên cột chữ một chút để vẫn đủ chỗ;
  - có số trang ở cuối mỗi trang (nếu bản Chrome hỗ trợ hộp lề của @page).

Cần: thư viện markdown-it-py và trình duyệt Google Chrome hoặc Microsoft Edge (chế độ in không giao diện).
"""
import html
import re
import subprocess
import sys
import time
from pathlib import Path

from markdown_it import MarkdownIt

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

if len(sys.argv) < 2:
    raise SystemExit(__doc__)
SRC = Path(sys.argv[1]).resolve()
DARK_MODE = len(sys.argv) > 2 and sys.argv[2] == "toi"
DST = SRC.with_suffix(".pdf")
TMP_HTML = SRC.with_name("_" + SRC.stem + "_print.html")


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


def fence(self, tokens, idx, options, env):
    return "<pre><code>%s</code></pre>\n" % html.escape(tokens[idx].content)


md.add_render_rule("fence", fence)

DARK = dict(bg="#0d1117", fg="#e6edf3", muted="#9198a1", line="#30363d", soft="#161b22", zebra="#12171e",
            accent="#4493f8", quote="#0f1b2e", code="#161b22")
BRIGHT = dict(bg="#ffffff", fg="#1f2328", muted="#59636e", line="#d1d9e0", soft="#f3f5f8", zebra="#fafbfc",
              accent="#0969da", quote="#ddf4ff", code="#f3f5f8")

# Cột chữ rộng khoảng 140 mm: lề trang 21 mm cộng khoảng đệm 14 mm của thân trang, trên khổ A4 rộng 210 mm, chữ 12 pt. Bảng và khối mã được kéo ra mỗi bên 14 mm (vào vùng khoảng đệm, vẫn nằm trong vùng in của trang nên không bị cắt).
CSS = """
@page { size: A4; margin: 22mm 21mm 24mm 21mm; background: %(bg)s;
  @bottom-center { content: counter(page); font: 9pt "Segoe UI", Arial, sans-serif; color: %(muted)s; } }
html { background: %(bg)s; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: %(bg)s; color: %(fg)s; margin: 0; padding: 0 14mm;
  font: 12pt/1.65 "Segoe UI", system-ui, -apple-system, Arial, sans-serif; }
h1, h2, h3, h4, h5 { color: %(fg)s; line-height: 1.3; break-after: avoid; }
h1 { font-size: 1.9em; border-bottom: 1px solid %(line)s; padding-bottom: .3em; margin: 0 0 .7em; }
h2 { font-size: 1.5em; border-bottom: 1px solid %(line)s; padding-bottom: .3em; margin: 1.7em 0 .7em; break-before: auto; }
h3 { font-size: 1.22em; margin: 1.5em 0 .6em; }
h4 { font-size: 1.08em; margin: 1.3em 0 .5em; }
p { margin: 0 0 .9em; }
a { color: %(accent)s; text-decoration: none; overflow-wrap: anywhere; }
strong { color: %(fg)s; }
hr { border: 0; border-top: 1px solid %(line)s; margin: 1.6em 0; }
code { font: .88em Consolas, "Cascadia Mono", monospace; background: %(code)s; border: 1px solid %(line)s;
  border-radius: 4px; padding: .08em .3em; overflow-wrap: anywhere; }
pre { background: %(code)s; border: 1px solid %(line)s; border-radius: 6px; padding: 8pt 10pt; margin: 0 -14mm .9em;
  white-space: pre-wrap; overflow-wrap: anywhere; font: 9.5pt/1.45 Consolas, "Cascadia Mono", monospace; break-inside: avoid; }
pre code { background: none; border: 0; padding: 0; font: inherit; }
blockquote { margin: 0 0 1em; padding: .3em 1em; border-left: 3pt solid %(accent)s; background: %(quote)s;
  border-radius: 0 6px 6px 0; }
ul, ol { margin: 0 0 .9em; padding-left: 1.5em; }
li { margin: .2em 0; }
table { border-collapse: collapse; width: calc(100%% + 28mm); max-width: none; margin: 0 -14mm 1.1em; table-layout: auto; font-size: 9.5pt; line-height: 1.5; }
th, td { border: 1px solid %(line)s; padding: 3.5pt 6pt; vertical-align: top; text-align: left; overflow-wrap: break-word; }
td code, th code { overflow-wrap: break-word; }
th { background: %(soft)s; font-weight: 600; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: %(zebra)s; }
"""


def build_html():
    text = SRC.read_text(encoding="utf-8")
    body = md.render(text, {})
    m = re.search(r"^# (.+)$", text, re.M)
    title = html.escape(m.group(1)) if m else SRC.stem
    theme = DARK if DARK_MODE else BRIGHT
    page = ('<!doctype html><html lang="vi"><head><meta charset="utf-8">'
            "<title>%s</title><style>%s</style></head><body>%s</body></html>" % (title, CSS % theme, body))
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
    print("Đã tạo %s (%d bảng, %.1f MB)" % (DST, body.count("<table>"), DST.stat().st_size / 1e6))


if __name__ == "__main__":
    main()
