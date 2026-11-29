# 단계별 클래스 다이어그램

발표 자료에 쓴 클래스 다이어그램입니다. 원본에서 출발해 도메인 분리, 기능 확장, Refactor A~D를 거쳐 최종 구조에 이르는 순서로 그렸습니다.

이 폴더는 새로 추가한 하위 폴더입니다. 상위 `diagrams/`의 원본 UML 파일은 바꾸지 않았습니다.

## 파일

| 파일 | 단계 | 기준 | 펼친 패키지 |
| --- | --- | --- | --- |
| `0-original.png` | 원본 Holub Life | 커밋 `d88f24e` | com.holub.life, com.holub.ui · tools |
| `1-domains.png` | 도메인 분리 (#25) | 커밋 `3c994a0` | (root), model, application, persistence, ui |
| `2-feature.png` | 기능 확장 후 (1인용 암세포, 2인용) | 재구성 | twoplayer, twoplayer.ui, ui, application |
| `3-refactor-a.png` | Refactor A (model) 후 | 재구성 | model |
| `4-refactor-b.png` | Refactor B (application) 후 | 재구성 | application |
| `5-refactor-c.png` | Refactor C (persistence) 후 | 재구성 | persistence |
| `6-refactor-d.png` | Refactor D (ui) 후 | 재구성 | ui |
| `7-final.png` | 최종 패키지 구조 | main `73a1b8c` | 없음 (패키지별 클래스 목록) |
| `7-final-full.png` | 최종 전체 클래스 다이어그램 | main `73a1b8c` | 전체 |
| `8-1-model.png` ~ `8-6-twoplayer.png` | 최종 전체도를 영역별로 확대 | main `73a1b8c` | 아래 "영역별 확대" |

- **재구성:** 2~6단계는 설명 순서(기능 확장 → A → B → C → D)에 맞춘 논리적 재구성입니다. 실제 main 병합 순서는 도메인 분리 → A·B → 1인용 → 2인용 → C·D → 클래식 복원으로 섞여 있어서, 이 그림과 일치하는 커밋은 없습니다.
- **펼친 패키지:** 각 단계에서 바뀐 패키지만 클래스와 관계를 그렸습니다. 나머지 패키지는 클래스 이름 목록으로 접었습니다.
- **생략:** 주요 클래스만 그렸습니다. `PersistenceMapper`와 값 타입 일부는 빠져 있습니다.

## 영역별 확대 (8-1 ~ 8-6)

`7-final-full.png`는 클래스가 많아 슬라이드에서 글자가 읽히지 않아서, 같은 데이터(`gen.py`의 최종 단계)를 영역별로 나눠 그렸습니다.

| 파일 | 영역 |
| --- | --- |
| `8-1-model.png` | model |
| `8-2-application.png` | application |
| `8-3-persistence.png` | persistence |
| `8-4-ui-screen.png` | ui 중 화면·메뉴·대화상자 (LifeFrame, BoardPanel, BoardRenderer, GridCoordinateMapper, GameMenu, FileDialogs, UserDialogs, SwingUserDialogs, GameResultAnnouncer, PresetPlacement) |
| `8-5-ui-mode.png` | 모드 전환 (Life, LifeFrame, ModeSwitch, GameMode, ClassicMode, SinglePlayerMode) |
| `8-6-twoplayer.png` | twoplayer, twoplayer.ui |

- 실선 상자는 그 영역의 클래스, 회색 점선 상자는 관련된 다른 패키지의 클래스입니다.
- 점선 상자로 넣는 것은 이 영역이 쓰는 클래스와, 이 영역의 인터페이스를 구현하는 바깥 클래스뿐입니다. 바깥에서 이 영역을 쓰는 관계는 그쪽 영역의 그림에 있습니다.
- 상태 색(초록·주황)은 쓰지 않습니다.

## 범례

| 표시 | 뜻 |
| --- | --- |
| 초록 배경 | 이 단계에서 추가된 클래스 |
| 주황 배경 | 이 단계에서 바뀐 클래스 |
| 회색 점선, 취소선 | 이 단계에서 사라진 클래스 |
| 빈 삼각형 점선 화살표 | 구현 (implements) |
| 빈 삼각형 실선 화살표 | 상속 (extends) |
| 마름모 | 포함 |
| 열린 화살표 | 사용 |

## 다시 그리기

AGENTS.md 2-5는 PlantUML 원본을 권하지만, 이 그림들은 Graphviz로 그렸습니다. 원본은 `.dot` 파일이고, `.dot`과 `.png`는 `gen.py`(0~7)와 `detail.py`(8-1~8-6)가 만듭니다.

```
cd "diagrams/class diagram/evolution"
python3 gen.py
python3 detail.py
```

- 필요한 것: Python 3, Graphviz(`dot`), 글꼴 Noto Sans CJK KR
- 클래스와 관계는 `gen.py` 안의 단계별 목록에 있습니다. 코드가 바뀌면 그 목록을 고친 뒤 다시 실행합니다.
- Graphviz나 글꼴 버전이 다르면 `.dot`이 같아도 png 결과가 조금 달라질 수 있습니다.
