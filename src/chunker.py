"""Chunks transcripts into timestamped segments."""

import json
import re
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

from rich.console import Console

console = Console()


@dataclass
class TranscriptChunk:
    """Represents a chunk of transcript with timestamp."""
    chunk_id: str
    video_id: str
    video_title: str
    start_time: float
    end_time: float
    text: str
    timestamp_label: str
    language: str = "en"


def format_timestamp(seconds: float) -> str:
    """Convert seconds to MM:SS format."""
    minutes = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{minutes:02d}:{secs:02d}"


def clean_text(text: str, filler_words: List[str]) -> str:
    """
    Remove filler words and clean up text.
    
    Args:
        text: Raw text
        filler_words: List of filler words to remove
    
    Returns:
        Cleaned text
    """
    # Convert to lowercase for matching
    words = text.split()
    cleaned_words = []
    
    for word in words:
        # Remove punctuation for comparison
        word_clean = re.sub(r'[^\w]', '', word.lower())
        if word_clean not in filler_words:
            cleaned_words.append(word)
    
    result = ' '.join(cleaned_words)
    # Clean up multiple spaces
    result = re.sub(r'\s+', ' ', result).strip()
    return result


def chunk_transcript(
    video_id: str,
    video_title: str,
    transcript: List[Dict],
    chunk_duration: int = 60,
    filler_words: Optional[List[str]] = None,
    language: str = "en"
) -> List[TranscriptChunk]:
    """
    Chunk transcript into ~chunk_duration second segments.
    
    Args:
        video_id: YouTube video ID
        video_title: Video title
        transcript: List of transcript entries (from api or saved JSON)
        chunk_duration: Target duration in seconds (default 60)
        filler_words: Words to remove from text
        language: Language code
    
    Returns:
        List of TranscriptChunk objects
    """
    if filler_words is None:
        filler_words = []
    
    chunks = []
    chunk_id_counter = 0
    
    current_chunk_start = 0
    current_chunk_text = []
    current_chunk_end = 0
    
    for entry in transcript:
        text = entry.get("text", "").strip()
        start = entry.get("start", 0)
        duration = entry.get("duration", 0)
        end = start + duration
        
        # Check if adding this entry would exceed chunk duration
        if current_chunk_text and (end - current_chunk_start) > chunk_duration:
            # Save current chunk
            full_text = " ".join(current_chunk_text)
            cleaned_text = clean_text(full_text, filler_words)
            
            if cleaned_text.strip():  # Only save non-empty chunks
                chunk = TranscriptChunk(
                    chunk_id=f"{video_id}_chunk_{chunk_id_counter:03d}",
                    video_id=video_id,
                    video_title=video_title,
                    start_time=current_chunk_start,
                    end_time=current_chunk_end,
                    text=cleaned_text,
                    timestamp_label=f"{format_timestamp(current_chunk_start)} – {format_timestamp(current_chunk_end)}",
                    language=language
                )
                chunks.append(chunk)
                chunk_id_counter += 1
            
            # Start new chunk
            current_chunk_start = start
            current_chunk_text = [text] if text else []
            current_chunk_end = end
        else:
            # Add to current chunk
            if not current_chunk_text:
                current_chunk_start = start
            
            if text:
                current_chunk_text.append(text)
            current_chunk_end = end
    
    # Save final chunk
    if current_chunk_text:
        full_text = " ".join(current_chunk_text)
        cleaned_text = clean_text(full_text, filler_words)
        
        if cleaned_text.strip():
            chunk = TranscriptChunk(
                chunk_id=f"{video_id}_chunk_{chunk_id_counter:03d}",
                video_id=video_id,
                video_title=video_title,
                start_time=current_chunk_start,
                end_time=current_chunk_end,
                text=cleaned_text,
                timestamp_label=f"{format_timestamp(current_chunk_start)} – {format_timestamp(current_chunk_end)}",
                language=language
            )
            chunks.append(chunk)
    
    return chunks


def save_chunks(chunks: List[TranscriptChunk], output_path: str) -> bool:
    """
    Save chunks to JSON file.
    
    Args:
        chunks: List of TranscriptChunk objects
        output_path: Path to save chunks
    
    Returns:
        True if successful, False otherwise
    """
    try:
        chunks_dict = [asdict(chunk) for chunk in chunks]
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(chunks_dict, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        console.print(f"[red]✗ Error saving chunks: {str(e)}[/red]")
        return False


def load_chunks(input_path: str) -> Optional[List[TranscriptChunk]]:
    """
    Load chunks from JSON file.
    
    Args:
        input_path: Path to chunks JSON
    
    Returns:
        List of TranscriptChunk objects or None
    """
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            chunks_dict = json.load(f)
        
        chunks = [
            TranscriptChunk(
                chunk_id=c["chunk_id"],
                video_id=c["video_id"],
                video_title=c["video_title"],
                start_time=c["start_time"],
                end_time=c["end_time"],
                text=c["text"],
                timestamp_label=c["timestamp_label"],
                language=c.get("language", "en")
            )
            for c in chunks_dict
        ]
        return chunks
    except Exception as e:
        console.print(f"[red]✗ Error loading chunks: {str(e)}[/red]")
        return None
