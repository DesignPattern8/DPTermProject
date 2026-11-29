"""단계별 클래스 다이어그램 생성기 (Graphviz).

각 단계는 패키지 -> 클래스 목록과 관계 목록을 가진다.
상태: new(이번 단계에서 추가), changed(이번 단계에서 바뀜), removed(이번 단계에서 사라짐), 그 외 unchanged.
"""
import subprocess
from pathlib import Path

OUT = Path(__file__).parent
OUT.mkdir(exist_ok=True)

FONT = "Noto Sans CJK KR"
STYLE = {
    "new": ("#E6F4EA", "#2E7D32", "solid"),
    "changed": ("#FFF4DB", "#B7791F", "solid"),
    "removed": ("#F2F2F2", "#9E9E9E", "dashed"),
    None: ("#FFFFFF", "#5F6368", "solid"),
}


def node(cid, name, stereo, status):
    fill, border, style = STYLE[status]
    color = "#9E9E9E" if status == "removed" else "#202124"
    st = f'<BR/><FONT POINT-SIZE="9" COLOR="#5F6368">«{stereo}»</FONT>' if stereo else ""
    strike = ("<S>", "</S>") if status == "removed" else ("", "")
    label = (
        f'<<TABLE BORDER="0" CELLPADDING="3"><TR><TD><FONT COLOR="{color}">'
        f"{strike[0]}<B>{name}</B>{strike[1]}</FONT>{st}</TD></TR></TABLE>>"
    )
    return (
        f'  "{cid}" [label={label}, shape=box, style="rounded,filled,{style}", '
        f'fillcolor="{fill}", color="{border}", penwidth={2 if status else 1}];'
    )


EDGE = {
    "uses": 'arrowhead=vee, color="#5F6368"',
    "impl": 'arrowhead=onormal, style=dashed, color="#5F6368"',
    "ext": 'arrowhead=onormal, color="#5F6368"',
    "has": 'arrowtail=diamond, dir=back, color="#5F6368"',
}


def render(stem, title, packages, edges):
    lines = [
        "digraph G {",
        f'  graph [fontname="{FONT}", rankdir=LR, nodesep=0.25, ranksep=0.55, pad=0.2, dpi=220, '
        f'newrank=true, bgcolor="transparent"];',
        f'  node [fontname="{FONT}", fontsize=11, margin="0.06,0.03"];',
        f'  edge [fontname="{FONT}", fontsize=9, arrowsize=0.7];',
    ]
    ids = set()
    for i, (pkg, classes) in enumerate(packages):
        lines.append(f'  subgraph cluster_{i} {{')
        lines.append(
            f'    label=<<B>{pkg}</B>>; labeljust=l; fontsize=12; style="rounded,filled"; '
            f'fillcolor="#F8F9FA"; color="#DADCE0";'
        )
        for c in classes:
            cid, name, stereo, status = (list(c) + [None, None])[:4]
            ids.add(cid)
            lines.append("  " + node(cid, name, stereo, status))
        lines.append("  }")
    for a, b, kind, *rest in edges:
        if a in ids and b in ids:
            lab = f', label="{rest[0]}"' if rest else ""
            lines.append(f'  "{a}" -> "{b}" [{EDGE[kind]}{lab}];')
    lines.append("}")
    dot = "\n".join(lines)
    (OUT / f"{stem}.dot").write_text(dot)
    subprocess.run(["dot", "-Tpng", "-o", str(OUT / f"{stem}.png"), str(OUT / f"{stem}.dot")], check=True)
    subprocess.run(["dot", "-Tsvg", "-o", str(OUT / f"{stem}.svg"), str(OUT / f"{stem}.dot")], check=True)


# ---------------------------------------------------------------- 공통 관계
MODEL_EDGES = [
    ("Resident", "Cell", "impl"),
    ("Neighborhood", "Cell", "impl"),
    ("Neighborhood", "CellChild", "has"),
    ("NeighborhoodState", "Cell", "impl", "Memento"),
    ("Neighborhood", "Direction", "uses"),
]

# ---------------------------------------------------------------- 0. 원본
s0 = [
    ("com.holub.life", [
        ("Life", "Life", "main"),
        ("Universe", "Universe", "JPanel · Singleton · Mediator"),
        ("Clock", "Clock", "Singleton"),
        ("Cell", "Cell", "interface"),
        ("Resident", "Resident", "Leaf"),
        ("Neighborhood", "Neighborhood", "Composite"),
        ("Direction", "Direction", None),
        ("Storable", "Storable / Cell.Memento", "Memento"),
    ]),
    ("com.holub.ui · tools", [
        ("MenuSite", "MenuSite", "Singleton"),
        ("Publisher", "Publisher", "Observer"),
    ]),
]
e0 = [
    ("Life", "Universe", "uses"),
    ("Universe", "Neighborhood", "uses", "보드·그리기·클릭"),
    ("Universe", "Clock", "uses", "tick 구독"),
    ("Universe", "MenuSite", "uses", "Grid 메뉴"),
    ("Clock", "MenuSite", "uses", "Go 메뉴"),
    ("Clock", "Publisher", "uses"),
    ("Resident", "Cell", "impl"),
    ("Neighborhood", "Cell", "impl"),
    ("Neighborhood", "Direction", "uses"),
    ("Universe", "Storable", "uses", "Load/Store"),
]

# ---------------------------------------------------------------- 1. 도메인 분리 (#25)
def s1_packages(st):
    return [
        ("model", [
            ("Cell", "Cell", "interface", st.get("Cell")),
            ("Resident", "Resident", "Leaf", st.get("Resident")),
            ("Neighborhood", "Neighborhood", "Composite", st.get("Neighborhood")),
            ("Direction", "Direction", None),
            ("NeighborhoodState", "NeighborhoodState", "Memento", st.get("NeighborhoodState")),
        ]),
        ("application", [
            ("Clock", "Clock", st.get("ClockStereo", "Singleton"), st.get("Clock")),
            ("GameController", "GameController", "Facade", st.get("GameController")),
        ]),
        ("persistence", [
            ("BoardFileStore", "BoardFileStore", st.get("BFSStereo", "정적 함수"), st.get("BoardFileStore")),
            ("LegacyLifeCodec", "LegacyLifeCodec", st.get("LLCStereo", "정적 함수"), st.get("LegacyLifeCodec")),
        ]),
        ("ui", [
            ("LifeFrame", "LifeFrame", "JFrame", st.get("LifeFrame")),
            ("BoardPanel", "BoardPanel", "JPanel", st.get("BoardPanel")),
            ("BoardRenderer", "BoardRenderer", None, st.get("BoardRenderer")),
            ("GridCoordinateMapper", "GridCoordinateMapper", None),
            ("GameMenu", "GameMenu", None, st.get("GameMenu")),
            ("FileDialogs", "FileDialogs", None),
        ]),
    ]


e1 = [
    ("Life", "LifeFrame", "uses"),
    ("LifeFrame", "BoardPanel", "uses"),
    ("LifeFrame", "GameMenu", "uses"),
    ("BoardPanel", "GameController", "uses", "toggle"),
    ("BoardPanel", "BoardRenderer", "uses"),
    ("BoardPanel", "GridCoordinateMapper", "uses"),
    ("GameMenu", "GameController", "uses", "clear·load·store"),
    ("GameMenu", "Clock", "uses", "Go"),
    ("GameMenu", "FileDialogs", "uses"),
    ("GameController", "Neighborhood", "uses", "Cell 직접"),
    ("GameController", "BoardFileStore", "uses"),
    ("GameController", "LegacyLifeCodec", "uses"),
    ("LegacyLifeCodec", "NeighborhoodState", "uses"),
    ("BoardRenderer", "Neighborhood", "uses", "instanceof"),
    ("Resident", "Cell", "impl"),
    ("Neighborhood", "Cell", "impl"),
    ("Neighborhood", "Direction", "uses"),
    ("NeighborhoodState", "Cell", "impl", "Memento"),
]

s1 = [("(root)", [("Life", "Life", "main"), ("Universe", "Universe", "→ 4개 도메인으로 분리", "removed")])] + s1_packages({
    "Cell": "changed", "Resident": "changed", "Neighborhood": "changed", "NeighborhoodState": "new",
    "Clock": "changed", "GameController": "new", "BoardFileStore": "new", "LegacyLifeCodec": "new",
    "LifeFrame": "new", "BoardPanel": "new", "BoardRenderer": "new", "GameMenu": "new",
})
s1[4][1].append(("FileDialogs", "FileDialogs", None, "new"))
s1[4][1][:] = [c for i, c in enumerate(s1[4][1]) if not (c[0] == "FileDialogs" and len(c) == 3)]
for c in list(s1[4][1]):
    pass
# GridCoordinateMapper도 새로 생김
s1[4][1][:] = [(c if c[0] != "GridCoordinateMapper" else ("GridCoordinateMapper", "GridCoordinateMapper", None, "new")) for c in s1[4][1]]

# ---------------------------------------------------------------- 2. feature
TWO = ("twoplayer", [
    ("TwoPlayerSession", "TwoPlayerSession", "Facade · Subject"),
    ("TwoPlayerGame", "TwoPlayerGame", "State Context"),
    ("Phase", "Phase", "interface · State"),
    ("PlacingPhase", "PlacingPhase", "abstract"),
    ("InitialPlacementPhase", "InitialPlacementPhase", None),
    ("InterventionPhase", "InterventionPhase", None),
    ("SimulationPhase", "SimulationPhase", None),
    ("GameOverPhase", "GameOverPhase", None),
    ("GameJudge", "GameJudge", None),
    ("TwoPlayerBoard", "TwoPlayerBoard", "interface"),
    ("NeighborhoodTwoPlayerBoard", "NeighborhoodTwoPlayerBoard", None),
    ("TwoPlayerResident", "TwoPlayerResident", "Leaf · Prototype"),
])
TWO_UI = ("twoplayer.ui", [
    ("TwoPlayerMode", "TwoPlayerMode", "GameMode"),
    ("TwoPlayerPanel", "TwoPlayerPanel", "Observer"),
    ("TwoPlayerRenderer", "TwoPlayerRenderer", None),
])


def with_status(pkg, status):
    return (pkg[0], [(c[0], c[1], c[2], status) for c in pkg[1]])


FEATURE_EDGES = [
    ("GameController", "CancerGame", "uses"),
    ("CancerGame", "Neighborhood", "uses", "암세포 규칙"),
    ("LifeFrame", "ModeSwitch", "uses"),
    ("ModeSwitch", "GameMode", "uses", "지금 모드 tick"),
    ("ModeSwitch", "Clock", "uses", "리스너 1개"),
    ("ClassicMode", "GameMode", "impl"),
    ("ClassicMode", "GameController", "uses"),
    ("TwoPlayerMode", "GameMode", "impl"),
    ("TwoPlayerMode", "TwoPlayerSession", "uses"),
    ("TwoPlayerMode", "TwoPlayerPanel", "uses"),
    ("TwoPlayerPanel", "TwoPlayerSession", "uses", "click·listener"),
    ("TwoPlayerPanel", "TwoPlayerRenderer", "uses", "snapshot"),
    ("TwoPlayerSession", "TwoPlayerGame", "uses"),
    ("TwoPlayerSession", "NeighborhoodTwoPlayerBoard", "uses"),
    ("TwoPlayerGame", "Phase", "uses", "phase"),
    ("TwoPlayerGame", "TwoPlayerBoard", "uses"),
    ("PlacingPhase", "Phase", "impl"),
    ("SimulationPhase", "Phase", "impl"),
    ("GameOverPhase", "Phase", "impl"),
    ("InitialPlacementPhase", "PlacingPhase", "ext"),
    ("InterventionPhase", "PlacingPhase", "ext"),
    ("SimulationPhase", "GameJudge", "uses"),
    ("NeighborhoodTwoPlayerBoard", "TwoPlayerBoard", "impl"),
    ("NeighborhoodTwoPlayerBoard", "Neighborhood", "uses", "재사용"),
    ("TwoPlayerResident", "Cell", "impl"),
]


def s2_packages(st, two_status=None, extra=None):
    pk = s1_packages(st)
    pk[1][1].append(("CancerGame", "CancerGame", None, st.get("CancerGame")))
    pk[3][1].extend([
        ("GameMode", "GameMode", "interface · Strategy", st.get("GameMode")),
        ("ModeSwitch", "ModeSwitch", None, st.get("ModeSwitch")),
        ("ClassicMode", "ClassicMode", st.get("ClassicStereo", "GameMode · 암세포 게임 포함"), st.get("ClassicMode")),
    ])
    pk.append(with_status(TWO, two_status))
    pk.append(with_status(TWO_UI, two_status))
    return [("(root)", [("Life", "Life", "main")])] + pk


s2 = s2_packages({
    "Cell": "changed", "Resident": "changed", "Neighborhood": "changed",
    "GameController": "changed", "LifeFrame": "changed", "GameMenu": "changed",
    "CancerGame": "new", "GameMode": "new", "ModeSwitch": "new", "ClassicMode": "new",
    "ClassicStereo": "GameMode · 암세포 게임 포함",
}, two_status="new")
e2 = e1 + FEATURE_EDGES

# ---------------------------------------------------------------- 3. refactor A (model)
A_CLASSES = [
    ("Board", "Board", "interface · Facade"),
    ("CompositeBoard", "CompositeBoard", "Facade"),
    ("CellPosition", "CellPosition", "record"),
    ("BoardSnapshot", "BoardSnapshot", "record"),
    ("CancerCell", "CancerCell", "interface"),
]
A_EDGES = [
    ("CompositeBoard", "Board", "impl"),
    ("CompositeBoard", "Neighborhood", "uses", "감쌈"),
    ("Board", "BoardSnapshot", "uses"),
    ("CancerCell", "Cell", "ext"),
    ("Board", "CellPosition", "uses"),
]


def s3_packages(st, a_status=None, two_status=None):
    pk = s2_packages(st, two_status=two_status)
    model = pk[1][1]
    # Resident는 CancerCell 구현으로
    for c in A_CLASSES:
        model.append((c[0], c[1], c[2], a_status))
    return pk


s3 = s3_packages({
    "Cell": "changed", "Resident": "changed", "Neighborhood": "changed", "NeighborhoodState": "changed",
}, a_status="new")
e3 = [e for e in e2 if not (e[0] == "Resident" and e[1] == "Cell")] + A_EDGES + [("Resident", "CancerCell", "impl")]

# ---------------------------------------------------------------- 4. refactor B (application)
B_CLASSES = [
    ("TickSource", "TickSource", "interface · Strategy"),
    ("UtilTimerTickSource", "UtilTimerTickSource", None),
    ("Speed", "Speed", "enum"),
    ("GameListener", "GameListener", "interface · Observer"),
]
B_EDGES = [
    ("Clock", "TickSource", "uses"),
    ("UtilTimerTickSource", "TickSource", "impl"),
    ("Clock", "Speed", "uses"),
    ("GameController", "GameListener", "uses", "알림"),
    ("BoardPanel", "GameListener", "impl", "다시 그리기"),
    ("GameController", "Board", "uses", "synchronized"),
]


def s4_packages(st, b_status=None):
    pk = s3_packages(st)
    app = pk[2][1]
    for c in B_CLASSES:
        app.append((c[0], c[1], c[2], b_status))
    return pk


s4 = s4_packages({"Clock": "changed", "GameController": "changed", "BoardPanel": "changed",
                  "ClockStereo": "생성자 주입"}, b_status="new")
e4 = [e for e in e3 if not (e[0] == "GameController" and e[1] == "Neighborhood")] + B_EDGES

# ---------------------------------------------------------------- 5. refactor C (persistence)
C_CLASSES = [
    ("PatternCodec", "PatternCodec", "interface · Strategy"),
    ("PatternData", "PatternData", "record"),
]
C_EDGES = [
    ("BoardFileStore", "PatternCodec", "uses"),
    ("LegacyLifeCodec", "PatternCodec", "impl"),
    ("LegacyLifeCodec", "PatternData", "uses"),
    ("BoardFileStore", "BoardSnapshot", "uses", "read·writeSnapshot"),
]


def s5_packages(st, c_status=None):
    pk = s4_packages({**st, "ClockStereo": "생성자 주입"})
    per = pk[3][1]
    for c in C_CLASSES:
        per.append((c[0], c[1], c[2], c_status))
    return pk


s5 = s5_packages({"BoardFileStore": "changed", "LegacyLifeCodec": "changed",
                  "BFSStereo": "Facade · 원자적 교체", "LLCStereo": "PatternCodec 구현"}, c_status="new")
e5 = [e for e in e4 if not (e[0] == "GameController" and e[1] == "LegacyLifeCodec")
      and not (e[0] == "LegacyLifeCodec" and e[1] == "NeighborhoodState")] + C_EDGES

# ---------------------------------------------------------------- 6. refactor D (ui) = 최종
D_EDGES = [
    ("SwingUserDialogs", "UserDialogs", "impl"),
    ("GameMenu", "UserDialogs", "uses"),
    ("SwingUserDialogs", "FileDialogs", "uses"),
    ("GameResultAnnouncer", "GameListener", "impl"),
    ("GameResultAnnouncer", "UserDialogs", "uses"),
    ("SinglePlayerMode", "GameMode", "impl"),
    ("SinglePlayerMode", "GameController", "uses", "CancerGame 있음"),
    ("BoardPanel", "PresetPlacement", "uses"),
    ("PresetPlacement", "GameController", "uses", "applyPreset"),
    ("GameController", "PresetCatalog", "uses"),
    ("PresetCatalog", "PatternPreset", "uses"),
]


def s6_packages(st, d_status=None):
    pk = s5_packages({**st, "BFSStereo": "Facade · 원자적 교체", "LLCStereo": "PatternCodec 구현"})
    ui = pk[4][1]
    ui.extend([
        ("UserDialogs", "UserDialogs", "interface · Strategy", d_status),
        ("SwingUserDialogs", "SwingUserDialogs", None, d_status),
        ("GameResultAnnouncer", "GameResultAnnouncer", "Observer", d_status),
        ("SinglePlayerMode", "SinglePlayerMode", "GameMode", d_status),
        ("PresetPlacement", "PresetPlacement", "Preset", d_status),
    ])
    pk[3][1].extend([
        ("PresetCatalog", "PresetCatalog", "Preset", d_status),
        ("PatternPreset", "PatternPreset", "record · Preset", d_status),
    ])
    return pk


s6 = s6_packages({"BoardPanel": "changed", "GameMenu": "changed", "ClassicMode": "changed", "LifeFrame": "changed",
                  "GameController": "changed", "ClassicStereo": "GameMode · 원본 Life"}, d_status="new")
e6 = e5 + D_EDGES
# 최종(색 없음)
s7 = s6_packages({"ClassicStereo": "GameMode · 원본 Life"})

STAGES = [
    ("0-original", "0. 원본 Holub Life (d88f24e)", s0, e0),
    ("1-domains", "1. 도메인 분리 (#25, 3c994a0)", s1, e1),
    ("2-feature", "2. 기능 확장 후: 1인용 암세포 + 2인용", s2, e2),
    ("3-refactor-a", "3. Refactor A (model) 후", s3, e3),
    ("4-refactor-b", "4. Refactor B (application) 후", s4, e4),
    ("5-refactor-c", "5. Refactor C (persistence) 후", s5, e5),
    ("6-refactor-d", "6. Refactor D (ui) 후", s6, e6),
    ("7-final", "7. 최종 (main 73a1b8c)", s7, e6),
]



# ================================================================ 접기 렌더러
def render_focus(stem, title, packages, edges, focus, note=None):
    sub = f'<BR/><FONT POINT-SIZE="11" COLOR="#5F6368">{note}</FONT>' if note else ""
    lines = [
        "digraph G {",
        f'  graph [fontname="{FONT}", rankdir=LR, nodesep=0.22, ranksep=0.5, pad=0.15, dpi=220, '
        f'newrank=true, bgcolor="transparent"];',
        f'  node [fontname="{FONT}", fontsize=11, margin="0.06,0.03"];',
        f'  edge [fontname="{FONT}", fontsize=9, arrowsize=0.7];',
    ]
    owner = {}
    for i, (pkg, classes) in enumerate(packages):
        rows = [(list(c) + [None, None])[:4] for c in classes]
        if pkg in focus:
            lines.append(f'  subgraph cluster_{i} {{')
            lines.append(
                f'    label=<<B>{pkg}</B>>; labeljust=l; fontsize=12; style="rounded,filled"; '
                f'fillcolor="#F8F9FA"; color="#DADCE0";'
            )
            for cid, name, stereo, status in rows:
                owner[cid] = cid
                lines.append("  " + node(cid, name, stereo, status))
            lines.append("  }")
        else:
            pid = f"pkg_{i}"
            cells = []
            for cid, name, stereo, status in rows:
                owner[cid] = pid
                fill, border, _ = STYLE[status]
                color = "#9E9E9E" if status == "removed" else "#3C4043"
                nm = f"<S>{name}</S>" if status == "removed" else name
                cells.append(
                    f'<TR><TD ALIGN="LEFT" BGCOLOR="{fill}"><FONT POINT-SIZE="9" COLOR="{color}">{nm}</FONT></TD></TR>'
                )
            label = (
                f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="1" CELLPADDING="2">'
                f'<TR><TD ALIGN="LEFT"><B>{pkg}</B> <FONT POINT-SIZE="8" COLOR="#80868B">(접음)</FONT></TD></TR>'
                + "".join(cells) + "</TABLE>>"
            )
            lines.append(
                f'  "{pid}" [label={label}, shape=box, style="rounded,filled", fillcolor="#F8F9FA", color="#DADCE0"];'
            )
    seen = set()
    for a, b, kind, *rest in edges:
        if a not in owner or b not in owner:
            continue
        oa, ob = owner[a], owner[b]
        if oa == ob and oa.startswith("pkg_"):
            continue
        collapsed = oa.startswith("pkg_") or ob.startswith("pkg_")
        key = (oa, ob, "uses" if collapsed else kind)
        if key in seen:
            continue
        seen.add(key)
        if collapsed:
            lines.append(f'  "{oa}" -> "{ob}" [arrowhead=vee, color="#BDC1C6"];')
        else:
            lab = f', label="{rest[0]}"' if rest else ""
            lines.append(f'  "{oa}" -> "{ob}" [{EDGE[kind]}{lab}];')
    lines.append("}")
    (OUT / f"{stem}.dot").write_text("\n".join(lines))
    for fmt in ("png",):
        subprocess.run(["dot", f"-T{fmt}", "-o", str(OUT / f"{stem}.{fmt}"), str(OUT / f"{stem}.dot")], check=True)


FOCUS = {
    "0-original": {"com.holub.life", "com.holub.ui · tools"},
    "1-domains": {"(root)", "model", "application", "persistence", "ui"},
    "2-feature": {"twoplayer", "twoplayer.ui", "ui", "application"},
    "3-refactor-a": {"model"},
    "4-refactor-b": {"application"},
    "5-refactor-c": {"persistence"},
    "6-refactor-d": {"ui"},
    "7-final": set(),
}
NOTES = {
    "2-feature": "초록 = 새 클래스, 주황 = 바뀐 클래스. model은 Cell·Resident·Neighborhood에 암세포 메서드 추가",
    "3-refactor-a": "펼친 패키지 = 이번 단계 변경. 나머지는 클래스 목록으로 접음",
    "7-final": "패키지별 클래스 목록. 전체 관계도는 7-final-full.png",
}

if __name__ == "__main__":
    for stem, title, pk, ed in STAGES:
        render_focus(stem, title, pk, ed, FOCUS[stem], NOTES.get(stem))
        print("focus", stem)
    render("7-final-full", "최종 전체 클래스 다이어그램 (main 73a1b8c)", s7, e6)
