# job-portfolio-agent

채용공고 하나를 넣으면 내 경험 중 맞는 것을 골라 자소서를 쓰는 Claude Code 에이전트 묶음이다.
LLM이 틀리기 쉬운 부분(인용, 숫자, 글자 수, 빼야 할 경험)은 정답이 있는 코드로 검사한다.

## 흐름

```
공고 분석(analyst) → 사용자 확인 1회 → 초안(cover-letter-writer)
  → 검토(reviewer) ↔ 수정, high 문제만 최대 3회 → 사용자와 대화로 다듬기 → 코드 검사
```

- 메인 세션이 오케스트레이터다. 에이전트에게 일을 나눠 맡기고, 결과는 코드로 검사하고, 마지막 다듬기는 사용자와 직접 대화로 한다.
- 실행 절차: [.claude/skills/job-apply/SKILL.md](.claude/skills/job-apply/SKILL.md) — Claude Code에서 `/job-apply`
- 경험 사실의 원천은 Notion 경험정리 하나다. `experience-indexer`가 이를 `data/library/experiences.json`으로 정리한다.
- 이력서 수정 안내와 포트폴리오 수정 안내서(`portfolio-reader`, `portfolio-designer`)는 요청할 때만 만든다.

## 에이전트

| 에이전트 | 하는 일 |
|---|---|
| `analyst` | 공고 분석, 회사 조사, 문항별 경험 추천과 사용자에게 물을 것 |
| `cover-letter-writer` | 초안 작성, 검토 결과(high)로 수정 |
| `reviewer` | 기준표로 평가해 고칠 목록을 낸다. 파일은 고치지 않는다 |
| `experience-indexer` | Notion 경험정리 → 자료 창고 JSON (Notion이 바뀌었을 때만) |
| `portfolio-reader` / `portfolio-designer` | 기존 포폴 읽기 / 쪽별 수정 안내와 Figma 시안 (요청 시) |

## 코드 검사 (`tools/`)

| 스크립트 | 잡는 것 |
|---|---|
| `check_analysis.py` | 공고 "원문 인용"이 실제 공고와 다르거나 지어낸 경우 |
| `check_numbers.py` | 자소서의 숫자가 원자료에 없는 경우 |
| `check_length.py` | 문항별 글자 수가 제한의 90~100% 안에 드는지 (기본값) |
| `check_exclusions.py` | 빼기로 한 경험이 결과물에 섞인 경우 |
| `check_layout_diff.py` | 포폴 수정 쪽에서 계획에 없는 요소가 바뀐 경우 |
| `check_commit_msg.py` | 커밋 메시지에 회사 이름·실명이 들어간 경우 (commit-msg 훅) |

그 밖에 `extract_text.py`(PDF·DOCX → 텍스트), `find_updates.py`(새로 생기거나 바뀐 지원 파일 찾기), `extract_layout.py`·`start_spec.py`·`figma/`(포폴 쪽 배치 추출과 Figma 플러그인 빌드)가 있다.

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
- `text/` — 이력서·자소서·포폴에서 뽑은 텍스트
- `exclusions.json` — 쓰지 않을 경험 `{"page_ids": [...], "keywords": [...]}`
- `private_terms.json` — 커밋에 쓰면 안 되는 이름 (`tools/add_private_term.py`로 추가)
- `rules.md` — 모든 공고에 통하는 글쓰기 원칙
- `style/anchor-candidates.md`, `style/motivation-examples.md` — 예전에 직접 쓴 답변·지원동기 (문체 기준)
- `jobs/job-NNN/` — `jd.txt`, `questions.json`, `user-notes.md`

## 기록

- [docs/decisions.md](docs/decisions.md) — 설계 결정
- [docs/verification-log.md](docs/verification-log.md) — 오류 증상 → 원인 → 수정 → 재검증
- [docs/example-run/job-001/](docs/example-run/job-001/) — 실제 실행의 검사 결과와 에이전트 실행 기록(회사가 드러나는 분석 원문은 제외)
