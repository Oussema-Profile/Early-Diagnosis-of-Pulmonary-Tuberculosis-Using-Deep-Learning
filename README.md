# Early Diagnosis of Pulmonary Tuberculosis Using Deep Learning

A decision-support web app for doctors: upload a chest X-ray, get a three-class prediction (healthy, sick but not TB, tuberculosis) from a fine-tuned ResNet18, and manage patients and appointments around it.

![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0.1-EE4C2C?logo=pytorch&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?logo=fastapi&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3-4FC08D?logo=vuedotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-SQLAlchemy-003B57?logo=sqlite&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8-5C3EE8?logo=opencv&logoColor=white)

End-of-year engineering project (PFA 2026) at ENET'Com Sfax, supervised by Mohamed Ben Slima. The full report covers the medical background, methodology and results; this repository holds the trained model, the notebook that produced it, and the application built around it.

> Research and teaching project. It is not a certified medical device and must not be used as the only basis for a diagnosis.

## Project Video Demonstration
https://github.com/user-attachments/assets/3938378b-7ea1-4498-9a1a-ffdb8f22250e 
| Patient form and X-ray upload | Analysis result |
|---|---|
| ![Patient form](docs/screenshots/app-patient-form.png) | ![Analysis result](docs/screenshots/app-analysis-result.png) |

![Saved analyses](docs/screenshots/app-saved-analyses.png)

These three screenshots come from the project report and show an earlier layout. The current interface also has a welcome dashboard, statistics charts and a next-visit dialog, so replace them with fresh captures (see the demo script).

## What it does

- Classifies a chest X-ray into `healthy`, `sick_but_no_tb` or `tuberculose` and returns the probability of each class.
- Applies the same preprocessing at inference as in training: CLAHE, gamma correction (1.2), resize to 224x224, grayscale to 3 channels, ImageNet normalization.
- Stores each analysis with the patient record: age, gender, symptoms (cough, fever, night sweats, weight loss), risk factors (smoking, previous TB, contact with a TB patient), scan date and the uploaded image.
- Handles first-time patients and returning patients, with visit scheduling, update and deletion.
- Refuses overlapping appointments: visits must be between 09:00 and 18:00 and at least 30 minutes apart.
- Shows a dashboard (patients today, TB detected, upcoming visits, analyses this week, recent activity, missed appointments) and charts for case breakdown, result distribution and TB case trend.

## Technical highlights

| Area | What was done | Where |
|---|---|---|
| Model training | Compared ResNet18, AlexNet and ZFNet on the TBX11K-based dataset; ResNet18 selected for deployment | `Model AI/Final_pfa-multiclass.ipynb` |
| Image enhancement | CLAHE (clip limit 2.0, 8x8 tiles) then gamma 1.2 | `backend/ml_model.py` |
| Class imbalance | Oversampling of the training split only, plus a class weight of 1.5 on the TB class and label smoothing | notebook |
| Leakage control | Duplicate filenames removed before a 70/15/15 split; augmentation only on training data | notebook |
| Inference service | Model loaded once at startup; architecture inferred from the checkpoint keys | `backend/ml_model.py` |
| REST API | FastAPI with Pydantic schemas and SQLAlchemy models | `backend/main.py`, `schemas.py`, `models.py`, `crud.py` |
| Scheduling rules | Opening hours and 30-minute spacing enforced server-side across both patient types | `validate_appointment_slot` in `backend/main.py` |
| Frontend | Vue 3 single-page app with dashboard, charts, patient table and visit modal | `src/` |

### Results (from the report)

| Model | Accuracy | Macro F1 | TB recall | Test images |
|---|---|---|---|---|
| ResNet18 (deployed) | 0.94 | 0.91 | 0.85 | 1,260 |
| AlexNet | 0.91 | 0.88 | 0.70 | 881 |
| ZFNet | 0.86 | 0.78 | 0.43 | 881 |

Training curves and confusion matrices: [ResNet18](docs/screenshots/confusion-resnet18.png), [AlexNet](docs/screenshots/confusion-alexnet.png), [ZFNet](docs/screenshots/confusion-zfnet.png). Curves: [ResNet18](docs/screenshots/curves-resnet18.png), [AlexNet](docs/screenshots/curves-alexnet.png), [ZFNet](docs/screenshots/curves-zfnet.png).

![Dataset samples](docs/screenshots/dataset-samples.png)

## Architecture

```mermaid
flowchart LR
    Doctor([Doctor]) --> UI[Vue 3 app<br/>Vite + Axios]
    UI -- "HTTP, port 8000" --> API[FastAPI<br/>backend/main.py]
    API --> ML[ml_model.py<br/>CLAHE + gamma + ResNet18]
    API --> DB[(SQLite<br/>patient.db)]
    API --> FS[/uploads folder/]
    ML -- "class + probabilities" --> API
    NB[Training notebook<br/>Model AI/] -. "model.pth" .-> ML
```

The report's own system diagram (training pipeline and deployment layers):

![System architecture](docs/screenshots/system-architecture.png)

## State machine

How a patient moves through the app, as implemented in `backend/main.py`:

```mermaid
stateDiagram-v2
    [*] --> WaitingForXray: first-time patient registered
    WaitingForXray --> Analyzed: X-ray uploaded, prediction stored
    [*] --> Analyzed: new patient with X-ray
    Analyzed --> VisitScheduled: next visit booked (09:00-18:00, 30 min apart)
    VisitScheduled --> Analyzed: new X-ray analysed, visit cleared
    Analyzed --> [*]: record deleted
```

## Communication protocol

REST over HTTP, JSON responses. The frontend expects the API at `http://localhost:8000` (set in `src/services/api.js`).

| Method | Path | Purpose |
|---|---|---|
| POST | `/predict` | Multipart form with patient fields and `file`; runs the model, stores the record |
| GET | `/patients` | List analysed patients |
| PUT | `/update/{patient_id}` | Update a record; a new `file` triggers a new prediction |
| DELETE | `/patients/{id}` | Delete a record and its image |
| PATCH | `/patients/{patient_id}/scheduled-visit` | Book or change the next visit |
| GET / POST | `/first-time-patients` | List or register first-time patients |
| GET | `/first-time-patients/{patient_id}` | One first-time patient |
| PATCH | `/first-time-patients/{patient_id}/planned-visit` | Set the planned visit |
| DELETE | `/first-time-patients/{id}` | Delete a first-time patient |
| GET | `/dashboard-summary` | Metrics, recent activity, appointments |

Interactive docs are generated by FastAPI at `http://localhost:8000/docs`.

## Getting started

Requirements: Node.js 20.19+ (or 22.12+), and Python 3.10 or 3.11 (the pinned `torch==2.0.1` does not support newer Python versions).

```sh
git clone https://github.com/Oussema-Profile/Early-Diagnosis-of-Pulmonary-Tuberculosis-Using-Deep-Learning.git
cd Early-Diagnosis-of-Pulmonary-Tuberculosis-Using-Deep-Learning
```

Backend (terminal 1):

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

Frontend (terminal 2, from the repository root):

```sh
npm install
npm run dev
```

Open `http://localhost:5173`. The trained weights are in `backend/model/model.pth` (about 45 MB), so no download is needed. The database file and the `uploads/` folder are created on first run.

## Repository layout

```
backend/        FastAPI app, SQLAlchemy models, inference code
backend/model/  trained ResNet18 weights (model.pth)
Model AI/       training and evaluation notebook
src/            Vue 3 interface
docs/           screenshots and demo script
```

## Limits and next steps

- Evaluation sizes differ: ResNet18 was scored on 1,260 images, AlexNet and ZFNet on 881, so the comparison is not like-for-like. Re-running all three on one fixed test split would fix this.
- TB is the smallest class (799 of 8,399 images) and the hardest one: ResNet18 reaches 0.85 recall, so roughly 1 in 7 TB cases is missed on that test set.
- Single dataset (TBX11K). No external validation on images from other hospitals or scanners.
- The API has no authentication, CORS is open to all origins and the frontend URL is hard-coded to localhost. It is a demo, not a deployable clinical system.
- No automated tests.
- Planned: Grad-CAM heatmaps to show which lung regions drove a prediction, and a patient-facing version.

## What I learned

- **Accuracy hides the class that matters.** TB is the smallest class (799 of 8,399 images). Overall accuracy looked good early on, but TB recall was the real test: ZFNet scored 0.86 accuracy with only 0.43 TB recall. Oversampling the training split, a 1.5 class weight on TB and label smoothing helped ResNet18 reach 0.85 recall. I now report recall and macro F1 per class, not accuracy alone.
- **Keep the test data untouched.** Duplicate filenames were removed before the 70/15/15 split, and oversampling and augmentation were applied to the training split only. Otherwise copies of the same X-ray end up in both training and test, and the scores look better than they are.
- **Training and inference must preprocess identically.** The model is trained on CLAHE, gamma 1.2, a 224x224 resize and ImageNet normalization. The API in `backend/ml_model.py` applies the same steps, because a mismatch there silently degrades predictions without raising any error.
- **A fair comparison needs one fixed test set.** ResNet18 was scored on 1,260 images and the other two models on 881, so the ranking is not like-for-like. Next time I would fix the split before training any model.

## Author

Oussema Elloumi, with Mohamed Ayadi. 
Supervisor: Mohamed Ben Slima. 
National School of Electronics and Telecommunications of Sfax (ENET'Com), 2025-2026.

**Oussema Elloumi** - [LinkedIn](https://www.linkedin.com/in/oussema-elloumi-605b33307/) - [email](oussema.elloumi@enetcom.u-sfax.tn)
