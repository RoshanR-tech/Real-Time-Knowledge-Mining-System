
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from face_api import router as face_router

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
INDEX_PATH = BASE_DIR / ".rag_index.json"

MAX_HISTORY = 10
MAX_MESSAGE_LENGTH = 4000
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 180
MAX_DOCUMENTS = 80
MAX_RETRIEVED = 5

app = FastAPI(
    title="Real-Time Knowledge Mining AI Service",
    version="2.2.0",
    description=(
        "Mining dataset analytics, statistical anomaly detection, "
        "and local knowledge assistant."
    )
)
app.include_router(face_router)

data_frame: Optional[pd.DataFrame] = None
data_file: Optional[Path] = None
rag_chunks: List[Dict[str, Any]] = []
rag_fingerprint: Optional[str] = None


# ============================================================
# REQUEST MODELS
# ============================================================

class ChatMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH)
    history: List[ChatMessage] = Field(
        default_factory=list,
        max_length=MAX_HISTORY
    )


# ============================================================
# DATA UTILITIES
# ============================================================

def safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): safe(v) for k, v in value.items()}

    if isinstance(value, (list, tuple)):
        return [safe(v) for v in value]

    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.floating):
        value = float(value)

    if isinstance(value, np.bool_):
        return bool(value)

    if isinstance(value, pd.Timestamp):
        return value.isoformat()

    if value is None or value is pd.NA:
        return None

    if isinstance(value, float):
        return value if math.isfinite(value) else None

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    return value


def locate_data() -> Optional[Path]:
    candidates = [
        DATA_DIR / "mining_data.csv",
        BASE_DIR / "mining_data.csv",
        DATA_DIR / "mining_data.xlsx",
        BASE_DIR / "mining_data.xlsx"
    ]

    return next(
        (path for path in candidates
         if path.is_file() and path.stat().st_size > 0),
        None
    )


def load_dataset() -> pd.DataFrame:
    global data_frame, data_file

    data_file = locate_data()

    if data_file is None:
        data_frame = pd.DataFrame()
        return data_frame

    try:
        if data_file.suffix.lower() == ".xlsx":
            frame = pd.read_excel(data_file)
        else:
            frame = pd.read_csv(data_file)

        frame.columns = [str(column).strip() for column in frame.columns]
        frame = frame.dropna(how="all")

        for column in frame.select_dtypes(include=["object"]).columns:
            values = frame[column].astype(str).str.strip()
            numeric = pd.to_numeric(values, errors="coerce")
            valid = values.ne("") & values.ne("nan")

            if valid.any() and numeric[valid].notna().mean() >= 0.8:
                frame[column] = numeric

        data_frame = frame.reset_index(drop=True)

    except Exception as exc:
        print(f"Dataset load failed: {exc}")
        data_frame = pd.DataFrame()
        data_file = None

    return data_frame


def numeric_data() -> pd.DataFrame:
    frame = data_frame if data_frame is not None else load_dataset()

    if frame.empty:
        return pd.DataFrame()

    return frame.select_dtypes(
        include=[np.number]
    ).replace([np.inf, -np.inf], np.nan)


def source_name() -> Optional[str]:
    try:
        return str(data_file.relative_to(BASE_DIR)) if data_file else None
    except ValueError:
        return str(data_file) if data_file else None


# ============================================================
# DATASET SUMMARY
# ============================================================

def get_summary() -> Dict[str, Any]:
    frame = data_frame if data_frame is not None else load_dataset()

    if frame.empty:
        return {
            "records": 0,
            "columns": [],
            "numeric_columns": [],
            "summary": {},
            "data_source": source_name(),
            "live_data_confirmed": False,
            "message": "No mining dataset was found."
        }

    nums = numeric_data()
    stats = {}

    for column in nums.columns:
        values = nums[column].dropna()

        if not values.empty:
            stats[str(column)] = {
                "mean": round(float(values.mean()), 4),
                "min": round(float(values.min()), 4),
                "max": round(float(values.max()), 4),
                "std": round(float(values.std(ddof=0)), 4),
                "count": int(values.count())
            }

    return {
        "records": int(len(frame)),
        "columns": [str(column) for column in frame.columns],
        "numeric_columns": [str(column) for column in nums.columns],
        "summary": stats,
        "data_source": source_name(),
        "live_data_confirmed": False
    }


# ============================================================
# ANOMALY DETECTION WITH SEVERITY CLASSIFICATION
# ============================================================

def get_anomalies() -> Dict[str, Any]:
    frame = data_frame if data_frame is not None else load_dataset()
    nums = numeric_data()

    if frame.empty or nums.empty:
        return {
            "status": "no_data",
            "count": 0,
            "anomalies": [],
            "alerts": [],
            "monitoring": False,
            "data_source": source_name(),
            "live_monitoring_confirmed": False
        }

    flagged_rows: Dict[int, Dict[str, Any]] = {}

    severity_levels = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    for column in nums.columns:
        values = nums[column].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        if not np.isfinite(iqr) or iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        for index, value in values.items():

            if value < lower_bound:
                deviation = (lower_bound - value) / iqr
                reason = (
                    f"{column}={safe(value)} below lower IQR "
                    f"bound [{lower_bound:.4f}]"
                )

            elif value > upper_bound:
                deviation = (value - upper_bound) / iqr
                reason = (
                    f"{column}={safe(value)} above upper IQR "
                    f"bound [{upper_bound:.4f}]"
                )

            else:
                continue

            # Severity is based on distance beyond the IQR boundary.
            # It is a statistical label, not a safety-risk assessment.
            if deviation <= 0.5:
                severity = "low"
            elif deviation <= 1.5:
                severity = "medium"
            else:
                severity = "high"

            row_index = int(index)

            if row_index not in flagged_rows:
                flagged_rows[row_index] = {
                    "reasons": [],
                    "severity": "low"
                }

            flagged_rows[row_index]["reasons"].append(reason)

            current_severity = flagged_rows[row_index]["severity"]

            if severity_levels[severity] > severity_levels[current_severity]:
                flagged_rows[row_index]["severity"] = severity

    anomalies = []

    for index, details in list(flagged_rows.items())[:100]:
        anomalies.append({
            "record_index": index,
            "record": safe(frame.iloc[index].to_dict()),
            "reasons": details["reasons"],
            "severity": details["severity"]
        })

    alerts = [
        {
            "severity": item["severity"],
            "record_index": item["record_index"],
            "message": "Statistical outlier detected.",
            "reasons": item["reasons"]
        }
        for item in anomalies
    ]

    return {
        "status": "success",
        "count": len(anomalies),
        "anomalies": anomalies,
        "alerts": alerts,
        "monitoring": False,
        "method": "Interquartile range (IQR)",
        "data_source": source_name(),
        "live_monitoring_confirmed": False
    }


# ============================================================
# KNOWLEDGE INSIGHTS
# ============================================================

def get_insights() -> List[str]:
    frame = data_frame if data_frame is not None else load_dataset()
    nums = numeric_data()

    if frame.empty:
        return ["No dataset is currently available."]

    insights = [
        f"The dataset contains {len(frame)} records "
        f"and {len(frame.columns)} columns."
    ]

    for column in nums.columns:
        values = nums[column].dropna()

        if not values.empty:
            insights.append(
                f"{column}: average {values.mean():.3f}, "
                f"minimum {values.min():.3f}, "
                f"maximum {values.max():.3f}."
            )

    insights.append(
        f"Statistical IQR analysis flagged "
        f"{get_anomalies()['count']} potential outlier records."
    )

    insights.append(
        "These are historical dataset insights and do not "
        "confirm current mine conditions."
    )

    return insights[:30]


# ============================================================
# KNOWLEDGE BASE / DOCUMENT RETRIEVAL
# ============================================================

def read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        if PdfReader is None:
            return ""

        try:
            return "\n".join(
                page.extract_text() or ""
                for page in PdfReader(str(path)).pages
            )
        except Exception:
            return ""

    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def split_text(text: str) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        if end < len(text):
            boundary = text.rfind(
                " ",
                start + CHUNK_SIZE // 2,
                end
            )

            if boundary > start:
                end = boundary

        chunks.append(text[start:end].strip())

        if end >= len(text):
            break

        start = max(end - CHUNK_OVERLAP, start + 1)

    return [chunk for chunk in chunks if chunk]


def documents() -> List[Path]:
    if not KNOWLEDGE_DIR.exists():
        return []

    return sorted(
        [
            path for path in KNOWLEDGE_DIR.rglob("*")
            if path.is_file()
            and path.suffix.lower() in {".txt", ".md", ".pdf"}
        ],
        key=str
    )[:MAX_DOCUMENTS]


def fingerprint(paths: List[Path]) -> str:
    digest = hashlib.sha256()

    for path in paths:
        digest.update(str(path.relative_to(BASE_DIR)).encode())

        try:
            digest.update(path.read_bytes())
        except OSError:
            pass

    return digest.hexdigest()


def build_rag_index(force: bool = False) -> Dict[str, Any]:
    global rag_chunks, rag_fingerprint

    paths = documents()
    current_fingerprint = fingerprint(paths)

    if (
        not force
        and rag_chunks
        and current_fingerprint == rag_fingerprint
    ):
        return {
            "status": "ready",
            "chunks": len(rag_chunks),
            "documents": len(paths),
            "reused": True,
            "method": "keyword retrieval"
        }

    raw = []

    for path in paths:
        content = read_document(path)[:300000]

        for number, chunk in enumerate(split_text(content)):
            raw.append({
                "text": chunk,
                "source": str(path.relative_to(BASE_DIR)),
                "chunk": number
            })

    rag_chunks = raw
    rag_fingerprint = current_fingerprint

    try:
        INDEX_PATH.write_text(
            json.dumps({
                "fingerprint": current_fingerprint,
                "chunks": raw
            }),
            encoding="utf-8"
        )
    except OSError:
        pass

    return {
        "status": "ready" if raw else "empty",
        "chunks": len(raw),
        "documents": len(paths),
        "reused": False,
        "method": "keyword retrieval"
    }


def load_saved_index() -> None:
    global rag_chunks, rag_fingerprint

    if not INDEX_PATH.exists():
        return

    try:
        saved = json.loads(
            INDEX_PATH.read_text(encoding="utf-8")
        )

        current = fingerprint(documents())

        if (
            saved.get("fingerprint") == current
            and isinstance(saved.get("chunks"), list)
        ):
            rag_chunks = saved["chunks"]
            rag_fingerprint = current

    except Exception:
        rag_chunks = []
        rag_fingerprint = None


def retrieve(query: str) -> List[Dict[str, Any]]:
    if not rag_chunks:
        build_rag_index()

    if not rag_chunks:
        return []

    stop_words = {
        "what", "which", "when", "where", "who", "why", "how",
        "the", "and", "for", "from", "with", "about", "does",
        "this", "that", "are", "is", "was", "were", "can",
        "could", "please", "tell", "me", "explain"
    }

    query_terms = {
        word
        for word in re.findall(r"[a-zA-Z0-9_]+", query.lower())
        if len(word) > 2 and word not in stop_words
    }

    if not query_terms:
        return []

    ranked = []

    for item in rag_chunks:
        words = set(
            re.findall(
                r"[a-zA-Z0-9_]+",
                item.get("text", "").lower()
            )
        )

        matched = query_terms & words

        if matched:
            score = len(matched) / len(query_terms)
            ranked.append((score, item))

    ranked.sort(key=lambda item: item[0], reverse=True)

    return [
        {
            "source": item["source"],
            "chunk": item["chunk"],
            "text": item["text"],
            "score": round(score, 4)
        }
        for score, item in ranked[:MAX_RETRIEVED]
    ]


# ============================================================
# DATASET CONTEXT FOR CHATBOT
# ============================================================

def dataset_context(query: str) -> str:
    frame = data_frame if data_frame is not None else load_dataset()

    if frame.empty:
        return "No mining dataset is currently loaded."

    summary = get_summary()

    parts = [
        f"Dataset has {summary['records']} records.",
        f"Columns: {', '.join(summary['columns'])}.",
        "Numeric summaries: "
        + json.dumps(summary["summary"], ensure_ascii=False)
    ]

    match = re.search(
        r"\b(?:record|row)\s*#?\s*(\d+)\b",
        query.lower()
    )

    if match:
        number = int(match.group(1))

        if 0 <= number < len(frame):
            parts.append(
                f"Zero-based record {number}: "
                + json.dumps(
                    safe(frame.iloc[number].to_dict()),
                    ensure_ascii=False
                )
            )

        elif 1 <= number <= len(frame):
            parts.append(
                f"One-based record {number}: "
                + json.dumps(
                    safe(frame.iloc[number - 1].to_dict()),
                    ensure_ascii=False
                )
            )

    relevant = [
        column
        for column in frame.columns
        if str(column).lower() in query.lower()
    ]

    for column in relevant[:8]:
        series = frame[column]

        if pd.api.types.is_numeric_dtype(series):
            values = series.dropna()

            parts.append(
                f"{column}: mean="
                f"{safe(values.mean()) if not values.empty else None}, "
                f"min={safe(values.min()) if not values.empty else None}, "
                f"max={safe(values.max()) if not values.empty else None}"
            )
        else:
            parts.append(
                f"{column} sample values: "
                f"{series.dropna().astype(str).head(5).tolist()}"
            )

    if any(
        term in query.lower()
        for term in ("anomal", "outlier", "alert", "unusual")
    ):
        result = get_anomalies()

        parts.append(
            f"Potential statistical outlier count: {result['count']}."
        )

        parts.append(
            "Example outliers: "
            + json.dumps(result["anomalies"][:5], ensure_ascii=False)
        )

    return "\n".join(parts)


# ============================================================
# LOCAL CHATBOT
# ============================================================

def local_chat_answer(message: str) -> Dict[str, Any]:
    query = message.strip()
    lowered = query.lower()

    frame = data_frame if data_frame is not None else load_dataset()
    docs = retrieve(query)

    sources = []
    seen = set()

    for item in docs:
        if item["source"] not in seen:
            seen.add(item["source"])
            sources.append({
                "source": item["source"],
                "score": item["score"]
            })

    if (
        re.search(
            r"\b(hello|hi|hey|good morning|good evening)\b",
            lowered
        )
        and len(lowered.split()) <= 5
    ):
        answer = (
            "Hello! I'm the OreVision local mining assistant. "
            "Ask me about the loaded dataset, sensor averages, "
            "potential anomalies, individual records, or project documents."
        )

    elif frame.empty:
        answer = (
            "The local assistant is running, but no mining dataset "
            "is loaded. Add mining_data.csv inside ai-service/data/ "
            "and restart the service."
        )

    elif any(
        word in lowered
        for word in ("anomal", "outlier", "alert", "unusual", "abnormal")
    ):
        result = get_anomalies()

        if result["count"] == 0:
            answer = (
                "The IQR analysis did not flag any potential outlier "
                "records in the currently loaded dataset. This is a "
                "statistical result, not a mine safety assessment."
            )
        else:
            examples = result["anomalies"][:5]

            lines = [
                f"The IQR analysis flagged {result['count']} "
                "potential outlier records in the historical dataset."
            ]

            for item in examples:
                lines.append(
                    f"\nRecord {item['record_index']} "
                    f"({item['severity']}): "
                    + "; ".join(item["reasons"])
                )

            lines.append(
                "\nThese are statistical outliers in the dataset, "
                "not confirmed live incidents. Verify readings using "
                "approved site procedures."
            )

            answer = "".join(lines)

    elif any(
        word in lowered
        for word in (
            "summary", "overview", "dataset",
            "how many records", "how much data", "insight"
        )
    ):
        summary = get_summary()

        lines = [
            f"The loaded dataset contains {summary['records']} "
            f"records and {len(summary['columns'])} columns.",
            "\nSensor statistics (mean / minimum / maximum):"
        ]

        for name, stats in summary["summary"].items():
            lines.append(
                f"\n{name}: {stats['mean']} / "
                f"{stats['min']} / {stats['max']}"
            )

        lines.append(
            f"\nIQR analysis flags {get_anomalies()['count']} "
            "potential outlier records. These are historical dataset "
            "results; live mine conditions are not confirmed."
        )

        answer = "".join(lines)

    elif re.search(r"\b(?:record|row)\s*#?\s*\d+\b", lowered):
        match = re.search(
            r"\b(?:record|row)\s*#?\s*(\d+)\b",
            lowered
        )

        number = int(match.group(1))
        index = number if number == 0 else number - 1

        if 0 <= index < len(frame):
            record = safe(frame.iloc[index].to_dict())

            answer = (
                f"Dataset record {number}:\n"
                + "\n".join(
                    f"{key}: {value}"
                    for key, value in record.items()
                )
            )
        else:
            answer = (
                f"I couldn't find record {number}. "
                f"The dataset contains {len(frame)} records."
            )

    else:
        aliases = {
            "temperature": ["temperature", "heat"],
            "humidity": ["humidity", "moisture"],
            "methane_level": ["methane", "gas", "methane_level"],
            "vibration": ["vibration", "vibrations"],
            "pressure": ["pressure"],
            "depth": ["depth"],
            "production_rate": [
                "production", "production rate", "production_rate"
            ]
        }

        summary = get_summary()

        matched_column = next(
            (
                column
                for column, terms in aliases.items()
                if any(term in lowered for term in terms)
                and column in summary["summary"]
            ),
            None
        )

        if matched_column:
            stats = summary["summary"][matched_column]

            answer = (
                f"For {matched_column} in the loaded historical dataset:\n"
                f"Average: {stats['mean']}\n"
                f"Minimum: {stats['min']}\n"
                f"Maximum: {stats['max']}\n"
                f"Valid records: {stats['count']}\n\n"
                "These statistics do not represent verified live readings."
            )

        elif docs:
            excerpts = "\n\n".join(
                f"From {item['source']} "
                f"(section {item['chunk'] + 1}):\n{item['text']}"
                for item in docs[:3]
            )

            answer = (
                "I found these relevant excerpts in the project's "
                "local knowledge documents:\n\n"
                + excerpts
            )

        else:
            answer = (
                "I'm the OreVision local assistant. I can answer questions "
                "about the loaded mining dataset, sensor statistics, "
                "potential IQR anomalies, individual records, and documents "
                "in the knowledge_base folder.\n\n"
                "Try asking:\n"
                "- Give me a dataset summary.\n"
                "- How many anomalies were detected?\n"
                "- What is the average methane level?\n"
                "- Show record 10."
            )

    return {
        "response": answer,
        "answer": answer,
        "sources": sources,
        "data_context_available": not frame.empty,
        "rag_context_available": bool(docs),
        "assistant_mode": "local_dataset_and_keyword_retrieval"
    }


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup_event() -> None:
    load_dataset()
    load_saved_index()


# ============================================================
# API ENDPOINTS
# ============================================================

@app.get("/")
def home() -> Dict[str, Any]:
    return {
        "service": app.title,
        "version": app.version,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
def health() -> Dict[str, Any]:
    frame = data_frame if data_frame is not None else load_dataset()

    return {
        "status": "healthy",
        "openai_configured": False,
        "local_assistant_ready": True,
        "assistant_mode": "local_dataset_and_keyword_retrieval",
        "dataset_loaded": not frame.empty,
        "dataset_records": int(len(frame)),
        "data_source": source_name(),
        "rag_chunks": len(rag_chunks),
        "rag_ready": bool(rag_chunks),
        "live_data_confirmed": False
    }


@app.get("/summary")
def summary_endpoint() -> Dict[str, Any]:
    return get_summary()


@app.get("/knowledge")
def knowledge_endpoint() -> Dict[str, Any]:
    frame = data_frame if data_frame is not None else load_dataset()

    return {
        "status": "success" if not frame.empty else "no_data",
        "insights": get_insights(),
        "records": int(len(frame)),
        "columns": [str(column) for column in frame.columns],
        "data_source": source_name(),
        "live_data_confirmed": False
    }


@app.get("/anomalies")
def anomalies_endpoint() -> Dict[str, Any]:
    return get_anomalies()


@app.post("/rag/reindex")
def reindex_endpoint() -> Dict[str, Any]:
    return build_rag_index(force=True)


@app.post("/ai/chat")
def chat_endpoint(request: ChatRequest) -> Dict[str, Any]:
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    return local_chat_answer(message)
