#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)
REQUIRED_FIELDS = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
OPTIONAL_FIELDS = ("ext_phone", "room")
ALL_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS
PLACEHOLDERS = {"-", "0", "мэдээлэл байхгүй"}
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION_LEVELS = {"Бакалавр", "Магистр", "Доктор"}


def _raw_value(row, field):
    return row.get(field) or ""


def _value(row, field):
    return _raw_value(row, field).strip()


def _has_value(row, field):
    value = _value(row, field)
    return bool(value) and value.casefold() not in PLACEHOLDERS


def _parse_iso_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """Жишээ болгож U1-ийг бичиж өгсөн. U2-ийг (staff_id зөрчил) ТА нэм."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    first_name_by_id = {}
    for n, r in rows:
        staff_id = _value(r, "staff_id")
        if not _has_value(r, "staff_id"):
            continue
        name = (_value(r, "lastname"), _value(r, "firstname"))
        if staff_id in first_name_by_id and first_name_by_id[staff_id] != name:
            found.append((n, "U2 staff_id өөр овог/нэртэй"))
        else:
            first_name_by_id.setdefault(staff_id, name)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, row in rows:
        for field in ALL_FIELDS:
            raw_value = _raw_value(row, field)
            value = raw_value.strip()
            if field in OPTIONAL_FIELDS and not raw_value:
                continue
            if not value:
                code = "C1" if field in REQUIRED_FIELDS else "C2"
                label = "хоосон" if code == "C1" else "зөвхөн зай"
                found.append((n, f"{code} {field} {label}"))
            elif value.casefold() in PLACEHOLDERS:
                found.append((n, f"C2 {field} орлуулагч утга"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, row in rows:
        if _has_value(row, "staff_id") and not re.fullmatch(
            r"S[0-9]{5}", _raw_value(row, "staff_id")
        ):
            found.append((n, "V1 staff_id формат"))

        if _has_value(row, "email") and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", _raw_value(row, "email")
        ):
            found.append((n, "V2 email нэг хаяг/формат"))

        if _has_value(row, "ext_phone") and not re.fullmatch(
            r"[0-9]{4}", _raw_value(row, "ext_phone")
        ):
            found.append((n, "V3 ext_phone яг 4 орон"))

        if _has_value(row, "room") and not re.fullmatch(
            r"[0-9]{3}[а-яё]?", _raw_value(row, "room")
        ):
            found.append((n, "V4 room формат"))

        hire_date = _raw_value(row, "hire_date")
        if _has_value(row, "hire_date"):
            parsed = _parse_iso_date(hire_date)
            if parsed is None:
                found.append((n, "V5 hire_date YYYY-MM-DD"))
            elif parsed > AS_OF:
                found.append((n, "V5 hire_date as-of огнооноос хойш"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    cyrillic_name = re.compile(r"[А-Яа-яЁёӨөҮү-]+")
    for n, row in rows:
        for field in ("lastname", "firstname"):
            if _has_value(row, field):
                value = row.get(field) or ""
                if not cyrillic_name.fullmatch(value.strip()):
                    found.append((n, f"S1 {field} зөвхөн кирилл/зураас"))
                if value != value.strip() or re.search(r"\s{2,}", value):
                    found.append((n, f"S2 {field} илүү зайтай"))

        if _has_value(row, "job_title") and _raw_value(row, "job_title") not in JOB_TITLES:
            found.append((n, "S3 job_title хяналттай жагсаалтаас гадуур"))
        if _has_value(row, "education") and _raw_value(row, "education") not in EDUCATION_LEVELS:
            found.append((n, "S3 education хяналттай жагсаалтаас гадуур"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, row in rows:
        unit_id = _raw_value(row, "unit_id")
        if not _has_value(row, "unit_id"):
            continue
        if unit_id not in units:
            found.append((n, "A1 unit_id units.csv-д байхгүй"))
        elif _has_value(row, "unit_name") and _raw_value(row, "unit_name") != units[unit_id]:
            found.append((n, "A2 unit_name лавлахтай таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, row in rows:
        if not _has_value(row, "updated_at"):
            continue
        updated = _parse_iso_date(_raw_value(row, "updated_at"))
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, "T1 updated_at 2024-09-01-ээс өмнө"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(row.get(field, "") for field in qi) for _, row in rows)
    return [
        n
        for n, row in rows
        if counts[tuple(row.get(field, "") for field in qi)] == 1
    ]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
