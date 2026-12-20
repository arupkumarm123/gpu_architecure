#!/usr/bin/env python3
"""Generates every diagram in this course as an SVG file.

Run from the repository root:  python3 diagrams/make_diagrams.py
No third-party packages are needed. Edit a function, rerun, commit the SVG.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

INK = "#1f2937"
MUTED = "#6b7280"
# (fill, stroke) pairs
BLUE = ("#dbeafe", "#2563eb")
GREEN = ("#dcfce7", "#16a34a")
ORANGE = ("#ffedd5", "#ea580c")
PURPLE = ("#ede9fe", "#7c3aed")
GREY = ("#f3f4f6", "#9ca3af")
RED = ("#fee2e2", "#dc2626")
YELLOW = ("#fef9c3", "#ca8a04")
WHITE = ("#ffffff", "#9ca3af")


class Svg:
    def __init__(self, width, height, title):
        self.w, self.h = width, height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" font-family="Helvetica, Arial, sans-serif">',
            f"<title>{title}</title>",
            "<defs>"
            '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
            "</defs>",
            # An explicit background keeps the figure readable in GitHub's dark mode.
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        ]
        self.text(width / 2, 30, title, size=19, weight="bold")

    def rect(self, x, y, w, h, colour=GREY, rx=6, dash=False, width=1.5):
        dash_attr = ' stroke-dasharray="6 4"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{colour[0]}" '
            f'stroke="{colour[1]}" stroke-width="{width}"{dash_attr}/>'
        )

    def text(self, x, y, s, size=14, anchor="middle", weight="normal", fill=INK, italic=False):
        style = ' font-style="italic"' if italic else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}"{style}>{s}</text>'
        )

    def box(self, x, y, w, h, label, colour=GREY, size=14, weight="normal", sub=None, rx=6):
        """A rectangle with a centred label. `label` may contain newlines. `sub` is a smaller second line."""
        self.rect(x, y, w, h, colour, rx)
        lines = label.split("\n")
        total = len(lines) * (size + 4) + ((size - 1 + 4) if sub else 0)
        cy = y + h / 2 - total / 2 + size
        for line in lines:
            self.text(x + w / 2, cy, line, size=size, weight=weight)
            cy += size + 4
        if sub:
            self.text(x + w / 2, cy - 2, sub, size=size - 2, fill=MUTED)

    def line(self, x1, y1, x2, y2, colour=INK, width=1.5, dash=False):
        dash_attr = ' stroke-dasharray="5 4"' if dash else ""
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{width}"{dash_attr}/>')

    def arrow(self, x1, y1, x2, y2, label=None, both=False, width=1.8, label_dy=-7, size=12):
        start = ' marker-start="url(#arrow)"' if both else ""
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="{width}" marker-end="url(#arrow)"{start}/>'
        )
        if label:
            self.text((x1 + x2) / 2, (y1 + y2) / 2 + label_dy, label, size=size, fill=MUTED)

    def save(self, name):
        self.parts.append("</svg>")
        (OUT / name).write_text("\n".join(self.parts) + "\n", encoding="utf-8")
        print("wrote", name)


def cpu_vs_gpu():
    s = Svg(900, 490, "Where the transistors go: CPU and GPU")
    # CPU
    s.rect(40, 60, 380, 345, WHITE, rx=10, width=2)
    s.text(230, 85, "CPU: a few powerful cores", size=15, weight="bold")
    s.box(60, 100, 340, 70, "Control logic", ORANGE, sub="branch prediction, out-of-order execution")
    for i in range(4):
        s.box(60 + i * 87, 185, 79, 80, f"Core {i}", BLUE, sub="wide ALUs")
    s.box(60, 280, 340, 95, "Cache", GREEN, sub="large L1, L2 and L3: most of the chip area")
    # GPU
    s.rect(480, 60, 380, 345, WHITE, rx=10, width=2)
    s.text(670, 85, "GPU: thousands of simple cores", size=15, weight="bold")
    for row in range(4):
        y = 100 + row * 70
        s.rect(500, y, 26, 60, ORANGE, rx=3)
        s.rect(530, y, 26, 60, GREEN, rx=3)
        for col in range(14):
            for sub in range(3):
                s.rect(562 + col * 20, y + sub * 20.5, 17, 17.5, BLUE, rx=2, width=1)
    s.text(670, 393, "each row: small control + small cache + many arithmetic units", size=12, fill=MUTED)
    # legend and message
    for i, (colour, name) in enumerate([(ORANGE, "control"), (GREEN, "cache"), (BLUE, "arithmetic")]):
        s.rect(300 + i * 115, 426, 16, 16, colour, rx=3)
        s.text(322 + i * 115, 439, name, size=13, anchor="start")
    s.text(230, 472, "optimised for latency: finish ONE task quickly", size=13, italic=True)
    s.text(670, 472, "optimised for throughput: finish MANY tasks per second", size=13, italic=True)
    s.save("01-cpu-vs-gpu.svg")


def graphics_pipeline():
    s = Svg(960, 400, "The graphics pipeline that shaped the GPU")
    stages = [
        ("Vertex\ndata", GREY, "triangles"),
        ("Vertex\nshader", BLUE, "per vertex"),
        ("Primitive\nassembly", GREY, "fixed"),
        ("Rasteriser", GREY, "fixed"),
        ("Fragment\nshader", BLUE, "per pixel"),
        ("Output\nmerger", GREY, "depth, blend"),
        ("Frame\nbuffer", GREEN, "image"),
    ]
    x, w, gap = 30, 108, 24
    for i, (label, colour, sub) in enumerate(stages):
        s.box(x + i * (w + gap), 80, w, 90, label, colour, sub=sub, weight="bold")
        if i < len(stages) - 1:
            s.arrow(x + i * (w + gap) + w + 2, 125, x + (i + 1) * (w + gap) - 2, 125)
    s.rect(30, 200, 16, 16, BLUE, rx=3)
    s.text(54, 213, "programmable stage: a small program run once per element", size=13, anchor="start")
    s.rect(500, 200, 16, 16, GREY, rx=3)
    s.text(524, 213, "fixed-function stage", size=13, anchor="start")
    # the key insight
    s.rect(30, 240, 900, 135, YELLOW, rx=10)
    s.text(480, 268, "Why this pipeline led to massively parallel hardware", size=15, weight="bold")
    s.text(480, 296, "A frame has millions of vertices and pixels. Each one runs the SAME short program,", size=14)
    s.text(480, 318, "and the result for one does not depend on the result for another.", size=14)
    s.text(480, 350, "Same program + independent data + huge count = one instruction stream driving many lanes.", size=14, weight="bold")
    s.save("02-graphics-pipeline.svg")


def system_view():
    s = Svg(940, 460, "A GPU in a computer: two processors, two memories")
    # host
    s.rect(30, 60, 370, 330, WHITE, rx=10, width=2)
    s.text(215, 85, "Host", size=16, weight="bold")
    s.box(60, 105, 310, 80, "CPU", BLUE, weight="bold", sub="runs the operating system and your program")
    s.box(60, 215, 310, 80, "System memory (RAM)", GREEN, weight="bold", sub="large; shared by everything")
    s.box(60, 320, 145, 50, "Storage", GREY)
    s.box(225, 320, 145, 50, "Network", GREY)
    s.arrow(215, 187, 215, 213, both=True)
    # device
    s.rect(540, 60, 370, 330, WHITE, rx=10, width=2)
    s.text(725, 85, "Device (graphics card)", size=16, weight="bold")
    s.box(570, 105, 310, 80, "GPU", BLUE, weight="bold", sub="thousands of cores; runs kernels and shaders")
    s.box(570, 215, 310, 80, "Device memory (VRAM)", GREEN, weight="bold", sub="smaller; very high bandwidth; GPU only")
    s.box(570, 320, 310, 50, "Display outputs", GREY)
    s.arrow(725, 187, 725, 213, both=True)
    # link
    s.arrow(402, 230, 538, 230, both=True, width=3)
    s.box(412, 150, 116, 56, "PCI Express", ORANGE, size=13, weight="bold", sub="the bottleneck")
    s.text(470, 258, "commands, data", size=12, fill=MUTED)
    s.text(470, 274, "copies both ways", size=12, fill=MUTED)
    s.text(470, 425, "Data must cross the link before the GPU can use it. The link is far slower than either memory.", size=14, italic=True)
    s.save("03-system-view.svg")


def gpu_chip():
    s = Svg(960, 520, "Inside a GPU: many streaming multiprocessors")
    # chip
    s.rect(30, 60, 440, 420, WHITE, rx=10, width=2)
    s.text(250, 84, "GPU chip", size=16, weight="bold")
    s.box(50, 96, 400, 34, "Host interface and work distributor", ORANGE, size=13)
    for cluster in range(2):
        cx = 50 + cluster * 205
        s.rect(cx, 142, 195, 222, GREY, rx=8, dash=True)
        s.text(cx + 97, 160, f"cluster of SMs", size=12, fill=MUTED)
        for row in range(4):
            for col in range(3):
                highlight = cluster == 1 and row == 1 and col == 2
                s.box(cx + 10 + col * 60, 170 + row * 47, 54, 40, "SM", PURPLE if highlight else BLUE, size=13, weight="bold")
    s.box(50, 376, 400, 38, "L2 cache (shared by all SMs)", GREEN, size=13)
    s.box(50, 424, 400, 40, "Memory controllers  ->  device memory (VRAM)", GREY, size=13)
    # zoom lines
    s.line(444, 217, 520, 60, colour=PURPLE[1], dash=True)
    s.line(444, 257, 520, 480, colour=PURPLE[1], dash=True)
    # one SM
    s.rect(520, 60, 410, 420, ("#faf5ff", PURPLE[1]), rx=10, width=2)
    s.text(725, 84, "One streaming multiprocessor (SM)", size=16, weight="bold")
    s.box(540, 98, 370, 44, "Warp schedulers", ORANGE, size=13, weight="bold", sub="choose which warp runs each cycle")
    s.box(540, 152, 370, 44, "Register file", YELLOW, size=13, weight="bold", sub="private registers for every thread on the SM")
    labels = ["Integer\nunits", "Floating\npoint units", "Load /\nstore units", "Special\nfunction"]
    for i, label in enumerate(labels):
        s.box(540 + i * 94, 206, 88, 74, label, BLUE, size=12)
    s.text(725, 298, "arithmetic units: one operation applied across all lanes of a warp", size=12, fill=MUTED)
    s.box(540, 310, 370, 52, "L1 cache and shared memory", GREEN, size=13, weight="bold", sub="on-chip, fast, visible to one thread block")
    s.box(540, 372, 180, 50, "Matrix units", PURPLE, size=13, sub="for AI workloads")
    s.box(730, 372, 180, 50, "Ray tracing and\ntexture units", PURPLE, size=12)
    s.text(725, 452, "Details and counts differ by vendor and generation.", size=12, fill=MUTED, italic=True)
    s.save("04-gpu-chip.svg")


def simd_simt():
    s = Svg(960, 430, "Three ways to execute one instruction stream")
    panels = [
        (30, "Scalar", "one instruction, one data item"),
        (340, "SIMD", "one instruction, one wide register"),
        (650, "SIMT (GPU)", "one instruction, many threads"),
    ]
    for x, name, subtitle in panels:
        s.rect(x, 60, 280, 300, WHITE, rx=10, width=2)
        s.text(x + 140, 86, name, size=16, weight="bold")
        s.text(x + 140, 106, subtitle, size=12, fill=MUTED)
        s.box(x + 70, 120, 140, 34, "add r1, r2, r3", ORANGE, size=13)
    # scalar
    s.arrow(170, 156, 170, 190)
    s.box(145, 195, 50, 50, "a+b", BLUE, size=13)
    s.text(170, 285, "1 result per instruction", size=13)
    s.text(170, 330, "CPU core, classic mode", size=12, fill=MUTED)
    # simd
    s.arrow(480, 156, 480, 190)
    for i in range(8):
        s.rect(360 + i * 30, 195, 30, 50, BLUE, rx=0)
    s.text(480, 262, "8 values in one register", size=12, fill=MUTED)
    s.text(480, 285, "width fixed by the instruction set", size=13)
    s.text(480, 307, "programmer or compiler packs the data", size=12, fill=MUTED)
    s.text(480, 330, "CPU vector extensions", size=12, fill=MUTED)
    # simt
    s.arrow(790, 156, 790, 190)
    for i in range(8):
        s.rect(670 + i * 30, 195, 26, 50, BLUE, rx=4)
        s.text(683 + i * 30, 225, f"t{i}", size=11)
    s.text(790, 262, "... 32 lanes in a warp", size=12, fill=MUTED)
    s.text(790, 285, "each thread has its own registers", size=13)
    s.text(790, 307, "threads may branch independently", size=12, fill=MUTED)
    s.text(790, 330, "you write scalar code for ONE thread", size=12, fill=MUTED)
    s.text(480, 392, "SIMT gives the efficiency of SIMD with the programming model of threads.", size=14, weight="bold")
    s.text(480, 414, "The hardware, not the programmer, groups threads and runs them in lockstep.", size=13, italic=True)
    s.save("05-simd-vs-simt.svg")


def divergence():
    s = Svg(960, 470, "Branch divergence inside one warp (8 lanes shown)")
    lanes = 8
    cond = [True, True, False, True, False, False, True, False]
    steps = [
        ("evaluate\nif (x > 0)", [True] * lanes, ORANGE),
        ("then-branch\ninstruction 1", cond, GREEN),
        ("then-branch\ninstruction 2", cond, GREEN),
        ("else-branch\ninstruction 1", [not c for c in cond], PURPLE),
        ("else-branch\ninstruction 2", [not c for c in cond], PURPLE),
        ("after the if\n(reconverged)", [True] * lanes, BLUE),
    ]
    x0, y0, cw, ch = 190, 100, 118, 34
    s.text(95, 82, "lane", size=13, weight="bold")
    for lane in range(lanes):
        s.text(95, y0 + lane * ch + 22, f"thread {lane}   x {'> 0' if cond[lane] else '<= 0'}", size=12)
    for i, (label, active, colour) in enumerate(steps):
        x = x0 + i * (cw + 8)
        for j, line in enumerate(label.split("\n")):
            s.text(x + cw / 2, 68 + j * 15, line, size=12, weight="bold")
        for lane in range(lanes):
            on = active[lane]
            s.rect(x, y0 + lane * ch, cw, ch - 5, colour if on else GREY, rx=4, dash=not on)
            s.text(x + cw / 2, y0 + lane * ch + 20, "runs" if on else "masked", size=11, fill=INK if on else MUTED)
        used = sum(active)
        s.text(x + cw / 2, y0 + lanes * ch + 16, f"{used} of {lanes} lanes busy", size=12, fill=MUTED)
    s.arrow(x0, 415, x0 + 6 * (cw + 8) - 8, 415, label="time", label_dy=-8)
    s.text(480, 448, "Both sides of the branch are executed one after the other. Masked lanes wait and do no useful work.", size=14, italic=True)
    s.save("06-branch-divergence.svg")


def warp_scheduling():
    s = Svg(960, 420, "Hiding memory latency by switching between warps")
    x0, slot, rows = 150, 62, 4
    # pattern per warp: E = executing, W = waiting for memory, R = ready but not chosen
    pattern = [
        "EWWWEWWWEWWW",
        "REWWWEWWWEWW",
        "RREWWWEWWWEW",
        "RRREWWWEWWWE",
    ]
    colours = {"E": BLUE, "W": GREY, "R": YELLOW}
    labels = {"E": "run", "W": "wait", "R": "ready"}
    for r in range(rows):
        y = 80 + r * 52
        s.text(85, y + 26, f"warp {r}", size=14, weight="bold")
        for c, ch in enumerate(pattern[r]):
            s.rect(x0 + c * slot, y, slot - 4, 40, colours[ch], rx=4, dash=(ch == "W"))
            s.text(x0 + c * slot + (slot - 4) / 2, y + 25, labels[ch], size=11, fill=MUTED if ch == "W" else INK)
    y = 80 + rows * 52 + 14
    s.text(85, y + 26, "SM core", size=14, weight="bold")
    for c in range(12):
        s.rect(x0 + c * slot, y, slot - 4, 40, GREEN, rx=4)
        s.text(x0 + c * slot + (slot - 4) / 2, y + 25, f"w{c % 4}", size=12, weight="bold")
    s.arrow(x0, y + 62, x0 + 12 * slot - 4, y + 62, label="time", label_dy=-8)
    s.text(480, 392, "Each warp spends most of its time waiting for memory. With enough warps, the core is never idle.", size=14, italic=True)
    s.text(480, 412, "Switching costs nothing: every warp keeps its own registers on the chip.", size=13, fill=MUTED)
    s.save("07-warp-scheduling.svg")


def memory_hierarchy():
    s = Svg(1000, 500, "The GPU memory hierarchy")
    levels = [
        (300, "Registers", "private to one thread", BLUE),
        (400, "Shared memory and L1 cache", "one SM; shared memory is visible to one thread block", GREEN),
        (500, "L2 cache", "shared by the whole GPU", YELLOW),
        (600, "Device memory (VRAM)", "gigabytes; all threads; off-chip", ORANGE),
        (700, "Host memory (RAM)", "across PCI Express; not directly usable by kernels", GREY),
    ]
    cx, y, h = 420, 62, 62
    for i, (w, name, sub, colour) in enumerate(levels):
        s.box(cx - w / 2, y + i * (h + 14), w, h, name, colour, size=15, weight="bold", sub=sub)
    s.line(50, y + 4 * (h + 14) - 7, 785, y + 4 * (h + 14) - 7, colour=RED[1], dash=True, width=2)
    s.text(792, y + 4 * (h + 14) - 3, "host below", size=12, fill=RED[1], anchor="start")
    s.line(50, y + 3 * (h + 14) - 7, 785, y + 3 * (h + 14) - 7, colour=MUTED, dash=True)
    s.text(792, y + 3 * (h + 14) - 3, "off-chip below", size=12, fill=MUTED, anchor="start")
    # side arrows
    s.arrow(915, y + 5 * (h + 14) - 20, 915, y + 6, width=2.5)
    s.text(915, y + 5 * (h + 14) + 2, "faster", size=13, weight="bold")
    s.text(915, y + 5 * (h + 14) + 20, "smaller", size=13, weight="bold")
    s.arrow(960, y + 6, 960, y + 5 * (h + 14) - 20, width=2.5)
    s.text(960, y - 8, "larger", size=13, weight="bold")
    s.text(500, 472, "Good GPU code keeps hot data high in this stack and crosses the dashed lines as rarely as it can.", size=14, italic=True)
    s.save("08-memory-hierarchy.svg")


def coalescing():
    s = Svg(960, 520, "Memory access patterns: coalesced and scattered")
    lanes, cell = 8, 40
    # coalesced
    s.text(250, 70, "Coalesced: lane i reads element i", size=15, weight="bold")
    for i in range(lanes):
        s.box(90 + i * cell, 85, cell - 4, 30, f"t{i}", BLUE, size=12)
        s.arrow(90 + i * cell + 18, 117, 90 + i * cell + 18, 158, width=1.3)
    s.rect(84, 160, lanes * cell + 8, 40, GREEN, rx=4)
    for i in range(8):
        s.rect(90 + i * cell, 165, cell - 4, 30, WHITE, rx=2, width=1)
        s.text(90 + i * cell + 18, 185, str(i), size=11, fill=MUTED)
    s.text(250, 222, "one contiguous chunk  ->  one memory transaction", size=13)
    # scattered
    s.text(710, 70, "Scattered: lanes read far-apart elements", size=15, weight="bold")
    targets = [3, 11, 0, 14, 6, 9, 1, 12]
    for i in range(lanes):
        s.box(550 + i * cell, 85, cell - 4, 30, f"t{i}", BLUE, size=12)
    for chunk in range(4):
        s.rect(546 + chunk * 84, 160, 82, 40, RED, rx=4)
    for i in range(16):
        s.rect(550 + i * 20.5, 165, 17, 30, WHITE, rx=2, width=1)
    for i, t in enumerate(targets):
        s.arrow(550 + i * cell + 18, 117, 550 + t * 20.5 + 8.5, 163, width=1.1)
    s.text(710, 222, "four separate chunks  ->  four transactions for the same work", size=13)
    # AoS vs SoA
    s.line(40, 250, 920, 250, colour=MUTED, dash=True)
    s.text(480, 280, "Data layout decides the pattern", size=15, weight="bold")
    s.text(130, 318, "Array of structs", size=13, weight="bold", anchor="start")
    for i in range(12):
        field = "xyz"[i % 3]
        colour = ORANGE if field == "x" else GREY
        s.box(300 + i * 46, 298, 42, 32, f"{field}{i // 3}", colour, size=12)
    s.text(130, 352, "reading every x skips over y and z: wasted bandwidth", size=12, fill=MUTED, anchor="start")
    s.text(130, 404, "Struct of arrays", size=13, weight="bold", anchor="start")
    for i in range(4):
        s.box(300 + i * 46, 384, 42, 32, f"x{i}", ORANGE, size=12)
        s.box(300 + 190 + i * 46, 384, 42, 32, f"y{i}", GREY, size=12)
        s.box(300 + 380 + i * 46, 384, 42, 32, f"z{i}", GREY, size=12)
    s.text(130, 438, "reading every x touches one dense run: every byte fetched is used", size=12, fill=MUTED, anchor="start")
    s.text(480, 492, "Neighbouring threads should touch neighbouring memory.", size=14, weight="bold")
    s.save("09-memory-access-patterns.svg")


def mapping():
    s = Svg(940, 480, "How software constructs map onto hardware")
    rows = [
        ("Grid", "all the threads of one kernel launch", "Whole GPU", "blocks are spread across every SM", BLUE),
        ("Thread block", "threads that share memory and can synchronise", "One SM", "a block runs entirely on a single SM", GREEN),
        ("Warp", "32 consecutive threads of a block", "One scheduling unit", "executed in lockstep by the SM", ORANGE),
        ("Thread", "one copy of the kernel", "One lane", "own registers; a slot in each unit", PURPLE),
    ]
    s.text(215, 70, "Software (what you write)", size=15, weight="bold")
    s.text(725, 70, "Hardware (what runs it)", size=15, weight="bold")
    for i, (sw, sw_sub, hw, hw_sub, colour) in enumerate(rows):
        y = 88 + i * 82
        inset = i * 14
        s.box(40 + inset, y, 350 - 2 * inset, 64, sw, colour, size=15, weight="bold", sub=sw_sub)
        s.box(550 + inset, y, 350 - 2 * inset, 64, hw, colour, size=15, weight="bold", sub=hw_sub)
        s.arrow(392 - inset, y + 32, 548 + inset, y + 32, label="runs on", size=11)
    s.text(470, 430, "You choose the grid and block sizes. The hardware forms the warps and decides which SM gets which block.", size=13, italic=True)
    s.text(470, 454, "Blocks may run in any order, so a block must never depend on another block's results.", size=13, weight="bold")
    s.save("10-software-to-hardware.svg")


def data_path():
    s = Svg(960, 430, "Moving data to the GPU: pageable and pinned memory")
    # pageable path
    s.text(480, 72, "Ordinary (pageable) host memory: two copies", size=15, weight="bold")
    s.box(40, 90, 200, 64, "Your buffer", GREEN, weight="bold", sub="pageable; the OS may move it")
    s.box(310, 90, 200, 64, "Staging buffer", YELLOW, weight="bold", sub="pinned; made by the driver")
    s.box(580, 90, 110, 64, "PCI\nExpress", ORANGE, size=13, weight="bold")
    s.box(750, 90, 180, 64, "Device memory", BLUE, weight="bold")
    s.arrow(242, 122, 308, 122, label="copy 1", size=11)
    s.arrow(512, 122, 578, 122, label="copy 2", size=11)
    s.arrow(692, 122, 748, 122)
    # pinned path
    s.text(480, 222, "Pinned (page-locked) host memory: one copy", size=15, weight="bold")
    s.box(40, 240, 200, 64, "Your buffer", YELLOW, weight="bold", sub="pinned; fixed physical pages")
    s.box(580, 240, 110, 64, "PCI\nExpress", ORANGE, size=13, weight="bold")
    s.box(750, 240, 180, 64, "Device memory", BLUE, weight="bold")
    s.arrow(242, 272, 578, 272, label="direct transfer; can run asynchronously", size=11)
    s.arrow(692, 272, 748, 272)
    s.rect(40, 334, 890, 72, GREY, rx=10)
    s.text(485, 360, "Pinned memory is faster to transfer but cannot be swapped out by the operating system.", size=13)
    s.text(485, 384, "Pin the buffers you transfer often. Pinning everything starves the rest of the system.", size=13, weight="bold")
    s.save("11-data-path.svg")


def occupancy():
    s = Svg(940, 430, "What limits how many threads an SM can hold")
    s.text(470, 66, "Every thread block placed on an SM takes a share of fixed resources", size=14, fill=MUTED)
    resources = [
        ("Register file", "threads x registers per thread", [0.25, 0.25, 0.25, 0.25], BLUE),
        ("Shared memory", "bytes requested per block", [0.45, 0.45], GREEN),
        ("Warp slots", "warps per block", [0.2, 0.2, 0.2, 0.2], ORANGE),
    ]
    x0, width = 250, 560
    for i, (name, sub, shares, colour) in enumerate(resources):
        y = 92 + i * 86
        s.text(40, y + 24, name, size=15, weight="bold", anchor="start")
        s.text(40, y + 44, sub, size=12, fill=MUTED, anchor="start")
        s.rect(x0, y, width, 54, WHITE, rx=6)
        x = x0
        for j, share in enumerate(shares):
            s.box(x + 3, y + 4, share * width - 6, 46, f"block {j}", colour, size=12)
            x += share * width
        free = 1 - sum(shares)
        if free > 0.01:
            s.text(x + free * width / 2, y + 32, "free", size=12, fill=MUTED)
        s.text(x0 + width + 14, y + 32, f"fits {len(shares)}", size=13, weight="bold", anchor="start")
    s.rect(40, 352, 860, 58, YELLOW, rx=10)
    s.text(470, 376, "The tightest resource decides. Here shared memory allows only 2 blocks, so the SM runs 2, not 4.", size=13, weight="bold")
    s.text(470, 396, "Fewer resident warps means fewer chances to hide memory latency (previous figure).", size=13)
    s.save("12-occupancy.svg")


if __name__ == "__main__":
    cpu_vs_gpu()
    graphics_pipeline()
    system_view()
    gpu_chip()
    simd_simt()
    divergence()
    warp_scheduling()
    memory_hierarchy()
    coalescing()
    mapping()
    data_path()
    occupancy()
