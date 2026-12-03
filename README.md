# Run Reelreader on Streamlit

[Open the live Reelreader demo](https://reelreader-research-9kniry8dsdwemjddvrpbur.streamlit.app/)

Run in the extracted repository root with Python 3.11:

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 -m streamlit run app.py
```

For Streamlit Community Cloud, push this folder's contents to GitHub and select app.py as the entry point. The multilingual demo runs immediately using browser rules. The research tab displays measured model results if you include outputs/research_results.json. Install the research dependencies separately to train the English model.

# Reelreader Research — Does an LSTM earn its complexity?

An applied NLP experiment comparing a sparse linear classifier with a 64-unit recurrent neural network on IMDb. A small multilingual diagnostic also tests the deployed word-based preview on meaning-changing phrases.

## Run the research experiment in VS Code (Windows)

Extract the ZIP and open the extracted folder in VS Code. With 64-bit Python 3.11 installed, run in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe research.py
```

The first run downloads the Stanford archive. If you have it already, append `--archive "C:\data\aclImdb_v1.tar.gz"`. The script trains both classifiers, evaluates them, writes results to outputs/, and saves the LSTM for the website.

## Experiment design

- **Primary endpoint:** held-out macro-F1. Read accuracy, the confusion matrix, and the paired accuracy difference as secondary outcomes.
- **Controlled comparison:** same seed-42 balanced 8,000 training examples and same held-out review IDs. A TF-IDF unigram/bigram logistic regression uses full reviews. The LSTM sees the first 200 tokens. This is a comparison of two runnable systems; input length and features also differ.
- **Model selection:** the LSTM can stop early on loss over 2,000 validation reviews. The baseline uses fixed settings. Neither classifier learns a vocabulary from test reviews.
- **Test set:** official labeled IMDb test partition. Before scoring, remove normalized exact matches to training/validation and repeated test texts. Results include the retained count, exclusion count, and ordered test-ID fingerprint.
- **Uncertainty:** 2,000 paired review-level bootstrap samples estimate a 95% interval for the difference in accuracy. It does not cover training-seed variation.
- **Error analysis:** compare reviews containing negation markers and reviews longer than 200 whitespace words. The slices may overlap. A negation marker anywhere in a review does not show whether the model understood its scope.
- **Behavioral challenge:** six hand-authored positive/negative pairs per language. The research script checks English pairs for both trained models. The separate browser audit checks all three languages. This small hand-authored set is illustrative and partly overlaps the preview vocabulary.

## Read the evidence

| File | What it gives you |
|---|---|
| Preview_Audit.md (included) | Measured browser-rule outcomes with each sentence, prediction and pair result visible from the two predictions |
| outputs/research_results.json (after training) | Test metrics, slices, confidence interval and English challenge scores |
| outputs/test_predictions.csv (after training) | Source review IDs, labels and both models’ positive scores. Filter for disagreements and look up the original review in the archive. |
| outputs/metrics.json (after training) | LSTM validation metrics and learning curves as per-epoch values |

To reproduce the included browser audit without training, use Node.js 18+ and run `node audit_preview.cjs`. To demo the local website after training, run `.\.venv\Scripts\python.exe web.py` and open http://127.0.0.1:8000.

## Interview discussion

Start with the measured diagnostic. For example, the English rule-based preview labels “The direction was anything but excellent” positive. It recognizes “excellent” but misses the construction “anything but.” In the Telugu pair about the songs, it recognizes “బాగున్నాయి” but misses “బాగాలేవు.” Use these failures to explain what word matching misses. To test improvements, keep a fresh set of phrases separate from the examples used to change the rules.

After running the full comparison, report both macro-F1 scores, test size and the accuracy-difference interval. If the interval spans zero, the experiment leaves the direction of the accuracy difference uncertain. Interpret English model results separately from the multilingual preview. The experiment uses a single training seed and labeled English movie reviews.

## Experiment

| Split | Positive | Negative | Total |
|---|---:|---:|---:|
| Training | 4,000 | 4,000 | 8,000 |
| Validation | 1,000 | 1,000 | 2,000 |

Sampling uses seed 42 and takes distinct source records from the official training partition. The official test partition and unlabeled reviews are excluded. The vocabulary is learned on training reviews only. TextVectorization lowercases text, strips punctuation, and pads or truncates to 200 tokens. A 64-dimensional embedding feeds a masked 64-unit LSTM and a single sigmoid output. Training uses Adam, binary cross-entropy and batches of 64 for up to six epochs by default.

Early stopping selects weights using validation loss. The console prints validation accuracy. The outputs directory contains the trained imdb_lstm.keras and metrics.json with validation loss, accuracy and per-epoch history. These are validation measurements on the split used for model selection. A positive score of 0.5 or higher produces the positive label.

Dataset: [Large Movie Review Dataset, Maas et al. (2011)](https://ai.stanford.edu/~amaas/data/sentiment/).

## Website UI

After training, run `.\.venv\Scripts\python.exe web.py` from this folder. Open http://127.0.0.1:8000 to classify reviews using your saved TensorFlow model.

Select English, తెలుగు (Telugu), हिन्दी (Hindi), or automatic language detection above the review. Sample buttons use the selected language. Type Telugu and Hindi in their native scripts or in English letters. These languages use an in-browser phrase-based preview, including in the local app. English uses the saved LSTM when the local model server is running.
