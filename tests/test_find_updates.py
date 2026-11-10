"""find_updates: 상위 폴더의 새로 생기거나 바뀐 이력서·자소서·포폴 파일을 찾는다. 이름은 테스트용으로 지어낸 것."""
import os

from find_updates import find_updates


def touch(path, t, text="x"):
    path.write_text(text, encoding="utf-8")
    os.utime(path, (t, t))


def setup(tmp_path):
    src, txt = tmp_path / "src", tmp_path / "text"
    src.mkdir()
    txt.mkdir()
    return src, txt


def test_source_newer_than_its_text_is_changed(tmp_path):
    src, txt = setup(tmp_path)
    touch(txt / "이력서_가.txt", 1000)
    touch(src / "이력서_가.pdf", 2000)
    assert find_updates(src, txt) == {"changed": ["이력서_가.pdf"], "new": []}


def test_up_to_date_source_is_not_reported(tmp_path):
    src, txt = setup(tmp_path)
    touch(src / "이력서_가.pdf", 1000)
    touch(txt / "이력서_가.txt", 2000)
    assert find_updates(src, txt) == {"changed": [], "new": []}


def test_file_without_text_is_new_only_if_newer_than_latest_extraction(tmp_path):
    src, txt = setup(tmp_path)
    touch(txt / "포트폴리오_가.txt", 5000)
    touch(src / "포트폴리오_가.pdf", 4000)
    touch(src / "포트폴리오_옛날.pdf", 1000)   # 예전 파일: 새 것이 아니다
    touch(src / "포트폴리오_새것.pdf", 6000)
    assert find_updates(src, txt) == {"changed": [], "new": ["포트폴리오_새것.pdf"]}


def test_everything_is_new_when_nothing_was_extracted(tmp_path):
    src, txt = setup(tmp_path)
    touch(src / "자기소개서_가.docx", 1000)
    assert find_updates(src, txt)["new"] == ["자기소개서_가.docx"]


def test_only_resume_coverletter_portfolio_documents(tmp_path):
    src, txt = setup(tmp_path)
    touch(txt / "이력서_가.txt", 1000)
    touch(src / "공고캡처.pdf", 9000)
    touch(src / "이력서_메모.txt", 9000)
    touch(src / "자기소개서_가.docx", 9000)
    assert find_updates(src, txt)["new"] == ["자기소개서_가.docx"]
