"""Pruebas de la elección de fechas (C12, C12b, C13, C15 y C16 de la especificación 007)."""

from datetime import date

from tendencias_bot.domain.dates import UpcomingDate, pick_dates
from tendencias_bot.fechas import DATES


def picked(country, today):
    return [(item.date.isoformat(), item.name) for item in pick_dates(DATES, country, today)]


def test_c15_the_list_has_35_dates_up_to_the_end_of_2027():
    assert len(DATES) == 35
    assert DATES[0].date == date(2026, 12, 24)
    assert DATES[-1].date == date(2027, 12, 31)
    assert DATES[-1].name == "Fin de año"


def test_c12_each_date_shows_inside_its_notice_with_a_maximum_of_three():
    assert picked("VE", date(2027, 1, 4)) == [
        ("2027-01-06", "Día de Reyes"),
        ("2027-01-11", "Regreso a clases"),
        ("2027-02-14", "San Valentín"),
    ]


def test_c12_the_notice_includes_the_first_and_the_last_day():
    notice = [
        UpcomingDate(date(2027, 3, 1), "Fecha", (), 21),
        UpcomingDate(date(2027, 3, 2), "Otra", (), 21),
    ]

    assert [d.name for d in pick_dates(notice, "CO", date(2027, 3, 1))] == ["Fecha", "Otra"]
    assert [d.name for d in pick_dates(notice, "CO", date(2027, 2, 8))] == ["Fecha", "Otra"]
    assert pick_dates(notice[:1], "CO", date(2027, 2, 8)) == notice[:1]
    assert pick_dates(notice[:1], "CO", date(2027, 3, 2)) == []


def test_c12_a_date_one_day_past_the_notice_does_not_show_unless_it_fills():
    dates = [
        UpcomingDate(date(2027, 3, 1), "Uno", (), 21),
        UpcomingDate(date(2027, 3, 2), "Dos", (), 21),
        UpcomingDate(date(2027, 3, 3), "Tres", (), 21),
    ]

    assert [d.name for d in pick_dates(dates, "CO", date(2027, 2, 8))] == ["Uno", "Dos"]


def test_c12_two_dates_on_the_same_day_keep_the_order_of_the_list():
    assert picked("PE", date(2027, 3, 1))[:2] == [
        ("2027-03-08", "Día de la Mujer"),
        ("2027-03-08", "Regreso a clases"),
    ]


def test_c12b_fills_up_to_two_with_the_next_dates():
    assert picked("CO", date(2027, 1, 16)) == [
        ("2027-01-25", "Regreso a clases"),
        ("2027-03-08", "Día de la Mujer"),
    ]
    assert picked("PE", date(2027, 1, 16)) == [
        ("2027-02-14", "San Valentín"),
        ("2027-03-08", "Día de la Mujer"),
    ]
    assert picked("CO", date(2027, 2, 1)) == [
        ("2027-03-08", "Día de la Mujer"),
        ("2027-03-25", "Semana Santa"),
    ]


def test_c13_only_the_dates_of_the_country_show():
    assert picked("AR", date(2027, 10, 10)) == [
        ("2027-10-17", "Día de la Madre"),
        ("2027-11-26", "Black Friday"),
    ]
    assert picked("CL", date(2027, 3, 1)) == [
        ("2027-03-03", "Regreso a clases"),
        ("2027-03-08", "Día de la Mujer"),
    ]


def test_c16_at_the_end_of_the_list_there_is_nothing_to_fill_with():
    assert picked("CO", date(2027, 12, 28)) == [("2027-12-31", "Fin de año")]
    assert picked("CO", date(2028, 1, 1)) == []


def test_c13b_mexico_in_january():
    assert picked("MX", date(2027, 1, 4)) == [
        ("2027-01-06", "Día de Reyes"),
        ("2027-01-07", "Regreso a clases"),
        ("2027-01-15", "Quincena"),
    ]


def test_c13c_mexico_in_december():
    assert picked("MX", date(2027, 12, 1)) == [
        ("2027-12-12", "Día de la Virgen de Guadalupe"),
        ("2027-12-15", "Quincena"),
        ("2027-12-16", "Inicio de las posadas"),
    ]
