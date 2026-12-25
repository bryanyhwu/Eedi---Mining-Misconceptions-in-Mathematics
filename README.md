# Eedi · Mining Misconceptions in Mathematics

[2024 Kaggle competition](https://www.kaggle.com/competitions/eedi-mining-misconceptions-in-mathematics) · [Silver medal](https://bryanyhwu.vercel.app/eedi-silver.webp) · 43rd of 1,446 teams (top 3%) · Team of four

I worked with my teammates to clean the data, write training code, and run LoRA fine-tuning experiments. Our language model ranked the misconceptions most likely to explain each incorrect answer to a multiple-choice math question.

## Why the answer matters

Consider the question **What is 1/2 + 1/3?** The correct answer is 5/6. Two incorrect answers suggest different reasoning.

| Answer | Possible misconception |
| --- | --- |
| 2/5 | Add the numerators and denominators separately. |
| 2/6 | Multiply the denominators but add the original numerators without rescaling them. |

Both answers belong to the same question. Keeping each option paired with its own label lets a retrieval model distinguish between these explanations.

## Data preparation example

This repository contains a retrospective example with synthetic data. The original competition training code and submission are not included.

Run from the repository root with Python 3.10 or later. No packages or data downloads are required.

```sh
python prepare.py examples/questions.csv examples/misconceptions.csv
python -m unittest -v
```

The script writes one CSV row per labeled incorrect option. It skips the correct answer and unlabeled options, preserves mathematical notation, and checks each label against the mapping file. Duplicate identifiers and unknown labels raise an error.

The example uses invented identifiers. The two output rows, `1_B` and `1_C`, illustrate how the same question can yield two distinct training examples.
