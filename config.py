import os

# ── Base Paths ───────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_CACHE_DIR = os.path.join(BASE_DIR, "model_cache")

# ── Text Generation Model ────────────────────────────────────────────────
# Small model suitable for 8GB RAM. Generates structured analysis reports.
TEXT_GEN_MODEL = "google/flan-t5-small"        # ~300MB, fast on CPU
TEXT_GEN_MAX_LENGTH = 512
TEXT_GEN_MAX_NEW_TOKENS = 400

# ── Embeddings Model ─────────────────────────────────────────────────────
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # ~80MB

# ── NLP Model ────────────────────────────────────────────────────────────
SPACY_MODEL = "en_core_web_sm"                 # ~12MB

# ── Classifier Model ─────────────────────────────────────────────────────
CLASSIFIER_MODEL = "facebook/bart-large-mnli"  # zero-shot classification (~1.6GB)

# ── Hardware (set at runtime) ────────────────────────────────────────────
# Torch is imported at runtime in each tool to avoid startup dependency
DEVICE = "cpu"  # Will be auto-detected
TORCH_DTYPE = "float32"  # Will be auto-set

# ── Flask Configuration ──────────────────────────────────────────────────
DEBUG = os.environ.get("FLASK_DEBUG", "True") == "True"
SECRET_KEY = os.environ.get(
    "FLASK_SECRET_KEY",
    "ai-tools-suite-dev-key-change-in-production"
)
MAX_CONTENT_LENGTH = 16 * 1024 * 1024   # 16 MB upload limit

# ── Theme ─────────────────────────────────────────────────────────────────
DEFAULT_THEME = "dark"

# ── Upload Settings ──────────────────────────────────────────────────────
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
