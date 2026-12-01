# DeepVision

College project: detect and localize manufacturing defects in product images with a convolutional autoencoder.

The first product category is **Bottle** from the [MVTec AD](https://www.mvtec.com/company/research/datasets/mvtec-ad) dataset. The autoencoder is trained only on normal (defect-free) images. At inference time, a high reconstruction error marks regions that do not look like those normal examples.

This repository currently holds the project layout only. The model, API, and web dashboard are not implemented yet.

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

`backend/requirements.txt` lists only FastAPI and Uvicorn. PyTorch will be added when inference is implemented. Training stays in Colab, so this machine does not need a GPU install yet.

## Frontend setup

The `frontend/` folder is reserved for the React + Vite app. It is empty on purpose. The package setup will be added with the dashboard milestone, so Node dependencies are not installed yet.
