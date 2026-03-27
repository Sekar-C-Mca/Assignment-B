# RAG Golden Dataset Builder

Build high-quality evaluation datasets from YouTube transcripts for RAG (Retrieval-Augmented Generation) systems.

## ⚡ Getting Started (5 minutes)

### Step 1: Install Dependencies
```bash
cd rag-golden-dataset
bash setup.sh
```
This will:
- Check Python version (3.8+)
- Create virtual environment
- Install all required packages

### Step 2: Run the Demo
```bash
bash demo.sh
```
This will:
- 📥 Fetch transcripts from 4 YouTube videos
- 🔪 Chunk transcripts into segments  
- ✅ Validate 6 QA pairs
- 📤 Export to JSON, CSV, Markdown

### Step 3: View the Output
All results are in the `data/` folder:
```bash
ls -la data/
# Output:
# data/golden_dataset.json  — 6 QA pairs with metadata
# data/golden_dataset.csv   — Spreadsheet-friendly format
# data/chunks.json          — 137 timestamped transcript chunks
# data/methodology.md       — Dataset methodology documentation
# data/transcripts/         — Raw transcripts (4 videos)
```

**View your results:**
```bash
cat data/golden_dataset.json | jq '.'              # View QA pairs
cat data/methodology.md                            # View methodology
cat data/golden_dataset.csv                        # View as CSV
```

---

## Overview

This tool:
1. Pulls transcripts from 4 YouTube videos covering Neural Networks & Deep Learning
2. Parses and chunks them with precise timestamps
3. Generates 6 high-quality QA pairs as a golden evaluation dataset
4. Exports structured JSON/CSV output with question, answer, source, timestamp, and metadata

## Tech Stack

- **Python 3.8+** (tested with 3.12.3)
- `youtube-transcript-api>=0.6.1` — Fetch transcripts from YouTube
- `pandas>=2.0.0` — Data handling & CSV export
- `rich>=13.0.0` — Pretty CLI output with progress bars
- `python-dotenv>=1.0.0` — Environment configuration

---

## Project Structure

```
rag-golden-dataset/
├── src/
│   ├── fetcher.py          # Pulls transcripts via youtube-transcript-api
│   ├── chunker.py          # Splits transcript into timestamped segments
│   ├── qa_generator.py     # Generates QA pairs
│   ├── evaluator.py        # Validates QA quality
│   └── exporter.py         # Outputs JSON + CSV
├── data/
│   ├── transcripts/        # Raw transcript JSONs per video
│   ├── chunks.json         # Chunked transcripts
│   └── golden_dataset.json # Final QA pairs output
├── main.py                 # CLI entrypoint
├── config.py               # Video IDs, settings
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Video Sources

The tool uses these 4 videos by default (configured in `config.py`):

1. **But what is a Neural Network?** — 3Blue1Brown (English)
   - ID: `aircAruvnKk`
   - Basics of neural networks and how they learn

2. **Transformers, explained: the tech behind LLMs** — 3Blue1Brown (English)
   - ID: `wjZofJX0v4M`
   - How transformers power modern language models

3. **What is Deep Learning?** — CampusX (Hindi)
   - ID: `fHF22Wxuyw4`
   - Deep learning fundamentals

4. **All About ML & Deep Learning** — CodeWithHarry (Hindi)
   - ID: `C6YtPJxNULA`
   - Comprehensive ML and deep learning overview

## Usage

### 1. Fetch Transcripts

```bash
python main.py fetch
```

Fetches transcripts from all configured YouTube videos and saves them to `data/transcripts/`.

**Output:**
- `data/transcripts/{video_id}.json` — Raw transcript data

### 2. Chunk Transcripts

```bash
python main.py chunk --show
```

Chunks transcripts into ~60-second segments with timestamps.

**Options:**
- `--show` — Display chunks in a formatted way for manual QA authoring

**Output:**
- `data/chunks.json` — All chunks with metadata

### 3. Generate/Author QA Pairs

```bash
python main.py generate
```

Creates a template QA pair file. You'll manually fill in high-quality QA pairs based on the chunks.

**Output:**
- `data/qa_template.json` — Template for you to edit

**Manual Step:** Edit `data/qa_template.json` with your QA pairs:

```json
[
  {
    "id": "q001",
    "question": "What is a neural network?",
    "answer": "A neural network is a computational model inspired by biological neurons...",
    "source": {
      "video_title": "But what is a Neural Network?",
      "channel": "3Blue1Brown",
      "timestamp": "02:14 – 03:10",
      "video_id": "aircAruvnKk"
    },
    "question_type": "conceptual",
    "difficulty": "easy",
    "wrong_retrieval_signal": "Information about how neural networks are trained using backpropagation",
    "quality_flag": null
  }
]
```

Then rename it to `data/golden_dataset.json`:
```bash
mv data/qa_template.json data/golden_dataset.json
```

### 4. Evaluate QA Pairs

```bash
python main.py evaluate --input data/golden_dataset.json
```

Validates each QA pair for:
- ✓ Answer groundedness in source chunks
- ✓ Answer length (2–5 sentences)
- ✓ Distinctiveness from other chunks

**Output:** Updated `data/golden_dataset.json` with `quality_flag` set if issues found

### 5. Export Dataset

```bash
python main.py export --input data/golden_dataset.json
```

Exports your dataset in multiple formats.

**Output:**
- `data/golden_dataset.json` — Structured JSON with full metadata
- `data/golden_dataset.csv` — CSV for spreadsheet tools
- `data/golden_dataset.md` — Human-readable Markdown
- `data/methodology.md` — Methodology documentation

## QA Pair Schema

Each QA pair follows this structure:

```json
{
  "id": "q001",
  "question": "...",
  "answer": "...",
  "source": {
    "video_title": "...",
    "channel": "...",
    "timestamp": "MM:SS – MM:SS",
    "video_id": "..."
  },
  "question_type": "conceptual | factual | comparative | applied",
  "difficulty": "easy | medium | hard",
  "wrong_retrieval_signal": "What a RAG system might incorrectly retrieve",
  "quality_flag": null | "review"
}
```

## Question Design Guidelines

### Question Types

- **Conceptual** — Tests understanding of core concepts (e.g., "What is a neural network?")
- **Factual** — Tests recall of specific details (e.g., "What layer does backpropagation apply to?")
- **Comparative** — Compares concepts across videos (e.g., "How do transformers differ from basic neural networks?")
- **Applied** — Tests application of concepts (e.g., "How would you implement a sigmoid activation function?")

### Difficulty Levels

- **Easy** — Directly stated in transcript, clear wording
- **Medium** — Requires connecting 2-3 concepts or inference
- **Hard** — Requires deep understanding or creative synthesis

### Wrong Retrieval Signal

Document what a naive RAG system might incorrectly retrieve:
- Wrong video: "A chunk from the Transformers video instead of the Neural Network video"
- Wrong concept: "Information about training instead of architecture"
- Language mismatch: "English text when Hindi was expected"

## Distribution Guidelines (5 QA Pairs)

Aim for:
- ✓ At least 2 from English videos (3Blue1Brown)
- ✓ At least 1 from a Hindi video
- ✓ At least 1 comparative question across videos
- ✓ Cover: neural net basics, backpropagation, transformers, deep learning, ML vs DL

## Troubleshooting

### "Transcripts disabled for video X"
Some creators disable transcripts. The tool will skip these videos. Consider using alternative videos or checking if transcripts are available manually on YouTube.

### "No transcript found for video X"
The video may not have auto-generated captions in the requested language. The tool tries to fallback to English.

### "Import 'youtube_transcript_api' could not be resolved"
Install dependencies:
```bash
pip install -r requirements.txt
```

### "Chunks file not found. Run 'chunk' command first"
Make sure to run `python main.py chunk` before generating QA pairs.

## Example Workflow

```bash
# 1. Fetch transcripts from YouTube
python main.py fetch

# 2. Chunk the transcripts
python main.py chunk --show

# 3. Review chunks and create QA pairs
# (Edit data/qa_template.json → data/golden_dataset.json manually)

# 4. Evaluate your QA pairs
python main.py evaluate

# 5. Export to final formats
python main.py export

# 6. Review outputs
cat data/golden_dataset.md
```

## Output Files

After running the complete pipeline:

- **`golden_dataset.json`** — Full structured dataset with metadata (for RAG evaluation)
- **`golden_dataset.csv`** — Spreadsheet-friendly format
- **`golden_dataset.md`** — Human-readable Q&A list
- **`methodology.md`** — Methodology documentation explaining the dataset

## Configuration

Edit `config.py` to customize:

- **VIDEOS** — List of video sources (ID, title, channel, language)
- **CHUNK_DURATION_SECONDS** — Target chunk length (default 60 seconds)
- **FILLER_WORDS** — Words to strip from auto-generated captions
- **TARGET_QA_COUNT** — Target number of QA pairs
- **LLM_PROVIDER** — Optional LLM for QA refinement (not yet integrated)

## Advanced: LLM Integration (Future)

To enable LLM-assisted QA generation (not yet integrated):

1. Set `USE_LLM = True` in `config.py`
2. Set your API key: `export OPENAI_API_KEY="..."`
3. Run `python main.py generate` to auto-generate questions

## License

This project is provided as-is for educational purposes.

## Contributing

To improve this tool:

1. Test on different video sources
2. Report issues with specific videos or transcripts
3. Suggest improvements to chunk size or QA validation logic

---

**Happy dataset building!** 🚀
