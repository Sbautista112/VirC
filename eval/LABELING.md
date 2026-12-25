# Labeling guide

How each photo in `labels.csv` gets its labels. The point is consistency: if the same item could get two different labels depending on the day, the test set can't grade anything.

## The file

- `labels.csv`: one row per photo in `data/photos/`, with `filename` matching the photo's name exactly.
- Columns: `filename`, then one column per field the pipeline *predicts* (just `category` for now). Fields I enter myself, like brand or size, have nothing to grade, so they don't belong here. See decision 002.
- Values must come from the taxonomy. Check with `.venv\Scripts\python -m virc.labels`.

## Rules

_Write these as you go, especially every time you hesitate over a photo._

- TODO: e.g. how to label an item that's in more than one category's territory
- TODO: e.g. which color wins for a two-color item

## Tricky cases

| Item | Could be | Decided | Why |
|---|---|---|---|
| Overshirt / shirt jacket (IMG_4883) | button-up shirt / jacket | `jacket` | Heavy fabric, worn over other clothes. Go by how it's worn, not how it closes. |
| Sweat shorts (IMG_4878) | shorts / sweatpants | `shorts` | Length wins over fabric. |
| _e.g. zip hoodie_ | _top / outerwear_ | | |

## Coverage

Only categories I own are in the test set (decision 002). Each one I label needs at least 3 photos, ideally 5; a big total doesn't help if it's all t-shirts. Categories with no photos are listed by `virc.labels` but aren't errors. The score says nothing about them, so when I add a new kind of item, I photograph and label 3 of it.

### Waiting for more photos

Already labeled, but held out of `labels.csv` until each category has 3 photos. Add these rows back once it does:

```
IMG_4878.jpeg,shorts
IMG_4879.jpeg,jeans
IMG_4880.jpeg,sweatpants
IMG_4885.jpeg,button-up shirt
```
