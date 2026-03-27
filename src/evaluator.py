"""Evaluates QA pairs for quality and groundedness."""

from typing import List, Tuple
from src.qa_generator import QAPair
from src.chunker import TranscriptChunk
from rich.console import Console
from rich.table import Table

console = Console()


def check_answer_groundedness(
    answer: str,
    source_chunk: str,
    min_overlap_ratio: float = 0.15
) -> Tuple[bool, str]:
    """
    Check if answer is grounded in the source chunk.
    Uses simple keyword overlap as a heuristic.
    
    Args:
        answer: The answer text
        source_chunk: The source chunk text
        min_overlap_ratio: Minimum ratio of answer words that must be in source
    
    Returns:
        Tuple of (is_grounded, reason)
    """
    answer_words = set(answer.lower().split())
    source_words = set(source_chunk.lower().split())
    
    # Remove common stopwords
    stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of',
                 'with', 'by', 'from', 'as', 'that', 'this', 'it', 'its',
                 'i', 'you', 'he', 'she', 'we', 'they', 'what', 'which',
                 'who', 'when', 'where', 'why', 'how'}
    
    answer_words = answer_words - stopwords
    source_words = source_words - stopwords
    
    if not answer_words:
        return True, "Answer is too short to evaluate"
    
    overlap = len(answer_words & source_words)
    overlap_ratio = overlap / len(answer_words)
    
    if overlap_ratio >= min_overlap_ratio:
        return True, "Answer is grounded in source"
    else:
        return False, f"Only {overlap_ratio:.1%} of answer words found in source"


def check_answer_length(answer: str, min_sentences: int = 2, max_sentences: int = 5) -> Tuple[bool, str]:
    """
    Check if answer length is appropriate.
    
    Args:
        answer: The answer text
        min_sentences: Minimum number of sentences
        max_sentences: Maximum number of sentences
    
    Returns:
        Tuple of (is_valid, reason)
    """
    sentence_count = answer.count('.') + answer.count('!') + answer.count('?')
    
    if sentence_count < min_sentences:
        return False, f"Answer too short ({sentence_count} sentences, need {min_sentences}-{max_sentences})"
    elif sentence_count > max_sentences:
        return False, f"Answer too long ({sentence_count} sentences, need {min_sentences}-{max_sentences})"
    else:
        return True, f"Answer length OK ({sentence_count} sentences)"


def check_distinctiveness(
    question: str,
    answer: str,
    all_chunks: List[TranscriptChunk],
    source_chunk_id: str
) -> Tuple[bool, str]:
    """
    Check if question+answer is distinctive to the source chunk.
    Ensure it can't easily be answered from other chunks.
    
    Args:
        question: The question text
        answer: The answer text
        all_chunks: All available chunks
        source_chunk_id: ID of the source chunk
    
    Returns:
        Tuple of (is_distinctive, reason)
    """
    # Find the source chunk
    source_chunk = None
    for chunk in all_chunks:
        if chunk.chunk_id == source_chunk_id:
            source_chunk = chunk
            break
    
    if not source_chunk:
        return False, "Source chunk not found"
    
    # Check for key terms in the question
    question_terms = set(word.lower() for word in question.split() 
                        if len(word) > 4)  # Focus on longer, more specific words
    
    # Count how many other chunks contain the answer text
    answer_found_in_other = 0
    for chunk in all_chunks:
        if chunk.chunk_id != source_chunk_id:
            if answer.lower() in chunk.text.lower():
                answer_found_in_other += 1
    
    if answer_found_in_other > 1:
        return False, f"Answer found in {answer_found_in_other} other chunks (not distinctive)"
    else:
        return True, "Answer is distinctive to source chunk"


def evaluate_qa_pair(
    qa_pair: QAPair,
    source_chunks: List[TranscriptChunk],
    all_chunks: List[TranscriptChunk]
) -> QAPair:
    """
    Evaluate a QA pair and set quality flags if needed.
    
    Args:
        qa_pair: The QA pair to evaluate
        source_chunks: Chunks from the source video
        all_chunks: All chunks for distinctiveness check
    
    Returns:
        Updated QAPair with quality_flag set if issues found
    """
    # Find source chunk by matching video_id AND timestamp label
    source_chunk = None
    target_video_id = qa_pair.source.get("video_id", "")
    target_timestamp = qa_pair.source.get("timestamp", "")

    for chunk in source_chunks:
        if chunk.video_id == target_video_id:
            if not target_timestamp or chunk.timestamp_label == target_timestamp:
                source_chunk = chunk
                break

    # Fallback: first chunk from that video
    if not source_chunk:
        for chunk in source_chunks:
            if chunk.video_id == target_video_id:
                source_chunk = chunk
                break

    if not source_chunk:
        qa_pair.quality_flag = "review"
        return qa_pair

    # Skip groundedness check for Hindi-source chunks where we translated the answer
    is_hindi_source = source_chunk.language in ("hi", "hi-IN")
    
    issues = []
    
    # Check groundedness (skip for Hindi-source with English answer — translation is expected)
    if not is_hindi_source:
        grounded, reason1 = check_answer_groundedness(qa_pair.answer, source_chunk.text)
        if not grounded:
            issues.append(reason1)
    
    # Check length
    length_ok, reason2 = check_answer_length(qa_pair.answer)
    if not length_ok:
        issues.append(reason2)
    
    # Check distinctiveness
    distinctive, reason3 = check_distinctiveness(
        qa_pair.question,
        qa_pair.answer,
        all_chunks,
        source_chunk.chunk_id
    )
    if not distinctive:
        issues.append(reason3)
    
    if issues:
        qa_pair.quality_flag = "review"
    else:
        qa_pair.quality_flag = None  # Clear any stale flag from previous evaluation

    return qa_pair


def evaluate_dataset(
    qa_pairs: List[QAPair],
    source_chunks: List[TranscriptChunk],
    all_chunks: List[TranscriptChunk]
) -> Tuple[List[QAPair], dict]:
    """
    Evaluate all QA pairs in a dataset.
    
    Args:
        qa_pairs: List of QA pairs to evaluate
        source_chunks: Chunks from the source videos
        all_chunks: All chunks for distinctiveness check
    
    Returns:
        Tuple of (updated qa_pairs, evaluation summary)
    """
    console.print("\n[bold blue]🔍 Evaluating QA Pairs...[/bold blue]\n")
    
    updated_pairs = []
    review_count = 0
    
    for qa_pair in qa_pairs:
        updated = evaluate_qa_pair(qa_pair, source_chunks, all_chunks)
        updated_pairs.append(updated)
        if updated.quality_flag == "review":
            review_count += 1
    
    # Print summary table
    table = Table(title="QA Pair Evaluation Summary")
    table.add_column("ID", style="cyan")
    table.add_column("Question", style="magenta")
    table.add_column("Quality Flag", style="yellow")
    
    for pair in updated_pairs:
        flag = pair.quality_flag or "✓ OK"
        table.add_row(pair.id, pair.question[:50] + "...", flag)
    
    console.print(table)
    
    summary = {
        "total": len(qa_pairs),
        "review_needed": review_count,
        "passed": len(qa_pairs) - review_count
    }
    
    console.print(f"\n[green]✓ {summary['passed']}/{summary['total']} passed[/green]")
    if review_count > 0:
        console.print(f"[yellow]⚠ {review_count} require review[/yellow]")
    
    return updated_pairs, summary
