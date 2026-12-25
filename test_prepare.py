import csv
import unittest
from pathlib import Path

from prepare import prepare

EXAMPLES = Path(__file__).parent / "examples"


def read_csv(name):
    with (EXAMPLES / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class PrepareTests(unittest.TestCase):
    def setUp(self):
        self.questions = read_csv("questions.csv")
        self.labels = read_csv("misconceptions.csv")
        self.row = self.questions[0]

    def output(self):
        return list(prepare(self.questions, self.labels))

    def test_only_labeled_wrong_answers_are_retained(self):
        self.row["MisconceptionAId"] = "101"
        self.row["MisconceptionDId"] = "  "
        self.assertEqual(self.output(), [
            ("1_B", "What is 1/2 + 1/3?", "5/6", "2/5", "101",
             self.labels[0]["MisconceptionName"]),
            ("1_C", "What is 1/2 + 1/3?", "5/6", "2/6", "102",
             self.labels[1]["MisconceptionName"]),
        ])

    def test_non_a_correct_option_and_zero_id(self):
        self.row.update(CorrectAnswer=" c ", MisconceptionBId="0.0")
        self.labels[0]["MisconceptionId"] = "0"
        self.assertEqual(self.output()[0][2:5], ("2/6", "2/5", "0"))
        self.assertEqual(len(self.output()), 1)

    def test_math_markup_and_internal_spaces_survive(self):
        self.row["QuestionText"] = r"  Find  $\frac{1}{2}$  "
        self.assertEqual(self.output()[0][1], r"Find  $\frac{1}{2}$")

    def test_unknown_label(self):
        self.row["MisconceptionCId"] = "777"
        with self.assertRaisesRegex(ValueError, "1_C.*777"):
            self.output()

    def test_missing_column(self):
        del self.row["MisconceptionDId"]
        with self.assertRaisesRegex(ValueError, "missing column"):
            self.output()

    def test_duplicate_questions(self):
        self.questions.append(self.row.copy())
        with self.assertRaisesRegex(ValueError, "Duplicate question"):
            self.output()

    def test_duplicate_labels(self):
        self.labels.append(dict(self.labels[0], MisconceptionId="101.0"))
        with self.assertRaisesRegex(ValueError, "Duplicate misconception"):
            self.output()

    def test_incomplete_or_invalid_fields(self):
        for field, value in [("AnswerBText", ""), ("CorrectAnswer", "AB"),
                             ("MisconceptionBId", "12.3"), ("QuestionText", "")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                list(prepare([dict(self.row, **{field: value})], self.labels))


if __name__ == "__main__":
    unittest.main()
