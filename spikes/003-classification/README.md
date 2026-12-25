# Spike 003: Classification

**Question:** Can an off-the-shelf model tell my clothes apart using the categories in `virc/taxonomy.py`, and does cutting out the background (U²-Net, spike 001) first make it more accurate?

**Throwaway code.** The real pipeline won't import anything from here.

**Scope for now:** the test set is 3 jackets and 3 t-shirts (`eval/labels.csv`). That's enough to prove the setup works end to end: model loads, predictions get compared with labels, accuracy and a confusion matrix get printed. It isn't enough to judge a model. Rerun this spike as more categories get labeled.

## Why zero-shot

A normal classifier can only output the labels it was trained on, and those won't match the taxonomy. A **zero-shot** model like CLIP compares the photo with text you write ("a photo of a jacket") and picks the closest. The labels come straight from `taxonomy.py`, so changing the taxonomy never means retraining.

## Candidates

| Model (Hugging Face id) | What it is | Download (approx.) |
|---|---|---|
| `openai/clip-vit-base-patch32` | CLIP (2021), trained on general web images and captions | ~600 MB |
| `patrickjohncyh/fashion-clip` | FashionCLIP: CLIP fine-tuned on fashion product photos | ~600 MB |

If the model from GitHub you had in mind at the start is a zero-shot model, add it to `MODELS`. If it's a fixed-label classifier, check its label list first (the model card, or `id2label` in its `config.json`) against the taxonomy.

## Decide before running

1. **Which labels the model chooses from:** only the categories in the test set (2), or every category in the taxonomy (31)? With 2, a jacket can only be called a jacket or a t-shirt. With 31, it can also be called a coat or a puffer, which is what will happen in the real app.
2. **The prompt template:** CLIP was trained on captions, so `"a photo of a {}"` usually beats the bare word. Try one or two templates, not ten.

## Success criteria (DRAFT: yours to decide before running)

Set these *before* you look at any results. Change the numbers, then delete this line.

- [ ] At least **5 of 6** correct on the better of raw vs cutout
- [ ] Under **0.5 s per photo** on the GPU (model load not counted)
- [ ] A clear answer to "does background removal help?" (accuracy raw vs cutout)
- [ ] Tie-breaker: if both models pass, pick the one with higher confidence on the correct label

## Setup

This spike needs two new packages: **PyTorch** (with CUDA, for the GPU) and Hugging Face **Transformers**.

- PyTorch: use the selector at https://pytorch.org/get-started/locally/ (Stable, Windows, Pip, Python, the newest CUDA version listed). It gives you the exact `pip install` command. Run it with `.venv\Scripts\python -m pip ...`.
- Transformers: https://huggingface.co/docs/transformers/installation
- Check: `torch.cuda.is_available()` should print `True`.
- Then add both, with versions, to `requirements.txt`.

## Docs

- Zero-shot image classification pipeline: https://huggingface.co/docs/transformers/tasks/zero_shot_image_classification
- `pipeline()` reference (the `device` argument puts it on the GPU): https://huggingface.co/docs/transformers/main_classes/pipelines
- CLIP model card: https://huggingface.co/openai/clip-vit-base-patch32
- FashionCLIP model card: https://huggingface.co/patrickjohncyh/fashion-clip
- `collections.Counter` (for the confusion matrix): https://docs.python.org/3/library/collections.html#collections.Counter

## Run

From the repo root:

```
.venv\Scripts\python spikes\003-classification\spike.py
```

## Results

_Fill in after running: accuracy per model × input (raw / cutout), mean seconds per photo, and the confusion matrix for the best one._
