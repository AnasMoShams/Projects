# LMSYS-Chat-1M data challenge

This repository is my solution to the data challenge for a graduate application at the University of Alberta. It classifies conversations from LMSYS-Chat-1M by topic and looks for three behaviors: anthropomorphization, sycophancy and fear-inducing language.

Note: the code uses absolute paths that start with `E:\project_DS\LMSYS_Data`. To run it on another machine, replace this prefix with the location of your copy first (see "Changing the paths" below).

## Approach

- Data: a sample of 20,000 English conversations (fixed seed 42). After removing duplicate IDs and conversations with an empty user or assistant side, 19,972 remained.
- Topics: ten categories, one topic per conversation. Two classifiers were compared: a keyword baseline and an embedding classifier (all-MiniLM-L6-v2) that matches each conversation to a short description of each topic.
- Behaviors: phrase lists applied separately to user text and assistant text. Each match was then reviewed by hand in context.
- Evaluation: 100 conversations were labeled by hand to choose the embedding setting, and 50 further conversations were used as a test set. For behaviors, 133 matches were reviewed.

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── research_notes.md      labeling rules, observations, extra dimensions
├── session_log.md         log of the AI-assisted sessions
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_topic_classification.ipynb
│   ├── 03_behavior_detection.ipynb
│   └── 04_evaluation.ipynb
├── src/
│   ├── data_loader.py         download and sample
│   ├── preprocessing.py       cleaning
│   ├── topic_classifier.py    keyword baseline
│   ├── embedding_classifier.py
│   ├── behavior_detector.py
│   └── evaluation.py          precision, recall, F1
├── results/
│   ├── figures/
│   ├── tables/
│   └── metrics/
└── data/                  created locally, not included in the repository
    ├── raw/
    ├── processed/
    └── annotations/
```

## Setup

The code was run with Python 3.13 on Windows.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

LMSYS-Chat-1M is gated. Accept its terms on Hugging Face, then log in:

```bash
hf auth login
```

### Changing the paths

The prefix `E:\project_DS\LMSYS_Data` appears in `src/data_loader.py`, `src/preprocessing.py` and the four notebooks. Replace it in all of these files with the path of your own project folder. In VS Code, search for the prefix with Ctrl+Shift+F and use replace all. The rest of each path, for example `\data\raw\sample.parquet`, stays unchanged.

The paths use Windows separators. On macOS or Linux the backslashes must also be changed to forward slashes.

The folder `data\processed` must exist before `preprocessing.py` is run. The other output folders are created by the scripts and notebooks.

## Running the project

```bash
python src/data_loader.py
python src/preprocessing.py
```

`data_loader.py` writes `data/raw/sample.parquet`, and `preprocessing.py` writes `data/processed/clean.parquet`.

Then run the notebooks in order:

1. `01_data_exploration.ipynb` describes the sample: lengths, models and turns.
2. `02_topic_classification.ipynb` classifies all conversations with the embedding classifier and saves the result to `data/processed/topics_embedding.parquet`. This step is slow, so it is skipped when the file already exists.
3. `03_behavior_detection.ipynb` finds behavior matches, computes rates by topic and writes the sample of matches to review by hand.
4. `04_evaluation.ipynb` compares the topic classifiers on the test set and computes precision for each behavior from the hand labels.

The modules `topic_classifier.py`, `embedding_classifier.py`, `evaluation.py` and `behavior_detector.py` have a short self-test that runs with `python src/<file>.py`. The behavior detector has 15 tests.

## Results

- Topics: on the 50 test conversations, exact match was 0.30 for the keyword baseline and 0.40 for the embedding classifier. Macro F1 was 0.268 and 0.348. The difference is 5 conversations, so it shows a direction but is not conclusive.
- Behaviors: precision of the flagged matches in the reviewed sample was 0.63 (anthropomorphization, assistant), 0.27 (anthropomorphization, user), 0.33 (fear, assistant), 0.00 (fear, user) and 0.17 (sycophancy). Recall was not measured, so the rates are not bounds in either direction.

Details, tables and the labeling rules are in `research_notes.md`.

## Limitations

- English conversations only.
- One topic per conversation in the evaluation.
- All labels were made by one person, so there is no agreement measure.
- The behavior detector matches phrases, and many matches are quotes, role-play or ordinary description.

## Data and licensing

The dataset is not redistributed here. The annotation files contain conversation text, so they are also not included.