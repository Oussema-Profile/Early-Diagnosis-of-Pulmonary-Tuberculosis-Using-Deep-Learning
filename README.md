# PFA

AI-assisted medical monitoring web application for chest X-ray analysis and patient management. The project combines a modern Vue 3 interface with a FastAPI backend to centralize analyses, appointments, and clinical statistics.

## Overview

The system allows users to upload a chest X-ray image, run an automatic prediction, and store the result in a local SQLite database. It also supports first-time patients, returning patients, visit scheduling, and a dashboard with key indicators and charts.

## Main Features

- Chest X-ray analysis with an integrated classification model.
- Patient record creation and consultation.
- Management of returning patients and first-time patients.
- Visit scheduling, updating, and deletion.
- Dashboard with summary statistics and activity charts.
- Analysis history and associated image display.

## Technologies Used

- Frontend: Vue 3, Vite, Axios.
- Backend: FastAPI, SQLAlchemy, Pydantic.
- AI / ML: PyTorch, Torchvision, OpenCV, Pillow, NumPy.
- Database: SQLite.

## AI Model Description

The AI model is documented in `Model AI/Final_pfa-multiclass.ipynb`.

The notebook builds a multiclass chest X-ray classification pipeline using the TBX11K dataset.

Target classes:

- `healthy`
- `sick_but_no_tb`
- `tb`

Main pipeline steps:

- Load and inspect the image metadata.
- Clean labels and remove duplicate entries.
- Resolve image paths and create train, validation, and test splits.
- Apply CLAHE and gamma correction to improve X-ray contrast.
- Use augmentation only on the training split to avoid data leakage.
- Balance the training data with oversampling.
- Train and compare ResNet18, AlexNet, and ZFNet.
- Save trained checkpoints for deployment.
- Test inference on individual X-ray images.

Image preprocessing:

- Read the X-ray image in grayscale.
- Enhance local contrast with CLAHE.
- Apply gamma correction with gamma `1.2`.
- Resize the image to `224 x 224`.
- Convert grayscale to 3 channels.
- Normalize with ImageNet mean and standard deviation.

Training configuration:

- Framework: PyTorch and Torchvision.
- Batch size: `32`.
- Optimizer: Adam.
- Learning rate: `1e-4` for ResNet18 training.
- Loss: weighted cross-entropy with label smoothing.
- TB class weight: `1.5`.
- ResNet18 training duration: `15` epochs.

Model comparison:

- ResNet18 was fine-tuned with its final classification layer replaced for 3 classes.
- AlexNet was fine-tuned by replacing the final classifier layer with a 3-class output layer.
- ZFNet was implemented as a custom CNN baseline.

Final ResNet18 validation results from the notebook:

- Final validation accuracy: `93.89%`.
- Best validation accuracy observed: `93.97%`.
- Weighted average F1-score: `0.94`.
- Macro average F1-score: `0.91`.

The deployed backend loads the saved model from `backend/model/model.pth`.

During prediction, the backend applies the same CLAHE, gamma correction, resize, grayscale-to-3-channel conversion, and normalization before running inference.

The API returns:

- The predicted class.
- The probability for each class.

## Installation and Run

```sh
npm install
pip install -r requirements.txt
```

Then start the application with:

```sh
npm run dev
cd backend
python main.py
```

The frontend runs at `http://localhost:5173` and the API at `http://localhost:8000`.

## Project Structure

- `src/`: Vue interface and business components.
- `backend/`: API, database, and prediction model.
- `uploads/`: images uploaded by users.

## Note

The project was designed as a demonstration base for AI-assisted clinical monitoring. Before publishing on GitHub, it is recommended to include an appropriate `.gitignore` if it is not already present.
