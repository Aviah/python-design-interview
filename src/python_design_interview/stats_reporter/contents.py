
from base import ReportContent
from lang import (
    ENGLISH_FIRST_ITEMS,
    ENGLISH_INTRO,
    ENGLISH_TITLE,
    ITALIAN_FIRST_ITEMS,
    ITALIAN_INTRO,
    ITALIAN_TITLE,
    SPANISH_FIRST_ITEMS,
    SPANISH_INTRO,
    SPANISH_TITLE,
)

# Content
english_content = ReportContent(title=ENGLISH_TITLE, intro=ENGLISH_INTRO, first_items_label=ENGLISH_FIRST_ITEMS)
italian_content = ReportContent(title=ITALIAN_TITLE, intro=ITALIAN_INTRO, first_items_label=ITALIAN_FIRST_ITEMS)
spanish_content = ReportContent(title=SPANISH_TITLE, intro=SPANISH_INTRO, first_items_label=SPANISH_FIRST_ITEMS)
