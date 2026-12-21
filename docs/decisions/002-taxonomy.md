# 002: Two-level category hierarchy with fixed vocabularies

- **Status:** accepted (two items still open, see the end)
- **Date:** 2026-12-20

## Context

The taxonomy is the closet's vocabulary. It feeds three places: the classifier's labels, the database columns and the UI filters. A change to it ripples through all three, so it lives in one file, `virc/taxonomy.py`, and everything else reads from there.

What it needs to support:

- **Sorting and filtering** the closet in the UI, both broadly ("show me bottoms") and narrowly ("show me jeans").
- **A classifier** that predicts a category from a photo. Whatever model I pick can only be trusted on categories it can actually tell apart, which spike 003 will measure.
- **A labeled test set** to measure that classifier against.

## Options considered

1. **Categories:** a flat list (`jeans`, `hoodie`, ...) vs a hierarchy (`bottoms → jeans`).
2. **Attributes:** for each one, one value or several, a fixed list or free text, and where the value comes from (the model, calculated, or me).
3. **Color:** named colors only, exact values only, or both.
4. **Season source:** a rule based on category, a zero-shot model (CLIP / FashionCLIP), a vision LLM, or the rule plus my correction.
5. **Price:** one field from an external API vs separate fields for what I paid and what it would resell for.
6. **Test set:** which fields to label, how many photos per category, and the file format.

## Decision

**Categories: a two-level hierarchy.** Seven parents (tops, bottoms, outerwear, full body, shoes, accessories, other) with 31 leaves under them. The model predicts the leaf (`jeans`); the parent comes from a lookup in the tree (`jeans → bottoms`). Parents are not valid labels on their own.

**Attributes:**

| Field | One or several | Kind | Comes from |
|---|---|---|---|
| category | one | fixed list (hierarchy) | the model |
| color | one | exact hex + nearest name from a fixed list of 16 | calculated (k-means) |
| season | several | fixed list: spring, summer, fall, winter | a rule based on category, correctable by me |
| formality | one | ordered fixed list: casual → smart casual → business → formal | **open** |
| brand | one | free text + suggestions from brands already entered | me |
| size | one | fixed list per category (S/M/L for tops, 32x30 for jeans, 10.5 for shoes) | me |
| condition | one | fixed list (e.g. new / like new / good / worn) | me |
| purchase_price | one | number, optional | me |
| resale_estimate | one | number, stored with the date it was looked up | marketplace API, **version 2** |

**Test set:** `eval/labels.csv`, one row per photo, columns `filename,category`. Only fields the pipeline *predicts* get labeled; fields I enter have nothing to grade. **Only categories I own are in scope**: a category with no photos is reported but isn't an error, while a category I do label needs at least 3 photos (`MIN_PER_CATEGORY`). Boundary rules live in `eval/LABELING.md`. `python -m virc.labels` checks the file and exits 1 if anything is wrong.

## Why

- **Hierarchy over flat:** it sorts and filters better, and it costs the model nothing. The model only predicts the leaf; the parent is a lookup. When the model is unsure between two leaves under the same parent (jeans 40%, chinos 35%), their confidences add up, so the parent can still be right when the leaf isn't. Two levels is enough to start.
- **Fixed lists over free text:** free text turns "navy", "Navy" and "dark blue" into three different values, and misspellings break filters. A fixed list is less expressive, but much less of a headache in the long run.
- **Color as both hex and name:** the fixed list of names keeps filters reliable, and the exact hex keeps the real color. Nobody types either one, so there's no misspelling risk, and nothing is lost.
- **Season from a rule:** it's free, instant and predictable, and the hierarchy makes it cheap (each leaf gets a default). Season also depends on climate (a hoodie is winter wear in one place and spring wear in another), so I can correct it. Because it follows from category, it needs no labels of its own.
- **Formality is ordered** so the UI can filter "business or more formal" by position instead of listing values.
- **Brand isn't a fixed list** because there are thousands of brands. Suggestions from what I've already entered keep spellings consistent.
- **Price split in two:** what I paid and what an item would resell for are different facts. Only I know the first. The second changes over time, which is why it's stored with a date.
- **Test set limited to categories I own:** covering all 31 categories at 3 photos each means 93 photos, and I can only photograph clothes I have. Testing the categories I own measures the classifier on the closet it will actually sort. The taxonomy keeps all 31, so a new kind of item doesn't need a code change.

## Consequences

- **Easier:** filters work on clean values; adding an attribute is one constant plus one line in `is_valid`; merging two leaves under the same parent doesn't affect anything above them.
- **Harder:** the closet is limited to what the lists contain until I change them. Size needs a list per category, which the database schema will have to handle. Price fields are numbers, not text, which also matters for the schema.
- **Accuracy is unknown for categories I don't own.** The classifier will still predict them, but nothing measures how well. When I add an item from a new category, I photograph 3 of that kind and label them before trusting its predictions.
- **Resale value is out of version 1.** Depop doesn't appear to have a public API. eBay has official APIs, but sold-price data may be restricted to approved partners; check eBay's developer site before counting on it. The hard part isn't the API call but matching: turning an item into a search and filtering out listings that don't match.
- **Revisit if:**
  - spike 003 shows the classifier keeps mixing up two leaves (for example chinos vs dress pants). Then merge them, or only trust the parent for that pair.
  - the category rule gets season wrong too often (thin vs thick hoodies). Then try a zero-shot model for those categories, and add a `season` column to the test set to grade it.

## Open questions

- **Formality source:** a rule based on category, a model, or me?
- Brand (free text + suggestions), size (a list per category) and condition (the four values above) were suggestions during the taxonomy discussion; confirm them before building the database.
