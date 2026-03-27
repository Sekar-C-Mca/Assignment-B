"""Main CLI entrypoint for RAG Golden Dataset Builder."""

import argparse
import sys
import json
from pathlib import Path

from rich.console import Console
from rich.progress import Progress

import config
from src.fetcher import fetch_all_transcripts, load_transcript
from src.chunker import chunk_transcript, TranscriptChunk
from src.qa_generator import load_qa_pairs, save_qa_pairs, print_chunks_for_authoring
from src.evaluator import evaluate_dataset
from src.exporter import export_dataset, generate_methodology

console = Console()


def cmd_fetch(args):
    """Fetch transcripts from YouTube videos."""
    console.print("[bold blue]Starting transcript fetch...[/bold blue]\n")
    
    results = fetch_all_transcripts(config.VIDEOS, config.TRANSCRIPT_DIR)
    
    successful = sum(results.values())
    if successful == 0:
        console.print("[red bold]✗ No transcripts fetched. Check video IDs and internet connection.[/red bold]")
        return False
    
    return True


def cmd_chunk(args):
    """Chunk transcripts into segments."""
    console.print("\n[bold blue]Chunking transcripts...[/bold blue]\n")
    
    all_chunks = []
    
    for video in config.VIDEOS:
        video_id = video["id"]
        title = video["title"]
        language = video.get("language", "en")
        
        # Load transcript
        transcript = load_transcript(video_id, config.TRANSCRIPT_DIR)
        if not transcript:
            console.print(f"[yellow]⚠ Transcript not found for {title}[/yellow]")
            continue
        
        # Chunk it
        chunks = chunk_transcript(
            video_id=video_id,
            video_title=title,
            transcript=transcript,
            chunk_duration=config.CHUNK_DURATION_SECONDS,
            filler_words=config.FILLER_WORDS,
            language=language
        )
        
        all_chunks.extend(chunks)
        console.print(f"[green]✓ Chunked {title}: {len(chunks)} chunks[/green]")
    
    # Save chunks
    chunks_path = "data/chunks.json"
    if all_chunks:
        chunks_dict = [
            {
                "chunk_id": c.chunk_id,
                "video_id": c.video_id,
                "video_title": c.video_title,
                "start_time": c.start_time,
                "end_time": c.end_time,
                "text": c.text,
                "timestamp_label": c.timestamp_label,
                "language": c.language
            }
            for c in all_chunks
        ]
        
        Path("data").mkdir(exist_ok=True)
        with open(chunks_path, 'w', encoding='utf-8') as f:
            json.dump(chunks_dict, f, indent=2, ensure_ascii=False)
        
        console.print(f"[green]✓ Saved {len(all_chunks)} total chunks to {chunks_path}[/green]")
    
    # Print chunks for manual authoring
    if args.show:
        print_chunks_for_authoring(all_chunks)
    
    return True


def cmd_generate(args):
    """Generate QA pairs (interactive mode for manual creation)."""
    console.print("\n[bold blue]Generating QA pairs...[/bold blue]\n")
    
    # Load chunks
    chunks_path = "data/chunks.json"
    if not Path(chunks_path).exists():
        console.print(f"[red]✗ Chunks file not found. Run 'chunk' command first.[/red]")
        return False
    
    with open(chunks_path, 'r', encoding='utf-8') as f:
        chunks_data = json.load(f)
    
    all_chunks = [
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
        for c in chunks_data
    ]
    
    console.print(f"[cyan]Loaded {len(all_chunks)} chunks[/cyan]")
    console.print("[yellow]Note: QA generation requires manual authoring or LLM integration.[/yellow]")
    console.print("[dim]A template QA pair file has been created. Please fill in your QA pairs manually.[/dim]\n")
    
    # Create sample QA file structure
    sample_qa = []
    console.print("[bold blue]Sample QA pair structure:[/bold blue]")
    console.print("""
{
  "id": "q001",
  "question": "What is a neural network?",
  "answer": "A neural network is...",
  "source": {
    "video_title": "But what is a Neural Network?",
    "channel": "3Blue1Brown",
    "timestamp": "02:14 – 03:10",
    "video_id": "aircAruvnKk"
  },
  "question_type": "conceptual",
  "difficulty": "easy",
  "wrong_retrieval_signal": "...",
  "quality_flag": null
}
    """)
    
    qa_template_path = "data/qa_template.json"
    Path("data").mkdir(exist_ok=True)
    with open(qa_template_path, 'w', encoding='utf-8') as f:
        json.dump(sample_qa, f, indent=2)
    
    console.print(f"[green]✓ Template saved to {qa_template_path}[/green]")
    console.print("[cyan]Edit this file with your QA pairs, then use 'evaluate' command.[/cyan]")
    
    return True


def cmd_evaluate(args):
    """Evaluate QA pairs for quality."""
    console.print("\n[bold blue]Evaluating QA pairs...[/bold blue]\n")
    
    qa_path = args.input or "data/golden_dataset.json"
    
    if not Path(qa_path).exists():
        console.print(f"[red]✗ QA file not found: {qa_path}[/red]")
        return False
    
    # Load QA pairs
    qa_pairs = load_qa_pairs(qa_path)
    if not qa_pairs:
        console.print("[red]✗ Could not load QA pairs[/red]")
        return False
    
    # Load chunks for evaluation
    chunks_path = "data/chunks.json"
    if not Path(chunks_path).exists():
        console.print(f"[red]✗ Chunks file not found.[/red]")
        return False
    
    with open(chunks_path, 'r', encoding='utf-8') as f:
        chunks_data = json.load(f)
    
    all_chunks = [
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
        for c in chunks_data
    ]
    
    # Evaluate
    evaluated_pairs, summary = evaluate_dataset(qa_pairs, all_chunks, all_chunks)
    
    # Save evaluated pairs
    save_qa_pairs(evaluated_pairs, qa_path)
    
    return True


def cmd_export(args):
    """Export dataset to JSON, CSV, and Markdown."""
    console.print("\n[bold blue]Exporting dataset...[/bold blue]\n")
    
    qa_path = args.input or "data/golden_dataset.json"
    
    if not Path(qa_path).exists():
        console.print(f"[red]✗ QA file not found: {qa_path}[/red]")
        return False
    
    # Load QA pairs
    qa_pairs = load_qa_pairs(qa_path)
    if not qa_pairs:
        console.print("[red]✗ Could not load QA pairs[/red]")
        return False
    
    # Determine output paths
    base_dir = Path(qa_path).parent
    base_name = Path(qa_path).stem
    
    json_path = base_dir / f"{base_name}.json"
    csv_path = base_dir / f"{base_name}.csv"
    methodology_path = base_dir / "methodology.md"
    
    # Export
    success = export_dataset(
        qa_pairs,
        str(json_path),
        str(csv_path),
        str(methodology_path)
    )
    
    if success:
        console.print("\n[green bold]✓ Export completed![/green bold]")
        console.print(f"[cyan]Files created:[/cyan]")
        console.print(f"  - {json_path}")
        console.print(f"  - {csv_path}")
        console.print(f"  - {csv_path.with_suffix('.md')}")
        console.print(f"  - {methodology_path}")
    
    return success


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="RAG Golden Dataset Builder - Generate evaluation datasets from YouTube transcripts"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Fetch command
    fetch_parser = subparsers.add_parser("fetch", help="Fetch transcripts from YouTube")
    
    # Chunk command
    chunk_parser = subparsers.add_parser("chunk", help="Chunk transcripts into segments")
    chunk_parser.add_argument("--show", action="store_true", help="Display chunks for manual authoring")
    
    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate QA pairs")
    gen_parser.add_argument("--count", type=int, default=5, help="Target number of QA pairs")
    
    # Evaluate command
    eval_parser = subparsers.add_parser("evaluate", help="Evaluate QA pairs for quality")
    eval_parser.add_argument("--input", help="Path to QA file")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export dataset")
    export_parser.add_argument("--input", help="Path to QA file")
    export_parser.add_argument("--format", choices=["json", "csv", "md", "all"], 
                              default="all", help="Export format")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    try:
        if args.command == "fetch":
            success = cmd_fetch(args)
        elif args.command == "chunk":
            success = cmd_chunk(args)
        elif args.command == "generate":
            success = cmd_generate(args)
        elif args.command == "evaluate":
            success = cmd_evaluate(args)
        elif args.command == "export":
            success = cmd_export(args)
        else:
            parser.print_help()
            return 1
        
        return 0 if success else 1
    
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user[/yellow]")
        return 1
    except Exception as e:
        console.print(f"\n[red bold]✗ Error: {str(e)}[/red bold]")
        if args and hasattr(args, 'verbose'):
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
