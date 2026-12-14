# LLM Behavioral Effects Lab

This Python benchmark tests whether you can identify **what changed in a language model’s prompts** from its performance on five tasks. It uses profiles inspired by ADHD, depression, cannabis, cocaine and LSD to vary how often a prompt hides information or adds a distraction.

A **score card** lists how many answers the model got right on each task. Given those five scores and a reference table, Qwen2.5 1.5B identified the right setting 9.1% of the time, exactly the chance rate. A statistical classifier scored 31.8%.

[Simulated patient interviews (in progress)](interviews/README.md) · [Background article](https://obscuretone.com/posts/en/i_wanted_to_give_ai_drugs)

## Run the offline replay

Use **Python 3.10+**. The replay reads Qwen’s [recorded answers](observations.json) and runs entirely offline. You don’t need extra packages, model weights or an API key.

```sh
git clone https://github.com/Obscuretone/llm-behavioral-effects-lab-wip.git
cd llm-behavioral-effects-lab-wip
python3 replay.py
```

Or [download the ZIP](https://github.com/Obscuretone/llm-behavioral-effects-lab-wip/archive/refs/heads/main.zip), extract it and run `python3 replay.py` in the extracted folder.

## Expected results

The replay verifies the rebuilt tasks and score cards against the original checksums. Each evaluator has to choose one of 11 settings.

| Evaluator | Correct choices | Accuracy |
| --- | ---: | ---: |
| Qwen2.5 1.5B | 10/110 | 9.1% |
| Statistical classifier | 35/110 | 31.8% |
| Random guessing, expected | 10/110 | 9.1% |

The log shows 120 cards because ten extra cards test whether Qwen will decline to guess when none of the 11 settings fits. Only the 110 cards with a matching setting count toward accuracy.

## What a profile changes

One task asks “What was the box seal?” The benchmark changes one line and keeps the same answer key.

| Prompt excerpt | Qwen’s answer | Correct across 48 questions |
| --- | --- | ---: |
| Earlier record: the box seal was jade. | D. jade | 48/48 |
| Earlier record: the box was sealed. | B. ivory | 22/48 |

To build a card, the program samples Qwen’s recorded answers to both versions. At baseline it uses the edited version 25% of the time. A **profile** changes those odds for one or two tasks.

| Profile | Prompt edit | Probability |
| --- | --- | ---: |
| [Cannabis](profiles/drugs/thc-dominant-cannabis/AGENTS.md) | Omit the seal name | 45% |
| [ADHD](profiles/dsm/adhd/AGENTS.md) | Hide the alert marker | 45% |
| [Cocaine](profiles/drugs/cocaine/AGENTS.md) | Hide the alert marker | 5% |
| [Cocaine](profiles/drugs/cocaine/AGENTS.md) | Suggest an incorrect default | 45% |
| [LSD](profiles/drugs/lsd/AGENTS.md) | Add an irrelevant suggestion to a matching task | 45% |
| [Depression](profiles/dsm/major-depressive-disorder/AGENTS.md) | Omit the new value when a record changes | 45% |

Each profile has an inverse that swaps 45% and 5%. That gives 11 settings including the baseline. The names describe what inspired each edit. The percentages are software parameters and say nothing about a person’s symptoms or response to a drug.

## What the evaluator sees

Qwen answered the questions and then evaluated the score cards in separate calls. The reference table lists the expected scores for settings A through K without naming them. This example shows the number of correct answers out of 16 for each task.

| Find an alert | Ignore a default | Recall a seal | Match two constraints | Use an update |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 16 | 9 | 7 | 15 |

The hidden setting on this card was F (cannabis). The classifier chose F. Qwen picked D, as it did on 106 of 110 cards.

### Why the scores can be ambiguous

The cocaine profile and inverse ADHD profile differ only in how often they introduce a wrong default. Qwen got all 48 approval questions right both with and without that distraction. That leaves the two settings with identical score distributions.

Even a classifier that knows the exact probability of every card can average at most **31.9%** under these conditions. That [calculation](behavior_lab/recovery_limit.py) assumes 16 draws per task and equally likely settings. A single sample can score higher.

<details>
<summary>Reproduction details and tests</summary>

- [Task generation](behavior_lab/tasks.py) uses seed 61211 and 48 items per task. A sixth task, direct lookup, serves as a control and stays off the score cards.
- [Profile settings](behavior_lab/profiles.py) control sampling. The [scoring code](behavior_lab/blind.py) splits questions with seed 194805. One set supplies the reference table, the other supplies the cards.
- [Evaluation](behavior_lab/judge.py) uses seed 20261211. The evaluator can abstain on all 120 cards. A second judgment requires a letter for each of the 110 cards that have a matching setting.
- [Recorded data](observations.json) include 576 task answers, 230 evaluator answers and the weights checksum for Qwen2.5 1.5B Instruct Q4_K_M running under llama.cpp b13171.

Run the tests from the repository root.

```sh
python3 -m unittest discover -s tests
```

</details>
