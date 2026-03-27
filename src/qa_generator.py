"""Generates QA pairs from transcript chunks."""

import json
import os
from typing import Dict, List, Optional, Literal
from dataclasses import dataclass, asdict

from rich.console import Console
from src.chunker import TranscriptChunk

console = Console()


QuestionType = Literal["conceptual", "factual", "comparative", "applied"]
Difficulty = Literal["easy", "medium", "hard"]


@dataclass
class QAPair:
    """Represents a QA pair with metadata."""
    id: str
    question: str
    answer: str
    source: Dict
    question_type: QuestionType
    difficulty: Difficulty
    wrong_retrieval_signal: str
    quality_flag: Optional[str] = None


def generate_qa_from_chunk(
    chunk: TranscriptChunk,
    qa_index: int
) -> Optional[QAPair]:
    """
    Generate a QA pair from a single chunk (manual generation).
    For production, this would use an LLM or manual authoring.
    
    This is a template that should be filled in by the user or LLM.
    
    Args:
        chunk: TranscriptChunk object
        qa_index: Index for ID generation
    
    Returns:
        QAPair object or None
    """
    # This is a placeholder - in production, you would:
    # 1. Use an LLM to generate questions
    # 2. Manually review and author high-quality questions
    # 3. Extract answers from the chunk
    
    # For now, return None to indicate manual authoring is needed
    return None


def create_qa_pair(
    qa_id: str,
    question: str,
    answer: str,
    chunk: TranscriptChunk,
    question_type: QuestionType,
    difficulty: Difficulty,
    wrong_retrieval_signal: str
) -> QAPair:
    """
    Create a QA pair object.
    
    Args:
        qa_id: Unique identifier (e.g., "q001")
        question: The question text
        answer: The answer text
        chunk: Source TranscriptChunk
        question_type: Type of question
        difficulty: Difficulty level
        wrong_retrieval_signal: What a RAG system might incorrectly retrieve
    
    Returns:
        QAPair object
    """
    return QAPair(
        id=qa_id,
        question=question,
        answer=answer,
        source={
            "video_title": chunk.video_title,
            "channel": "",  # Will be filled from config
            "timestamp": chunk.timestamp_label,
            "video_id": chunk.video_id
        },
        question_type=question_type,
        difficulty=difficulty,
        wrong_retrieval_signal=wrong_retrieval_signal,
        quality_flag=None
    )


def save_qa_pairs(qa_pairs: List[QAPair], output_path: str) -> bool:
    """
    Save QA pairs to JSON file.
    
    Args:
        qa_pairs: List of QAPair objects
        output_path: Path to save
    
    Returns:
        True if successful
    """
    try:
        qa_dict = [asdict(pair) for pair in qa_pairs]
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(qa_dict, f, indent=2, ensure_ascii=False)
        console.print(f"[green]✓ Saved {len(qa_pairs)} QA pairs[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Error saving QA pairs: {str(e)}[/red]")
        return False


def load_qa_pairs(input_path: str) -> Optional[List[QAPair]]:
    """
    Load QA pairs from JSON file.
    
    Args:
        input_path: Path to QA pairs JSON
    
    Returns:
        List of QAPair objects or None
    """
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            qa_dict = json.load(f)
        
        qa_pairs = [
            QAPair(
                id=q["id"],
                question=q["question"],
                answer=q["answer"],
                source=q["source"],
                question_type=q["question_type"],
                difficulty=q["difficulty"],
                wrong_retrieval_signal=q["wrong_retrieval_signal"],
                quality_flag=q.get("quality_flag")
            )
            for q in qa_dict
        ]
        return qa_pairs
    except Exception as e:
        console.print(f"[red]✗ Error loading QA pairs: {str(e)}[/red]")
        return None


def print_chunks_for_authoring(chunks: List[TranscriptChunk]) -> None:
    """
    Print chunks in a user-friendly format for manual QA authoring.
    
    Args:
        chunks: List of TranscriptChunk objects
    """
    console.print("\n[bold blue]📋 Chunks for Manual QA Authoring:[/bold blue]\n")
    
    for i, chunk in enumerate(chunks, 1):
        console.print(f"[bold cyan]Chunk {i}: {chunk.chunk_id}[/bold cyan]")
        console.print(f"[yellow]Video:[/yellow] {chunk.video_title}")
        console.print(f"[yellow]Timestamp:[/yellow] {chunk.timestamp_label}")
        console.print(f"[yellow]Language:[/yellow] {chunk.language}")
        console.print(f"[dim]────────────────────────────────────────[/dim]")
        console.print(f"{chunk.text}\n")
