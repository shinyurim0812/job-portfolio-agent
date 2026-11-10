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


def test_bracket_named_file_without_text_is_new(tmp_path):
    src, txt = setup(tmp_path)
    touch(src / "[가회사 직무] 이력서.pdf", 1000)
    touch(src / "[가회사 직무] 포트폴리오.pdf", 1000)
    assert find_updates(src, txt)["new"] == ["[가회사 직무] 이력서.pdf", "[가회사 직무] 포트폴리오.pdf"]


def test_old_style_file_without_text_is_not_new(tmp_path):
    src, txt = setup(tmp_path)
    touch(src / "포트폴리오_옛날.pdf", 9000)
    assert find_updates(src, txt) == {"changed": [], "new": []}


def test_extracting_other_files_does_not_hide_new_files(tmp_path):
    src, txt = setup(tmp_path)
    touch(src / "[가회사 직무] 이력서.pdf", 1000)
    touch(txt / "이력서_다른것.txt", 9000)   # 나중에 다른 파일을 추출해도 새 파일은 남아 있어야 한다
    assert find_updates(src, txt)["new"] == ["[가회사 직무] 이력서.pdf"]


def test_only_resume_coverletter_portfolio_documents(tmp_path):
    src, txt = setup(tmp_path)
    touch(src / "[가회사 직무] 공고캡처.pdf", 9000)
    touch(src / "[가회사 직무] 이력서_메모.txt", 9000)
    touch(src / "[가회사 직무] 자기소개서.docx", 9000)
    assert find_updates(src, txt)["new"] == ["[가회사 직무] 자기소개서.docx"]
