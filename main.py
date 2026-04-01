#!/usr/bin/env python3
"""
AutoAI Transcript Task Extractor
Transcribe meeting recordings and extract action items.
"""

import argparse
import json
import csv
import logging
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from transcript import transcribe_audio
from extract import extract_tasks_with_assignees, format_readable

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def tasks_to_json(tasks: Dict) -> str:
    """Convert tasks dict to JSON format."""
    output = {}
    for person, task_list in sorted(tasks.items()):
        output[person] = []
        for task, assigned_by in task_list:
            output[person].append({
                "task": task,
                "assigned_by": assigned_by
            })
    return json.dumps(output, indent=2)


def tasks_to_csv(tasks: Dict) -> str:
    """Convert tasks dict to CSV format."""
    lines = ["Assignee,Task,Assigned By"]
    for person in sorted(tasks.keys()):
        for task, assigned_by in tasks[person]:
            assigned_by_str = assigned_by if assigned_by else "Self-assigned"
            # Escape quotes in task
            task_escaped = task.replace('"', '""')
            lines.append(f'"{person}","{task_escaped}","{assigned_by_str}"')
    return "\n".join(lines)


def save_output(content: str, output_file: str = None):
    """Save output to file if specified."""
    if output_file:
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"Output saved to: {output_file}")
        except Exception as e:
            logger.error(f"Failed to save output: {e}")
            raise


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Transcribe meeting recordings and extract action items",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py meeting.mp4
  python main.py meeting.mp4 --output json
  python main.py meeting.mp4 --output csv --outfile tasks.csv
  python main.py meeting.mp4 --transcript-only  # Only transcribe, don't extract
        """
    )
    
    parser.add_argument(
        "input_file",
        help="Audio/video file or transcript file to process"
    )
    
    parser.add_argument(
        "--output", "-o",
        choices=["text", "json", "csv"],
        default="text",
        help="Output format (default: text)"
    )
    
    parser.add_argument(
        "--outfile", "-f",
        help="Save output to file (optional, prints to console if not specified)"
    )
    
    parser.add_argument(
        "--transcript-only", "-t",
        action="store_true",
        help="Only transcribe, don't extract tasks"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose logging output"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        input_path = Path(args.input_file)
        
        # Determine if input is audio/video or transcript
        audio_extensions = {".mp4", ".mp3", ".wav", ".mpeg", ".flac", ".webm", ".m4a"}
        transcript_extensions = {".txt", ".json"}
        
        is_audio = input_path.suffix.lower() in audio_extensions
        is_transcript = input_path.suffix.lower() in transcript_extensions
        
        if not is_audio and not is_transcript:
            logger.error(f"Unsupported file type: {input_path.suffix}")
            logger.info(f"Supported audio: {', '.join(audio_extensions)}")
            logger.info(f"Supported transcripts: {', '.join(transcript_extensions)}")
            return 1
        
        # Transcribe if audio file
        if is_audio:
            logger.info(f"Processing audio file: {args.input_file}")
            transcript_text = transcribe_audio(args.input_file)
            
            if args.transcript_only:
                print(transcript_text)
                return 0
        else:
            # Load transcript from file
            logger.info(f"Processing transcript file: {args.input_file}")
            with open(args.input_file, "r", encoding="utf-8") as f:
                transcript_text = f.read()
        
        # Extract tasks
        logger.info("Extracting action items...")
        tasks = extract_tasks_with_assignees(transcript_text=transcript_text)
        
        # Format output
        if args.output == "json":
            output_content = tasks_to_json(tasks)
        elif args.output == "csv":
            output_content = tasks_to_csv(tasks)
        else:  # text
            output_content = format_readable(tasks)
        
        # Output result
        print(output_content)
        
        # Save to file if specified
        if args.outfile:
            save_output(output_content, args.outfile)
        
        logger.info("Processing complete")
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        return 1
    except ValueError as e:
        logger.error(f"Invalid input: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
