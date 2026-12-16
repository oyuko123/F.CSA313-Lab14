"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
    k_anonymity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def codes(found):
    return {reason.split()[0] for _, reason in found}


def test_u2_reused_staff_id_for_another_name_is_found():
    rows = rows_of(row(), row(firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == [(3, "U2 staff_id өөр овог/нэртэй")]


def test_u2_same_name_does_not_count_as_identity_conflict():
    rows = rows_of(row(), row(email="bold.alt@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_does_not_treat_missing_ids_as_reused_ids():
    rows = rows_of(row(staff_id="", firstname="Болд"),
                   row(staff_id="", firstname="Сүх"))
    assert check_uniqueness(rows) == []


def test_completeness_finds_blank_and_placeholder_required_values():
    rows = rows_of(row(email="  "), row(education="-"))
    assert codes(check_completeness(rows)) == {"C1", "C2"}


def test_completeness_flags_optional_placeholders_and_whitespace():
    rows = rows_of(
        row(ext_phone="-"),
        row(room="0"),
        row(ext_phone="мэдээлэл байхгүй"),
        row(room=" "),
    )
    assert check_completeness(rows) == [
        (2, "C2 ext_phone орлуулагч утга"),
        (3, "C2 room орлуулагч утга"),
        (4, "C2 ext_phone орлуулагч утга"),
        (5, "C2 room зөвхөн зай"),
    ]


def test_completeness_accepts_all_populated_required_fields():
    assert check_completeness(rows_of(row())) == []


def test_completeness_accepts_empty_optional_fields():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_validity_finds_bad_email_phone_room_and_future_hire_date():
    invalid = row(
        email="bad-email", ext_phone="123", room="30а", hire_date="2026-09-02"
    )
    assert codes(check_validity(rows_of(invalid))) == {"V2", "V3", "V4", "V5"}


def test_validity_accepts_valid_email_phone_room_and_as_of_hire_date():
    valid = row(email="a.b@example.edu", ext_phone="0001", room="321а",
                hire_date="2026-09-01")
    assert check_validity(rows_of(valid)) == []


def test_validity_does_not_trim_strict_format_fields():
    padded = row(email=" bold.b@example.edu", ext_phone="1234 ",
                 hire_date="2015-09-01 ")
    assert codes(check_validity(rows_of(padded))) == {"V2", "V3", "V5"}


def test_consistency_finds_latin_name_extra_spaces_and_unknown_category():
    invalid = row(lastname=" Бат", firstname="Bold", education="Магистер")
    assert codes(check_consistency(rows_of(invalid))) == {"S1", "S2", "S3"}


def test_consistency_requires_exact_controlled_category_spelling():
    assert codes(check_consistency(rows_of(row(job_title="Багш ")))) == {"S3"}


def test_consistency_attributes_name_whitespace_only_to_spacing_rule():
    assert codes(check_consistency(rows_of(row(lastname=" Бат")))) == {"S2"}


def test_consistency_accepts_cyrillic_hyphenated_name_and_categories():
    valid = row(lastname="Бат-Эрдэнэ", job_title="Ахлах багш", education="Доктор")
    assert check_consistency(rows_of(valid)) == []


def test_consistency_accepts_mongolian_o_and_u_characters():
    rows = rows_of(
        row(lastname="Пүрэв", firstname="Сүх"),
        row(lastname="Өгөө", firstname="Үүр"),
    )
    assert check_consistency(rows) == []


def test_accuracy_finds_unknown_unit_and_mismatched_unit_name():
    units = {"U01": "Компьютерийн ухааны тэнхим"}
    rows = rows_of(row(unit_id="U99"), row(unit_name="Математикийн тэнхим"),
                   row(unit_name="Компьютерийн ухааны тэнхим "))
    assert codes(check_accuracy(rows, units)) == {"A1", "A2"}


def test_accuracy_accepts_exact_reference_match():
    units = {"U01": "Компьютерийн ухааны тэнхим"}
    assert check_accuracy(rows_of(row()), units) == []


def test_timeliness_flags_only_dates_before_cutoff():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2024-09-01"))
    assert check_timeliness(rows) == [(2, "T1 updated_at 2024-09-01-ээс өмнө")]


def test_timeliness_accepts_cutoff_date_and_newer_date():
    rows = rows_of(row(updated_at="2024-09-01"), row(updated_at="2026-09-01"))
    assert check_timeliness(rows) == []


def test_k_anonymity_returns_only_singleton_quasi_identifier_rows():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх"),
                   row(staff_id="S10003", unit_id="U02"))
    assert k_anonymity(rows) == [4]
