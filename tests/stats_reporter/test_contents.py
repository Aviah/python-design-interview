import contents


def test_english_content() -> None:
    assert contents.english_content.title == "Statistics Report"
    assert contents.english_content.intro == (
        "This report summarizes the key statistics calculated from the input data."
    )
    assert contents.english_content.first_items_label == "First 10 items"


def test_italian_content() -> None:
    assert contents.italian_content.title == "Rapporto statistico"
    assert contents.italian_content.intro == (
        "Questo rapporto riassume le principali statistiche calcolate dai dati di input."
    )
    assert contents.italian_content.first_items_label == "Primi 10 elementi"


def test_spanish_content() -> None:
    assert contents.spanish_content.title == "Informe estadístico"
    assert contents.spanish_content.intro == (
        "Este informe resume las principales estadísticas calculadas a partir de los datos de entrada."
    )
    assert contents.spanish_content.first_items_label == "Primeros 10 elementos"
