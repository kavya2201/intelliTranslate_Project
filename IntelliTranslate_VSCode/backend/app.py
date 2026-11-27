from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from langdetect import detect
import torch

MODEL_NAME = "facebook/nllb-200-distilled-600M"

LANGUAGES = {
    "English": "eng_Latn",
    "Hindi": "hin_Deva",
    "Telugu": "tel_Telu",
    "Tamil": "tam_Taml",
    "Kannada": "kan_Knda",
    "Malayalam": "mal_Mlym",
    "Bengali": "ben_Beng",
    "French": "fra_Latn",
    "German": "deu_Latn",
    "Spanish": "spa_Latn",
}

LANG_DETECT_MAP = {
    "en": "English", "hi": "Hindi", "te": "Telugu", "ta": "Tamil",
    "kn": "Kannada", "ml": "Malayalam", "bn": "Bengali", "fr": "French",
    "de": "German", "es": "Spanish"
}

MEDICAL_WORDS = [
    "patient", "doctor", "hospital", "medicine", "disease", "symptom",
    "treatment", "diagnosis", "blood", "heart", "cancer", "tablet", "surgery"
]
LEGAL_WORDS = [
    "court", "law", "legal", "contract", "agreement", "judge", "lawyer",
    "plaintiff", "defendant", "case", "rights", "act"
]
TECHNICAL_WORDS = [
    "software", "computer", "algorithm", "database", "programming", "python",
    "server", "network", "machine learning", "artificial intelligence",
    "api", "code", "technology"
]

print("Loading NLLB-200 model...")
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME).to(device)
model.eval()
print(f"Model loaded successfully on {device}")


class TranslateRequest(BaseModel):
    text: str
    target_language: str


def detect_language(text: str) -> str:
    try:
        detected = detect(text)
        return LANG_DETECT_MAP.get(detected, "English")
    except Exception:
        return "English"


def detect_domain(text: str) -> str:
    text = text.lower()
    scores = {
        "Medical": sum(word in text for word in MEDICAL_WORDS),
        "Legal": sum(word in text for word in LEGAL_WORDS),
        "Technical": sum(word in text for word in TECHNICAL_WORDS),
    }
    best = max(scores, key=scores.get)
    return "General" if scores[best] == 0 else best


def translate_text(text: str, source_language: str, target_language: str):
    source_code = LANGUAGES[source_language]
    target_code = LANGUAGES[target_language]

    # Important: set source language BEFORE tokenization.
    tokenizer.src_lang = source_code

    inputs = tokenizer(
        text,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=512
    ).to(device)

    forced_bos_token_id = tokenizer.convert_tokens_to_ids(target_code)

    with torch.no_grad():
        output = model.generate(
            **inputs,
            forced_bos_token_id=forced_bos_token_id,
            max_length=512,
            return_dict_in_generate=True,
            output_scores=True
        )

    translation = tokenizer.batch_decode(
        output.sequences,
        skip_special_tokens=True
    )[0]

    probabilities = []
    for score in output.scores:
        prob = torch.softmax(score, dim=-1)
        probabilities.append(torch.max(prob).item())

    confidence = (
        sum(probabilities) / len(probabilities) * 100
        if probabilities else 0.0
    )

    return translation, confidence


def human_review(confidence: float):
    threshold = 70.0
    if confidence < threshold:
        return "HUMAN REVIEW REQUIRED", True
    return "Translation Accepted", False


app = FastAPI(
    title="IntelliTranslate API",
    description="AI-powered multilingual translation using local NLLB-200",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "IntelliTranslate backend is running",
        "device": str(device),
        "model": MODEL_NAME
    }


@app.get("/api/languages")
def get_languages():
    return {"languages": list(LANGUAGES.keys())}


@app.post("/api/detect-language")
def api_detect_language(request: dict):
    text = request.get("text", "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is required")
    return {"source_language": detect_language(text)}


@app.post("/api/detect-domain")
def api_detect_domain(request: dict):
    text = request.get("text", "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is required")
    return {"domain": detect_domain(text)}


@app.post("/api/translate")
def api_translate(request: TranslateRequest):
    text = request.text.strip()

    if not text:
        raise HTTPException(status_code=400, detail="Input text is required")

    if request.target_language not in LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported target language: {request.target_language}"
        )

    source_language = detect_language(text)
    domain = detect_domain(text)

    # Same-language translation is unnecessary.
    if source_language == request.target_language:
        translation = text
        confidence = 100.
    else:
        translation, confidence = translate_text(
            text, source_language, request.target_language
        )

    status, human_review_required = human_review(confidence)

    return {
        "source_language": source_language,
        "domain": domain,
        "target_language": request.target_language,
        "translation": translation,
        "confidence": round(confidence, 2),
        "status": status,
        "human_review_required": human_review_required,
        "device": str(device)
    }
