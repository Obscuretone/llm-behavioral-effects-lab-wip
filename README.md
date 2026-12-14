# LLM Behavioral Effects Lab (WIP)

Can a model tell which part of its input I changed by looking at five scores? In one test I gave it eleven choices. It picked D on 106 of 110 cards.

[Read the experiment on ObscureTone](https://obscuretone.com/posts/en/i_wanted_to_give_ai_drugs) · [Simulated interview results](interviews/README.md)

## Replay the score cards

Run these commands in the repository root with Python 3.10 or newer. They use the standard library, work offline and need no model or API key.

```sh
python3 -B replay.py
python3 -B -m unittest discover -s tests
```

| Measure | Result |
| --- | ---: |
| Qwen2.5 1.5B forced choices correct | 10/110 |
| Statistical classifier on those cards | 35/110 |
| Best expected accuracy for the known generator | 31.9% |

The last row is an average across possible draws. It applies to this generator with 16 observations per task, five scores and equal prior probabilities for all eleven settings. A particular set of cards can score higher.

## Why two rows matched

The [cocaine setting](profiles/drugs/cocaine/AGENTS.md) and the inverse of the [ADHD setting](profiles/dsm/adhd/AGENTS.md) both made missing alerts less common. Only the former made a misleading default more common. The model got all 48 default questions right with the hint and all 48 right without it. That left the two settings with identical score distributions.

The other settings affect [retention](profiles/drugs/thc-dominant-cannabis/AGENTS.md), [selection](profiles/drugs/lsd/AGENTS.md) and [updating](profiles/dsm/major-depressive-disorder/AGENTS.md). Each has an inverse. A baseline rounds out the eleven choices. The profile names describe the inspiration for software experiments. The rates are arbitrary software parameters. These tests cannot establish a diagnosis or predict what a substance will do to a person.

## What the replay verifies

[Recorded observations](observations.json) contain 576 task answers and 230 judge answers, each a single letter. The original run used Qwen2.5 1.5B Instruct Q4_K_M with llama.cpp b13171. The file records the weights digest and task seed.

1. [Generate 288 items](behavior_lab/tasks.py) from seed 61211. Each task has 48 items. The sixth task is a direct lookup control. The replay inserts the saved answer for each distinct prompt within an item.
2. [Split the five scored tasks](behavior_lab/blind.py) into training and held-out items with seed 194805. Repeated clean prompts stay together. Generate 100 cards per setting and 100 extra cards from a mixture outside the eleven choices.
3. [Draw ten cards per setting](behavior_lab/judge.py) with seed 20261211. Every card gets a judgment with abstention allowed. Only the 110 in-set cards also get a forced choice. The replay checks the reconstructed trials and cards against SHA-256 digests of the original records.
4. [Compute the ceiling](behavior_lab/recovery_limit.py) by summing the largest class likelihood at each possible score vector and dividing by eleven. Identical distributions stay indistinguishable even as the number of draws grows.

This reproduces scoring from recorded answers. A fresh inference run could give different answers. The separate interview study uses fictional cases and has no human clinical validation.
