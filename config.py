"""Configuration file for RAG Golden Dataset Builder."""

VIDEOS = [
    {
        "id": "aircAruvnKk",
        "title": "But what is a Neural Network?",
        "channel": "3Blue1Brown",
        "language": "en"
    },
    {
        "id": "wjZofJX0v4M",
        "title": "Transformers, explained: the tech behind LLMs",
        "channel": "3Blue1Brown",
        "language": "en"
    },
    {
        "id": "fHF22Wxuyw4",
        "title": "What is Deep Learning?",
        "channel": "CampusX",
        "language": "hi"
    },
    {
        "id": "C6YtPJxNULA",
        "title": "All About ML & Deep Learning",
        "channel": "CodeWithHarry",
        "language": "hi"
    }
]

# Default output paths
TRANSCRIPT_DIR = "data/transcripts"
GOLDEN_DATASET_PATH = "data/golden_dataset.json"
GOLDEN_DATASET_CSV_PATH = "data/golden_dataset.csv"
METHODOLOGY_PATH = "data/methodology.md"

# Chunking parameters
CHUNK_DURATION_SECONDS = 60  # ~60 second chunks
FILLER_WORDS = [
    "um", "uh", "like", "you know", "kind of", "sort of", "basically",
    "actually", "really", "literally", "honestly", "well", "so",
    "uh-huh", "hmm", "yeah", "right"
]

# QA Generation parameters
TARGET_QA_COUNT = 5
MIN_ANSWER_LENGTH = 2  # sentences
MAX_ANSWER_LENGTH = 5  # sentences

# LLM Configuration (optional)
USE_LLM = False
LLM_PROVIDER = "openai"  # or "anthropic"
LLM_MODEL = "gpt-4"  # or "claude-3-sonnet-20240229"
