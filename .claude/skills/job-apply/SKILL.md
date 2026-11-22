---
name: job-apply
description: 채용공고 하나로 자소서를 만든다. 분석 에이전트가 공고 분석·회사 조사·경험 추천을 하고, 사용자 확인 뒤 작성 에이전트가 초안을, 검토 에이전트가 high 문제만 최대 3회 본다. 그 뒤 다듬기는 메인이 사용자와 대화로 한다. 이력서·포폴 안내는 요청할 때만.
---

# job-apply

목적: 공고에 맞는 경험을 골라, 사용자가 확정한 이력서·포폴과 어긋나지 않는 자소서를 쓴다.

## 흐름
```
준비 → analyst → ⏸ 사용자 확인(항상 1회) → writer 초안 → reviewer↔writer (high만, 최대 3회) → 보여 주기 → 대화로 다듬기 → 코드 검사
```

### 1. 준비
- `JOB_DIR = data/jobs/job-NNN`(회사 이름 금지): `jd.txt`, `questions.json`(`count_rule.min_ratio` 기본 0.9. 글자 제한 없는 문항은 `limit` 1000, `min_ratio` 0.8), `user-notes.md`.
- `user-notes.md` 첫 줄에 **이번에 확정한 이력서·포폴 파일 경로**(`data/text/…`)를 적는다. 사용자가 말하지 않았으면 ⏸에서 묻는다.
- `python tools/find_updates.py` → 나온 파일은 `extract_text`로 `data/text/`를 갱신한다. 파일 이름 `[회사 직무] …`의 회사 이름은 `python tools/add_private_term.py`로 먼저 등록한다(보고에 이름을 쓰지 않는다).
- 기본 결과물은 자소서 하나다. 이력서 수정 안내(`resume-guide.md`)·포폴 수정 안내서는 사용자가 요청할 때만.

### 2. analyst
- `JOB_DIR`과 포폴 요청 여부(`PORTFOLIO=yes|no`, 기본 no)만 넘긴다. 검사: `check_analysis`, `check_exclusions`(추천). 실패하면 1회 다시 맡긴다.

### 3. ⏸ 사용자 확인 (항상 1회)
- `recommendation.md`의 "사용자에게 확인할 것"을 3~5줄로 보여 준다: 쓸 경험과 순서, 회사 소재 후보, **확정 파일에 없는 경험**(쓸지), 본인 생각이 필요한 질문, 확인 필요 사실.
- 질문은 답에 따라 결과가 달라지는 것만. 이미 user-notes에 있는 것은 다시 묻지 않는다.
- 답은 `user-notes.md`에 결정 한 줄씩 적는다(대화 원문·날짜는 적지 않는다). 답이 없는 "확인 필요 사실"은 쓰지 않는다고 적는다.

### 4. writer 초안
- cover-letter-writer `MODE=write`. 이력서 안내를 요청받았으면 `RESUME=yes`.

### 5. 검토 루프 (최대 3회)
- reviewer `N=1` → open **high**가 있으면 writer `MODE=revise` → reviewer `N=2`(해결 여부와 새로 생긴 문제만) → … 최대 3회.
- open high가 0이면 끝낸다. low는 루프를 돌리지 않고 4번 결과와 함께 사용자에게 넘긴다.
- 3회 뒤에도 high가 남으면 자료·결정 부족이다. reviewer의 `needs_user` 질문을 한 줄로 묻는다.
- writer·reviewer는 같은 세션을 SendMessage로 이어 부른다. 이어 부를 수 없으면 general-purpose에 "먼저 `.claude/agents/<name>.md`를 읽고 따른다"와 `JOB_DIR`, `MODE`, frontmatter의 `model`을 넣어 새로 부른다.

### 6. 보여 주기 → 대화로 다듬기
- 답변 원문, 남은 low 항목, 사용자가 확인할 것을 보여 준다. 문항을 말할 때는 `questions.json`의 문항 원문도 함께.
- 이후 사용자 피드백은 **메인이 직접** `cover-letter.json`·`.md`를 고친다. 고치기 전에 `.claude/agents/cover-letter-writer.md`의 원칙·문장 지침·금지 표현을 따른다.
- 대화 중 새로 확인한 사실은 `user-notes.md`에 적고, 모든 공고에 통하는 사실이면 Notion 해당 경험 페이지에도 고친다.

### 7. 코드 검사 (저장할 때마다)
- `python tools/check_length.py JOB_DIR/cover-letter.json JOB_DIR/questions.json --out JOB_DIR/checks/length.json`
- `python tools/check_numbers.py JOB_DIR/cover-letter.json --sources data/library/experiences.json data/text/*.txt JOB_DIR/jd.txt JOB_DIR/company-research.md JOB_DIR/user-notes.md --out JOB_DIR/checks/numbers.json`
- `python tools/check_exclusions.py JOB_DIR/cover-letter.json --exclusions data/exclusions.json --out JOB_DIR/checks/exclusions-answer.json`
- 커밋 전 `python -m pytest -q`.

## 포폴 (요청할 때만)
- analyst를 `PORTFOLIO=yes`로 부른다(시작 행·쪽별 표 포함). portfolio-designer `MODE=plan` → ⏸ → `MODE=build` → reviewer 페이지 기준표 → designer `MODE=revise`.
- 새 포폴 PDF가 생겼으면 `extract_layout`과 portfolio-reader(그 파일만)로 `data/design/layouts/`·`data/reads/`를 갱신한다.

## 사실과 규칙의 자리
- 경험 사실의 원천은 Notion 경험정리 하나다. `data/library/experiences.json`은 그 정리본이다. Notion을 크게 고쳤을 때 experience-indexer로 다시 만든다.
- 이 공고에서만 통하는 결정은 `JOB_DIR/user-notes.md`, 모든 공고에 통하는 글쓰기 원칙은 `data/rules.md`. 같은 주제의 줄이 있으면 그 줄을 다듬고 새 줄을 쌓지 않는다. 날짜·원문은 넣지 않는다.
- 사용자가 의견을 물으면 근거로 판단을 말한다.

## 끊겼을 때·오류가 났을 때
- 사용 한도로 끊기면 같은 에이전트를 SendMessage로 이어 부른다.
- 오류는 `docs/verification-log.md`에 증상 → 원인 층 → 수정 → 재검증을 쓴다. 같은 오류가 두 번 나오면 지침이나 코드를 고친다.
