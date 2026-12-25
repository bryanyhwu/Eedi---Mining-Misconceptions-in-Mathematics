"""Turn Eedi-style question rows into labeled examples for retrieval."""

import argparse
import csv
import sys
from pathlib import Path

OPTIONS = "ABCD"
FIELDS = ("QuestionId_Answer", "QuestionText", "CorrectAnswerText",
          "IncorrectAnswerText", "MisconceptionId", "MisconceptionName")


def field(row, key):
    """Trim outer whitespace only. Internal spaces and math markup carry meaning."""
    value = (row.get(key) or "").strip()
    if not value:
        raise ValueError(f"Missing {key} in row {row!r}")
    return value


def identifier(value):
    # A CSV with missing labels may store whole-number IDs as e.g. "101.0".
    whole, _, fraction = value.partition(".")
    if not whole.isdecimal() or fraction.strip("0") or value.endswith("."):
        raise ValueError(f"Invalid ID {value!r}")
    return str(int(whole))


def prepare(questions, mapping):
    labels = {}
    for row in mapping:
        key = identifier(field(row, "MisconceptionId"))
        if key in labels:
            raise ValueError(f"Duplicate misconception ID {key}")
        labels[key] = field(row, "MisconceptionName")

    seen = set()
    for row in questions:
        qid = identifier(field(row, "QuestionId"))
        if qid in seen:
            raise ValueError(f"Duplicate question ID {qid}")
        seen.add(qid)
        question = field(row, "QuestionText")
        correct = field(row, "CorrectAnswer").upper()
        if correct not in tuple(OPTIONS):
            raise ValueError(f"Question {qid} has an invalid correct option")
        answer = field(row, f"Answer{correct}Text")
        for option in OPTIONS:
            if option == correct:
                continue
            column = f"Misconception{option}Id"
            if column not in row or row[column] is None:
                raise ValueError(f"Question {qid} is missing column {column}")
            raw = row[column].strip()
            if not raw:
                continue
            key = identifier(raw)
            if key not in labels:
                raise ValueError(f"{qid}_{option} has unknown misconception ID {key}")
            wrong = field(row, f"Answer{option}Text")
            yield f"{qid}_{option}", question, answer, wrong, key, labels[key]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", type=Path)
    parser.add_argument("mapping", type=Path)
    args = parser.parse_args()
    try:
        with (args.questions.open(encoding="utf-8-sig", newline="") as questions,
              args.mapping.open(encoding="utf-8-sig", newline="") as mapping):
            rows = list(prepare(csv.DictReader(questions), csv.DictReader(mapping)))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)


if __name__ == "__main__":
    main()
