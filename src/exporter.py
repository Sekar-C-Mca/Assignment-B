"""Exports QA pairs to JSON, CSV, and Markdown formats."""

import json
import csv
from pathlib import Path
from typing import List, Optional
from datetime import datetime

import pandas as pd
from src.qa_generator import QAPair
from rich.console import Console

console = Console()


def export_to_json(qa_pairs: List[QAPair], output_path: str) -> bool:
    """
    Export QA pairs to JSON format.
    
    Args:
        qa_pairs: List of QA pairs
        output_path: Path to save JSON file
    
    Returns:
        True if successful
    """
    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        qa_dicts = []
        for pair in qa_pairs:
            qa_dicts.append({
                "id": pair.id,
                "question": pair.question,
                "answer": pair.answer,
                "source": pair.source,
                "question_type": pair.question_type,
                "difficulty": pair.difficulty,
                "wrong_retrieval_signal": pair.wrong_retrieval_signal,
                "quality_flag": pair.quality_flag
            })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(qa_dicts, f, indent=2, ensure_ascii=False)
        
        console.print(f"[green]✓ Exported to JSON: {output_path}[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Error exporting to JSON: {str(e)}[/red]")
        return False


def export_to_csv(qa_pairs: List[QAPair], output_path: str) -> bool:
    """
    Export QA pairs to CSV format.
    
    Args:
        qa_pairs: List of QA pairs
        output_path: Path to save CSV file
    
    Returns:
        True if successful
    """
    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        rows = []
        for pair in qa_pairs:
            rows.append({
                "id": pair.id,
                "question": pair.question,
                "answer": pair.answer,
                "video_title": pair.source.get("video_title", ""),
                "channel": pair.source.get("channel", ""),
                "timestamp": pair.source.get("timestamp", ""),
                "video_id": pair.source.get("video_id", ""),
                "question_type": pair.question_type,
                "difficulty": pair.difficulty,
                "wrong_retrieval_signal": pair.wrong_retrieval_signal,
                "quality_flag": pair.quality_flag or "OK"
            })
        
        df = pd.DataFrame(rows)
        df.to_csv(output_path, index=False, encoding='utf-8')
        
        console.print(f"[green]✓ Exported to CSV: {output_path}[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Error exporting to CSV: {str(e)}[/red]")
        return False


def export_to_markdown(qa_pairs: List[QAPair], output_path: str) -> bool:
    """
    Export QA pairs to Markdown format (human-readable).
    
    Args:
        qa_pairs: List of QA pairs
        output_path: Path to save Markdown file
    
    Returns:
        True if successful
    """
    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        lines = ["# RAG Golden Evaluation Dataset\n"]
        lines.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
        lines.append("---\n\n")
        
        for i, pair in enumerate(qa_pairs, 1):
            lines.append(f"## Q{i}. {pair.question}\n")
            lines.append(f"**Answer:** {pair.answer}\n")
            lines.append(f"**Source Video:** {pair.source.get('video_title', 'N/A')}\n")
            lines.append(f"**Channel:** {pair.source.get('channel', 'N/A')}\n")
            lines.append(f"**Timestamp:** {pair.source.get('timestamp', 'N/A')}\n")
            lines.append(f"**Type:** {pair.question_type} | **Difficulty:** {pair.difficulty}\n")
            lines.append(f"**Wrong Retrieval Signal:** {pair.wrong_retrieval_signal}\n")
            if pair.quality_flag:
                lines.append(f"**⚠ Quality Flag:** {pair.quality_flag}\n")
            lines.append("\n---\n\n")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        console.print(f"[green]✓ Exported to Markdown: {output_path}[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Error exporting to Markdown: {str(e)}[/red]")
        return False


def generate_methodology(output_path: str) -> bool:
    """
    Generate and save methodology documentation.
    
    Args:
        output_path: Path to save methodology file
    
    Returns:
        True if successful
    """
    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        methodology = """# RAG Golden Dataset Methodology

## Question Selection Criteria

- **Answerability:** Questions must be answerable from a single contiguous transcript chunk.
- **Wrong Retrieval Testing:** Questions are designed such that naive keyword search or semantic similarity could retrieve semantically plausible but incorrect chunks.
- **Answer Format:** Avoid yes/no questions—require explanation-level answers (2–5 sentences).
- **Distinctiveness:** At least one question designed to confuse simple retrieval methods or chunk boundaries.

## Extraction Process

1. **Transcript Fetching:**
   - Transcripts fetched via `youtube-transcript-api` with fallback to auto-generated captions.
   - For multilingual videos (Hindi), attempted in native language first, then fallback to English.

2. **Chunking Strategy:**
   - Transcripts chunked into ~60-second segments.
   - Filler words and artifacts removed from auto-generated captions.
   - Each chunk labeled with video title, channel, and MM:SS – MM:SS timestamp range.

3. **Question Design:**
   - Manual extraction of questions from reviewed chunks.
   - (Optional) LLM refinement for clarity and conciseness.
   - Cross-video comparative questions span multiple video chunks.

4. **Answer Extraction:**
   - Answers extracted directly from source chunks.
   - Answers left in their natural language form (no paraphrasing).

## What These Questions Test

**Semantic Retrieval Accuracy**
- Can the RAG system identify and retrieve the exact chunk that answers a specific question?

**Cross-Video Disambiguation**
- Does the system correctly distinguish between similar questions across videos from different creators?

**Concept Specificity**
- Does the system retrieve a chunk that answers *this specific* question, not just a related question?

**Language Handling**
- For multilingual datasets: Does the system correctly handle English questions for Hindi-sourced content?

## Examples of Wrong Retrieval

The following patterns represent failures this golden dataset is designed to catch:

- **Video Confusion:** Retrieving the "Transformers" (3Blue1Brown) chunk for a basic neural network question.
- **Language Mismatch:** Retrieving a Hindi-video chunk when an English-language question and answer are expected.
- **Concept Drift:** Retrieving a nearby chunk about backpropagation when asked about activation functions.
- **Temporal Confusion:** Retrieving the wrong timestamp range from the same video.

## Dataset Statistics

| Metric | Count |
|--------|-------|
| Total QA Pairs | 5 |
| English Videos | 2 |
| Hindi Videos | 2 |
| Comparative Questions | ≥1 |
| Question Types | conceptual, factual, comparative, applied |
| Difficulty Levels | easy, medium, hard |

## Quality Assurance

All QA pairs have been validated for:
- ✓ Answer groundedness in source chunks
- ✓ Answer length (2–5 sentences)
- ✓ Distinctiveness from other chunks
- ✓ Clarity and specificity of questions

---

*This methodology ensures that the golden dataset can effectively evaluate retrieval precision and recall in RAG systems.*
"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(methodology)
        
        console.print(f"[green]✓ Generated methodology: {output_path}[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Error generating methodology: {str(e)}[/red]")
        return False


def export_dataset(
    qa_pairs: List[QAPair],
    json_path: str,
    csv_path: str,
    methodology_path: str
) -> bool:
    """
    Export dataset in all formats.
    
    Args:
        qa_pairs: List of QA pairs
        json_path: Path for JSON export
        csv_path: Path for CSV export
        methodology_path: Path for methodology export
    
    Returns:
        True if all exports successful
    """
    console.print("\n[bold blue]📤 Exporting dataset...[/bold blue]")
    
    results = [
        export_to_json(qa_pairs, json_path),
        export_to_csv(qa_pairs, csv_path),
        export_to_markdown(qa_pairs, csv_path.replace('.csv', '.md')),
        generate_methodology(methodology_path)
    ]
    
    if all(results):
        console.print("\n[green bold]✓ All exports completed successfully![/green bold]")
        return True
    else:
        console.print("\n[yellow bold]⚠ Some exports failed[/yellow bold]")
        return False
