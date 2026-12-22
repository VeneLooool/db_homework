#!/usr/bin/env python3
import argparse
import html
import os
import subprocess
import sys
import tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT_PX = 13
LINE_PX = 18
CHAR_PX = 7.83
PAD = 18
BAR = 30
MAX_COLS = 160


def run_commands(cmds, cwd):
    chunks = []
    for cmd in cmds:
        proc = subprocess.run(
            ["bash", "-c", cmd],
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        out = proc.stdout.rstrip("\n")
        chunks.append(("cmd", cmd))
        if out:
            chunks.append(("out", out))
    return chunks


def wrap(line):
    if len(line) <= MAX_COLS:
        return [line]
    return [line[i:i + MAX_COLS] for i in range(0, len(line), MAX_COLS)]


def to_lines(chunks):
    lines = []
    for kind, text in chunks:
        for i, raw in enumerate(text.split("\n")):
            for j, part in enumerate(wrap(raw.expandtabs(8))):
                if kind == "cmd":
                    if j > 0:
                        prefix = "  "
                    else:
                        prefix = "$ " if i == 0 else "> "
                    lines.append(("cmd", prefix + part))
                else:
                    lines.append(("out", part))
    return lines


def render(lines, title, png_path):
    cols = max([len(t) for _, t in lines] + [len(title) + 10, 60])
    width = int(cols * CHAR_PX + PAD * 2) + 4
    height = len(lines) * LINE_PX + PAD * 2 + BAR + 4
    body = []
    for kind, text in lines:
        cls = "c" if kind == "cmd" else "o"
        body.append('<div class="%s">%s</div>' % (cls, html.escape(text) or "&nbsp;"))
    doc = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#1d1f21}
.bar{height:%dpx;background:#2d2f33;color:#9aa0a6;font:12px -apple-system,Helvetica,sans-serif;
display:flex;align-items:center;padding-left:72px;position:relative}
.dots{position:absolute;left:12px;top:10px}
.dots i{display:inline-block;width:11px;height:11px;border-radius:50%%;margin-right:7px}
.t{padding:%dpx;font:%dpx/%dpx Menlo,Monaco,monospace;white-space:pre}
.c{color:#b5e48c}.o{color:#e6e6e6}
</style></head><body><div class="bar"><span class="dots"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></span>%s</div>
<div class="t">%s</div></body></html>""" % (BAR, PAD, FONT_PX, LINE_PX, html.escape(title), "".join(body))
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(doc)
        tmp = f.name
    try:
        subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=2", "--window-size=%d,%d" % (width, height),
             "--screenshot=" + os.path.abspath(png_path), tmp],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )
    finally:
        os.unlink(tmp)


def save_transcript(chunks, path):
    with open(path, "w", encoding="utf-8") as f:
        for kind, text in chunks:
            if kind == "cmd":
                f.write("$ " + text + "\n")
            else:
                f.write(text + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--cmd", action="append", default=[])
    ap.add_argument("--from-log", dest="from_log")
    args = ap.parse_args()

    cwd = os.path.abspath(args.cwd)
    title = args.title or ("tgromov@mac: " + os.path.basename(cwd))
    if args.from_log:
        with open(args.from_log, encoding="utf-8") as f:
            chunks = [("out", f.read().rstrip("\n"))]
    else:
        chunks = run_commands(args.cmd, cwd)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    save_transcript(chunks, os.path.splitext(args.out)[0] + ".txt")
    render(to_lines(chunks), title, args.out)
    for kind, text in chunks:
        sys.stdout.write(("$ " if kind == "cmd" else "") + text + "\n")


if __name__ == "__main__":
    main()
