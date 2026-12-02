# DeepVision

College project: detect and localize manufacturing defects in product images with a convolutional autoencoder.

The first product category is **Bottle** from the [MVTec AD](https://www.mvtec.com/company/research/datasets/mvtec-ad) dataset. The autoencoder is trained only on normal (defect-free) images. At inference time, a high reconstruction error marks regions that do not look like those normal examples.

The Bottle dataset loader is ready. The model, API, and web dashboard are not implemented yet.

## Technology stack

| Part | Choice |
| --- | --- |
| Model | Python, PyTorch, convolutional autoencoder |
| Training | Google Colab notebooks |
| Backend | FastAPI |
| Frontend | React + Vite |
| Collaboration | Git and GitHub |

## Repository layout

```
frontend/          React + Vite app (added in a later milestone)
backend/           FastAPI service and its Python dependencies
ml/notebooks/      Colab training notebooks
ml/src/            Reusable model and data code
ml/evaluation/     Evaluation scripts and result notes
docs/              Short project notes, when we need them
```

## Development workflow

1. Train the Bottle autoencoder in Google Colab and save the weights locally. Do not commit datasets or weight files.
2. Load those weights from the FastAPI backend and expose a simple image-inference endpoint.
3. Build a React page that uploads an image and shows the detection result from the backend.

Work one milestone at a time. Do not treat the app as able to detect defects until a trained model and inference code exist.

## Backend setup

From the repository root, when you are ready to run the API:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`backend/requirements.txt` lists only FastAPI and Uvicorn. PyTorch will be added to the backend when inference is implemented.

## Dataset loader

Download [MVTec AD](https://www.mvtec.com/company/research/datasets/mvtec-ad) and unzip it. Training reads only `bottle/train/good`. A fixed 20% of those normal images is held out for validation (seed 42). Defective images stay in the test set, with ground-truth masks resized by nearest-neighbor interpolation. Normal test images receive an all-zero mask.

From the `ml/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.check_dataset --root /path/to/mvtec
```

`--root` can be the folder that contains `bottle/`, or the `bottle/` folder itself. The command prints split sizes and tensor shapes, then shows a few training images plus test images and masks. If you have no display, save the figure instead:

```bash
python -m src.check_dataset --root /path/to/mvtec --save sample_preview.png
```

Use the same loader in code:

```python
from src.dataset import load_bottle_datasets

train_set, val_set, test_set = load_bottle_datasets("/path/to/mvtec")
image = train_set[0]  # shape (3, 256, 256), values from 0 to 1
image, mask, is_defect, defect_type = test_set[0]
```

## Frontend setup

The `frontend/` folder is reserved for the React + Vite app. It is empty on purpose. The package setup will be added with the dashboard milestone, so Node dependencies are not installed yet.
