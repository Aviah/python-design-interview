import contents
import lang


def test_english_content() -> None:
    assert contents.english_content.title == lang.ENGLISH_TITLE
    assert contents.english_content.intro == lang.ENGLISH_INTRO


def test_italian_content() -> None:
    assert contents.italian_content.title == lang.ITALIAN_TITLE
    assert contents.italian_content.intro == lang.ITALIAN_INTRO


# Bug #4: the Spanish title is set from SPANISH_INTRO.
def test_spanish_content() -> None:
    assert contents.spanish_content.title == lang.SPANISH_TITLE
    assert contents.spanish_content.intro == lang.SPANISH_INTRO
