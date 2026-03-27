"""Fetches transcripts from YouTube videos using the youtube-transcript-api."""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from rich.console import Console

console = Console()


def fetch_transcript(video_id: str, languages: List[str]) -> Optional[List[Dict]]:
    """
    Fetch transcript for a single video.

    Args:
        video_id: YouTube video ID
        languages: List of language codes to try (e.g., ['en', 'hi'])

    Returns:
        List of transcript entry dicts {text, start, duration} or None if failed
    """
    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id, languages=languages)
        # Convert FetchedTranscriptSnippet objects to plain dicts
        transcript = [
            {"text": snippet.text, "start": snippet.start, "duration": snippet.duration}
            for snippet in fetched
        ]
        return transcript
    except NoTranscriptFound:
        console.print(f"[yellow]⚠ No transcript found for video {video_id}[/yellow]")
        return None
    except TranscriptsDisabled:
        console.print(f"[yellow]⚠ Transcripts disabled for video {video_id}[/yellow]")
        return None
    except Exception as e:
        console.print(f"[red]✗ Error fetching video {video_id}: {str(e)}[/red]")
        return None


def save_transcript(video_id: str, transcript: List[Dict], output_dir: str) -> bool:
    """
    Save transcript to JSON file.

    Args:
        video_id: YouTube video ID
        transcript: Transcript data
        output_dir: Directory to save transcripts

    Returns:
        True if saved successfully, False otherwise
    """
    try:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        output_path = os.path.join(output_dir, f"{video_id}.json")

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(transcript, f, indent=2, ensure_ascii=False)

        console.print(f"[green]✓ Saved transcript for {video_id} ({len(transcript)} entries)[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Error saving transcript {video_id}: {str(e)}[/red]")
        return False


def fetch_all_transcripts(videos: List[Dict], output_dir: str) -> Dict[str, bool]:
    """
    Fetch transcripts for all videos.

    Args:
        videos: List of video configs
        output_dir: Directory to save transcripts

    Returns:
        Dictionary mapping video_id to fetch success status
    """
    console.print("[bold blue]📥 Fetching transcripts...[/bold blue]")
    results = {}

    for i, video in enumerate(videos, 1):
        video_id = video["id"]
        title = video["title"]
        language = video.get("language", "en")

        # Try primary language first, then fallback to English
        if language == "en":
            languages = ["en"]
        else:
            languages = [language, "en"]  # e.g. ['hi', 'en']

        console.print(f"[cyan][{i}/{len(videos)}] Fetching: {title}[/cyan]")

        transcript = fetch_transcript(video_id, languages=languages)
        if transcript:
            success = save_transcript(video_id, transcript, output_dir)
            results[video_id] = success
        else:
            results[video_id] = False

    successful = sum(results.values())
    console.print(f"[bold][green]✓ Fetched {successful}/{len(videos)} transcripts[/green][/bold]")

    return results


def load_transcript(video_id: str, transcript_dir: str) -> Optional[List[Dict]]:
    """
    Load a previously saved transcript from disk.

    Args:
        video_id: YouTube video ID
        transcript_dir: Directory where transcripts are stored

    Returns:
        Transcript data or None if not found
    """
    transcript_path = os.path.join(transcript_dir, f"{video_id}.json")

    if not os.path.exists(transcript_path):
        return None

    try:
        with open(transcript_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        console.print(f"[red]✗ Error loading transcript {video_id}: {str(e)}[/red]")
        return None
