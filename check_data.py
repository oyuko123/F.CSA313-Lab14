#!/usr/bin/env python3
"""Validate the synthetic users CSV used in Lab 14, Assignment 4."""

import csv
import re
import sys
from collections import defaultdict

EXPECTED_ROWS = 20
REQUIRED_COLUMNS = ("name", "email", "age", "country", "role")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def check_data(path):
    issues = []
    emails = defaultdict(list)

    try:
        with open(path, encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                print("Алдаа: CSV толгой мөргүй байна")
                return 1
            missing_columns = [column for column in REQUIRED_COLUMNS
                               if column not in reader.fieldnames]
            if missing_columns:
                print("Алдаа: шаардлагатай багана дутуу: " + ", ".join(missing_columns))
                return 1

            rows = list(reader)
    except OSError as error:
        print(f"Файлыг уншиж чадсангүй: {error}")
        return 1
    except UnicodeError as error:
        print(f"Файлын кодчилол буруу байна: {error}")
        return 1

    if len(rows) != EXPECTED_ROWS:
        issues.append(
            f"Мөрийн тоо: {len(rows)} — хүлээгдсэн {EXPECTED_ROWS} өгөгдлийн мөр"
        )

    for line_number, row in enumerate(rows, start=2):
        for column in REQUIRED_COLUMNS:
            value = (row.get(column) or "").strip()
            if not value:
                issues.append(f"Мөр {line_number}: {column} — хоосон талбар")

        email = (row.get("email") or "").strip()
        if email:
            if not EMAIL_PATTERN.fullmatch(email):
                issues.append(f"Мөр {line_number}: email={email!r} — формат буруу")
            emails[email.casefold()].append((line_number, email))

        age_text = (row.get("age") or "").strip()
        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                issues.append(f"Мөр {line_number}: age={age_text!r} — бүхэл тоо биш")
            else:
                if not 0 < age < 120:
                    issues.append(f"Мөр {line_number}: age={age} — мужаас гадуур (0 < age < 120)")

    for matches in emails.values():
        if len(matches) > 1:
            first_line, email = matches[0]
            for line_number, _ in matches[1:]:
                issues.append(
                    f"Мөр {line_number}: email={email} — мөр {first_line}-тэй давхардсан"
                )

    if issues:
        for issue in issues:
            print(issue)
        print(f"ШАЛГАЛТ: {len(issues)} асуудал олдлоо")
        return 1

    print(f"ШАЛГАЛТ: {len(rows)} мөр, асуудалгүй")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python check_data.py <csv-файл>")
    sys.exit(check_data(sys.argv[1]))
