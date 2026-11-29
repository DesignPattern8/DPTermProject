"""최종(main 73a1b8c) 클래스 다이어그램을 영역별로 확대한 그림.

gen.py의 최종 단계 데이터(s7, e6)를 그대로 쓴다. 선택한 패키지만 클래스와 관계를 펼치고,
이 영역이 쓰는 다른 패키지의 클래스와, 이 영역의 인터페이스를 구현하는 바깥 클래스는
회색 점선 상자로 표시한다. 바깥에서 이 영역을 "사용"하는 관계는 그쪽 영역 그림에서 보이므로 뺀다.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import gen  # noqa: E402

OUT = Path(__file__).parent
OUT.mkdir(exist_ok=True)
FONT = gen.FONT

UI_SCREEN = {"LifeFrame", "BoardPanel", "BoardRenderer", "GridCoordinateMapper", "GameMenu", "FileDialogs",
             "UserDialogs", "SwingUserDialogs", "GameResultAnnouncer", "PresetPlacement"}
UI_MODE = {"Life", "LifeFrame", "ModeSwitch", "GameMode", "ClassicMode", "SinglePlayerMode"}

# (파일 이름, 제목, 펼칠 패키지 이름 또는 클래스 id 집합, 방향)
AREAS = [
    ("8-1-model", "model: 셀·보드 엔진", {"model"}, "LR"),
    ("8-2-application", "application: 진행 제어와 시계", {"application"}, "LR"),
    ("8-3-persistence", "persistence: 저장·불러오기와 Preset", {"persistence"}, "TB"),
    ("8-4-ui-screen", "ui ①: 화면, 메뉴, 대화상자", UI_SCREEN, "LR"),
    ("8-5-ui-mode", "ui ②: 모드 전환", UI_MODE, "LR"),
    ("8-6-twoplayer", "twoplayer · twoplayer.ui: 2인용 대전", {"twoplayer", "twoplayer.ui"}, "LR"),
]


def plain_node(cid, name, stereo):
    st = f'<BR/><FONT POINT-SIZE="13" COLOR="#5F6368">«{stereo}»</FONT>' if stereo else ""
    label = (
        f'<<TABLE BORDER="0" CELLPADDING="4"><TR><TD><FONT POINT-SIZE="18" COLOR="#202124">'
        f"<B>{name}</B></FONT>{st}</TD></TR></TABLE>>"
    )
    return f'  "{cid}" [label={label}, shape=box, style="rounded,filled", fillcolor="#FFFFFF", color="#5F6368"];'


def render_area(stem, title, focus, packages, edges, rankdir="LR"):
    owner, info = {}, {}
    for pkg, classes in packages:
        for c in classes:
            cid, name, stereo, _ = (list(c) + [None, None])[:4]
            owner[cid] = pkg
            info[cid] = (name, stereo)
    lines = [
        "digraph G {",
        f'  graph [fontname="{FONT}", rankdir={rankdir}, nodesep=0.25, ranksep=0.6, pad=0.25, dpi=200, '
        f'newrank=true, bgcolor="transparent"];',
        f'  node [fontname="{FONT}", margin="0.08,0.04"];',
        f'  edge [fontname="{FONT}", fontsize=15, arrowsize=0.8];',
    ]
    def inside(cid):
        return owner[cid] in focus or cid in focus

    for i, (pkg, classes) in enumerate(packages):
        shown = [c for c in classes if inside(c[0])]
        if not shown:
            continue
        lines.append(f"  subgraph cluster_{i} {{")
        lines.append(
            f'    label=<<B>{pkg}</B>>; labeljust=l; fontsize=20; style="rounded,filled"; '
            f'fillcolor="#F1F3F4"; color="#DADCE0";'
        )
        for c in shown:
            cid, name, stereo, _ = (list(c) + [None, None])[:4]
            lines.append("  " + plain_node(cid, name, stereo))
        lines.append("  }")
    ext = set()
    body = []
    for a, b, kind, *rest in edges:
        if a not in owner or b not in owner:
            continue
        ina, inb = inside(a), inside(b)
        if not (ina or inb):
            continue
        if inb and not ina and kind == "uses":
            continue  # 바깥에서 이 영역을 쓰는 관계는 그 영역의 그림에서 보인다
        for x, isin in ((a, ina), (b, inb)):
            if not isin:
                ext.add(x)
        lab = f', label="{rest[0]}"' if rest else ""
        style = gen.EDGE[kind]
        if not (ina and inb):
            style += ", constraint=true"
        body.append(f'  "{a}" -> "{b}" [{style}{lab}];')
    by_pkg = {}
    for x in sorted(ext):
        by_pkg.setdefault(owner[x], []).append(x)
    for j, (pkg, xs) in enumerate(sorted(by_pkg.items())):
        lines.append(f"  subgraph cluster_ext_{j} {{")
        lines.append(
            f'    label=<<FONT COLOR="#80868B">{pkg} (관련 클래스)</FONT>>; labeljust=l; fontsize=16; '
            f'style="rounded,dashed"; color="#BDC1C6";'
        )
        for x in xs:
            name, _ = info[x]
            lines.append(
                f'    "{x}" [label=<<FONT POINT-SIZE="17" COLOR="#5F6368">{name}</FONT>>, '
                f'shape=box, style="rounded,dashed", color="#9AA0A6"];'
            )
        lines.append("  }")
    lines += body
    lines.append("}")
    (OUT / f"{stem}.dot").write_text("\n".join(lines))
    subprocess.run(["dot", "-Tpng", "-o", str(OUT / f"{stem}.png"), str(OUT / f"{stem}.dot")], check=True)


if __name__ == "__main__":
    for stem, title, focus, rankdir in AREAS:
        render_area(stem, title, focus, gen.s7, gen.e6, rankdir)
        print(stem)
