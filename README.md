# job-portfolio-agent

멀티 에이전트로 공고 분석 + 자소서 + 포트폴리오까지.
채용공고 하나를 넣으면 내 경험 중 맞는 것을 골라 자소서를 쓰고, 요청하면 포트폴리오 수정 안내서까지 만든다.
메인 세션(오케스트레이터)이 에이전트에게 일을 나눠 맡기고, 결과는 코드로 자동 검사한다.

## 흐름

```mermaid
flowchart LR
  U["사용자"] <-->|"요청 · 응답"| O["오케스트레이터<br/>(메인 세션)"]
  O --> A["① 분석<br/>분석 에이전트<br/>공고 분석 + 경험 선별"]
  A --> P["② 계획<br/>자소서: 문항별 경험·순서<br/>포폴: 쪽별 수정 계획"]
  P -->|"사용자 승인"| M["③ 제작<br/>자소서 문항별 답변<br/>포폴 수정 안내서 + Figma Zip"]
  M <-->|"검토 ↔ 수정<br/>(high만, 최대 3회)"| R["④ 검토<br/>검토 에이전트<br/>결과물 평가"]
  R --> F["⑤ 다듬기<br/>사용자와 대화"]
```

| 단계 | 담당 | 하는 일 |
|---|---|---|
| ① 분석 | `analyst` | 공고 분석, 회사 조사, 문항별로 쓸 경험 추천 |
| ② 계획 | 사용자 승인 | 자소서는 추천된 경험·순서를 사용자가 확인한다. 포폴은 `portfolio-designer`의 쪽별 수정 계획을 승인한다 |
| ③ 제작 | `cover-letter-writer`, `portfolio-designer` | 자소서 문항별 답변 / 포폴 수정 안내서 + Figma 플러그인 Zip |
| ④ 검토 | `reviewer` | 기준표로 결과물을 평가해 고칠 목록을 낸다. high 문제가 남아 있으면 제작 에이전트가 고치고 다시 검토한다(최대 3회) |
| ⑤ 다듬기 | 오케스트레이터 + 사용자 | 검토를 통과한 답변을 사용자와 대화하며 다듬는다 |

- 포트폴리오는 요청할 때만 만든다. 기본 결과물은 자소서다.
- 경험 사실의 원천은 Notion 경험정리 하나다. `experience-indexer`가 이를 정리해 두고, `portfolio-reader`가 기존 포폴·자소서를 한 번 읽어 저장해 둔다(공고와 무관한 준비 단계).
- 실행 절차: [.claude/skills/job-apply/SKILL.md](.claude/skills/job-apply/SKILL.md) — Claude Code에서 `/job-apply`

## 결과 검증

### 코드로 검사
단계가 아니라, 결과 파일을 저장할 때마다 자동으로 돌린다. 정답이 정해진 것은 AI에게 맡기지 않는다.

| 스크립트 | 잡는 것 |
|---|---|
| `check_length.py` | 문항별 글자 수가 제한의 90~100% 안에 드는지 |
| `check_numbers.py` | 자소서의 숫자마다 근거 자료에 있는지 |
| `check_analysis.py` | 공고 "원문 인용"이 실제 공고와 다르거나 지어낸 경우 |
| `check_exclusions.py` | 빼기로 한 경험이 결과물에 섞인 경우 |
| `check_layout_diff.py` | 포폴 수정 쪽에서 계획에 없는 요소가 바뀐 경우 |
| `check_commit_msg.py` | 커밋 메시지에 회사 이름·실명이 들어간 경우 (commit-msg 훅) |

### AI로 검토
- 자소서: 문항 일치, 근거, 문항 간 겹침, 자소서↔이력서·포폴 일치, 표현, 문체 등 기준표로 평가
- 포트폴리오: 승인 범위, 디자인 일관성, 가독성, 절차 일치 등 9개 기준으로 평가
- 문항 불일치·근거 없는 사실·문항 간 겹침·확정본과 불일치는 무조건 high로 보고 수정 루프를 돈다. low는 사용자에게 넘긴다.

## 설치

```
pip install -r requirements-dev.txt
python tools/check_commit_msg.py --install   # 회사 이름 커밋 차단 훅
python -m pytest -q
```

## 개인 자료

이력서·자소서·포폴 원본, Notion 내용, 공고, 회사 이름 목록은 모두 `data/`(git 제외)에 둔다.
공고 폴더는 `data/jobs/job-001`처럼 번호로 쓰고, `tests/test_no_private_terms.py`가 커밋되는 파일과 모든 커밋 메시지에 `data/private_terms.json`의 이름이 없는지 검사한다.

`data/`에 필요한 것:

- `library/experiences.json` — 경험 정리본 (`experience-indexer`가 만든다)
- `text/` — 이력서·자소서·포폴에서 뽑은 텍스트 (`tools/extract_text.py`)
- `exclusions.json` — 쓰지 않을 경험 `{"page_ids": [...], "keywords": [...]}`
- `private_terms.json` — 커밋에 쓰면 안 되는 이름 (`tools/add_private_term.py`로 추가)
- `rules.md` — 모든 공고에 통하는 글쓰기 원칙
- `style/anchor-candidates.md`, `style/motivation-examples.md` — 예전에 직접 쓴 답변·지원동기 (문체 기준)
- `jobs/job-NNN/` — `jd.txt`, `questions.json`, `user-notes.md`

## 기록

- [docs/decisions.md](docs/decisions.md) — 설계 결정
- [docs/verification-log.md](docs/verification-log.md) — 오류 증상 → 원인 → 수정 → 재검증
- [docs/example-run/job-001/](docs/example-run/job-001/) — 실제 실행의 검사 결과와 에이전트 실행 기록(회사가 드러나는 분석 원문은 제외)
