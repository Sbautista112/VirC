"""Spike 003: can a zero-shot model tell my clothes apart, and does background removal help?

Throwaway code: run it, learn from it, write the decision record. The real
pipeline won't import anything from here.

Run from the repo root:
    .venv\\Scripts\\python spikes\\003-classification\\spike.py
"""

import statistics
import sys
import time
from collections import Counter
from pathlib import Path

import onnxruntime as ort
from PIL import Image, ImageOps
from rembg import new_session, remove
from transformers import Pipeline, pipeline

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))  # lets this script import virc/ even though it lives in spikes/

from virc import taxonomy  # noqa: E402  (has to come after the sys.path line)
from virc.labels import LABELS, PHOTOS, load_labels  # noqa: E402

MODELS = ["openai/clip-vit-base-patch32", "patrickjohncyh/fashion-clip"]
INPUTS = ["raw", "cutout"]  # the photo as taken vs. the U²-Net cutout on white
PROMPT = "a photo of a {}"  # TODO(you): your template; see "Decide before running" in the README
MAX_SIDE = 1600


def load_photo(path: Path) -> Image.Image:
    """Open a phone photo the right way up, shrunk so its longest side is MAX_SIDE."""
    img = Image.open(path)
    ImageOps.exif_transpose(img, in_place=True)
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    return img.convert("RGB")

def cut_out(img: Image.Image, session) -> Image.Image:
    """Remove the background with U²-Net and flatten the result onto white (RGB)."""
    cutout = remove(img, session=session)
    background = Image.new("RGB", img.size, "white")
    background.paste(cutout, box=(0,0), mask=cutout)
    return background


def prepare_images(filenames: list[str], session) -> dict[str, dict[str, Image.Image]]:
    """Load each photo once and build both inputs, e.g. images["cutout"]["IMG_4876.jpeg"]."""
    images = {"raw": {}, "cutout": {}}
    for filename in filenames:
        full = PHOTOS / filename
        photo = load_photo(full)
        cutout = cut_out(photo, session=session)
        images["raw"][filename] = photo
        images["cutout"][filename] = cutout
    return images


def load_classifier(model_name: str) -> tuple[Pipeline, float]:
    """Load one zero-shot model onto the GPU. Returns the pipeline and the load time in seconds."""

    start_load_s = time.perf_counter()
    my_pipeline = pipeline(task="zero-shot-image-classification", model= model_name, device=0)
    end_load_s = time.perf_counter()
    load_s = end_load_s - start_load_s
    print(load_s)
    return my_pipeline, load_s


def classify(classifier: Pipeline, img: Image.Image, labels: list[str]) -> tuple[str, float]:
    """The label the model picks for img, and its score (0 to 1)."""
    results = classifier(img, candidate_labels=labels, hypothesis_template=PROMPT)
    best_from_the_rest = results[0]
    return best_from_the_rest['label'], best_from_the_rest['score']


def predict_all(
    classifier: Pipeline, images: dict[str, Image.Image], labels: list[str]
) -> tuple[dict[str, str], list[float]]:
    """Classify every image. Returns {filename: predicted label} and the seconds each one took."""

    predictions = {}
    times = []
    classify(classifier, list(images.values())[0], labels)
    for filename, img in images.items():
        start_load_s = time.perf_counter()
        result = classify(classifier=classifier, img=img, labels=labels)
        predictions[filename] = result[0]
        end_load_s = time.perf_counter()
        load_s = end_load_s - start_load_s
        times.append(load_s)
    return predictions, times


def confusion(rows: list[dict[str, str]], predictions: dict[str, str]) -> Counter[tuple[str, str]]:
    """Count (true label, predicted label) pairs, e.g. Counter({("jacket", "coat"): 2, ...})."""
    # TODO(you): pairs where both are the same are the correct ones. Accuracy falls
    # out of this: correct pairs / all pairs.
    return Counter((row["category"], predictions[row["filename"]]) for row in rows)


def print_confusion(counts: Counter[tuple[str, str]]) -> None:
    """Print the confusion matrix: one row per true label, one column per predicted label."""
    # Two lists, because the model can guess a label that isn't in the test set.
    true_labels = sorted({true for true, _ in counts})
    predicted_labels = sorted({predicted for _, predicted in counts})
    width = max(len(label) for label in true_labels + predicted_labels) + 2

    print(" " * width + "".join(f"{label:>{width}}" for label in predicted_labels))
    for true in true_labels:
        cells = "".join(f"{counts[(true, predicted)]:>{width}}" for predicted in predicted_labels)
        print(f"{true:<{width}}{cells}")


def main() -> None:
    # pip installed CUDA and cuDNN as Python packages. This loads their DLLs so
    # ONNX Runtime (rembg) can find them; without it, U²-Net falls back to the CPU.
    ort.preload_dlls()

    # TODO(you):
    #  1. Load the rows from labels.csv (load_labels) and pick the candidate labels:
    #     only the categories in the test set, or taxonomy.all_categories()?
    #  2. Make a u2net session and build the raw and cutout images once.
    #  3. For each model in MODELS, and each input in INPUTS: predict, then
    #     print accuracy, mean seconds per photo and the confusion matrix.
    #  4. End with a small summary table, like spike 001's.

    rows = load_labels(LABELS)
    filenames = [row["filename"] for row in rows]
    session = new_session("u2net")
    prepare_images(filenames=filenames, session=session)

    for model in MODELS:
        load_classifier(model_name=model)
        predict_all(classifier=c)


if __name__ == "__main__":
    main()
