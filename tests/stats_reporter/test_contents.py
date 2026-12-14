import contents


def test_english_content() -> None:
    assert contents.english_content.title == "Statistics Report\n"
    assert contents.english_content.intro == (
        "This report summarizes the key statistics calculated from the input data.\n"
    )


def test_italian_content() -> None:
    assert contents.italian_content.title == "Rapporto statistico\n"
    assert contents.italian_content.intro == (
        "Questo rapporto riassume le principali statistiche calcolate dai dati di input.\n"
    )


def test_spanish_content() -> None:
    assert contents.spanish_content.title == "Informe estadístico\n"
    assert contents.spanish_content.intro == (
        "Este informe resume las principales estadísticas calculadas a partir de los datos de entrada.\n"
    )
