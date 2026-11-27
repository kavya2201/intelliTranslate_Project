# IntelliTranslate - VS Code Version

This project converts the provided Google Colab NLLB-200 code into a full-stack application.

## Technologies

Backend:
- Python
- FastAPI
- Transformers
- PyTorch
- SentencePiece
- langdetect

Frontend:
- React
- Vite
- Axios
- CSS

## Project structure

```text
IntelliTranslate_VSCode/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── run.bat
├── frontend/
│   ├── package.json
│   ├── index.html
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       └── style.css
└── README.md
```

## Requirements

Install:
1. Python 3.10 or 3.11 recommended
2. Node.js 18+ recommended
3. VS Code

The NLLB-200 600M model requires several GB of disk/RAM after download. CPU translation can be slow. CUDA is automatically used when PyTorch detects a compatible NVIDIA GPU.

## Run backend

Open VS Code terminal:

```bash
cd backend
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Then:

```bash
pip install -r requirements.txt
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Backend:
http://127.0.0.1:8000

Swagger API:
http://127.0.0.1:8000/docs

The first backend start downloads:
facebook/nllb-200-distilled-600M

After the model is cached, later starts do not need to download it again.

## Run frontend

Open a second VS Code terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL shown by Vite, normally:

http://localhost:5173

## How it works

1. User enters text.
2. Backend detects source language.
3. Backend detects General/Medical/Legal/Technical domain.
4. NLLB-200 translates the text.
5. Token probabilities are averaged to produce the confidence score.
6. Confidence below 70% is marked for human review.
7. React displays the complete result.

## Important note about confidence

The confidence calculation follows the logic in the supplied Colab code: it averages the maximum token probability for generated tokens. This is a model-generation confidence indicator, not BLEU, chrF, COMET, or BERTScore.

## Supported languages

English, Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, French, German, Spanish.
