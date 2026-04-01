import re
import logging
from pathlib import Path
from collections import defaultdict

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_tasks_with_assignees(transcript_path: str = None, transcript_text: str = None):
    """
    Extract action items from meeting transcript.
    
    Args:
        transcript_path: Path to transcript file (optional)
        transcript_text: Raw transcript text (optional)
        
    Returns:
        dict: Tasks organized by assignee
        
    Raises:
        FileNotFoundError: If transcript_path doesn't exist
        ValueError: If neither path nor text provided
    """
    
    if transcript_text is None:
        if transcript_path is None:
            raise ValueError("Either transcript_path or transcript_text must be provided")
        
        # Load from file
        if not Path(transcript_path).exists():
            logger.error(f"Transcript file not found: {transcript_path}")
            raise FileNotFoundError(f"Transcript file not found: {transcript_path}")
        
        logger.info(f"Loading transcript from: {transcript_path}")
        try:
            with open(transcript_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Failed to read transcript file: {e}")
            raise
    else:
        logger.info("Using provided transcript text")
        content = transcript_text
    
    if not content or content.strip() == "":
        logger.warning("Transcript is empty")
        return defaultdict(list)
    
    logger.info("Extracting tasks from transcript")
    
    # First pass: collect all actual speaker names
    lines = content.strip().split('\n')
    speakers = set()
    for line in lines:
        if ':' in line:
            speaker = line.split(':', 1)[0].strip()
            if speaker and len(speaker) > 1:
                speakers.add(speaker)
    
    tasks = defaultdict(list)
    
    # Second pass: extract tasks
    for line in lines:
        line = line.strip()
        if not line or ':' not in line:
            continue
        
        # Extract speaker and content
        parts = line.split(':', 1)
        speaker = parts[0].strip()
        content = parts[1].strip() if len(parts) > 1 else ""
        
        if not content:
            continue
        
        # Pattern 1: "I'll do something" (self-assignment)
        # Handle both regular apostrophe (') and curly quote (\u2019)
        if re.search(r"\bI['\u2019']?ll\b|\bI will\b|\bI need to\b", content, re.IGNORECASE):
            # Clean up the task
            task = re.sub(r"^(Morning!|Sure!?|Yes!?|Great!?)\s*", "", content, flags=re.IGNORECASE)
            # Remove "I need X. Once/Then/After..." patterns - keep only the action
            task = re.sub(r"I need\s+[^.!?]+[.!?]\s*(?:Once|Then|After)\s+[^,]*,\s*", "", task, flags=re.IGNORECASE)
            task = re.sub(r"\bI['\u2019']?ll\b|\bI will\b|\bI need to\b", "", task, flags=re.IGNORECASE).strip()
            # Clean up leading punctuation and spaces
            task = re.sub(r"^[,.:;!?\s]+", "", task)
            task = task[0].upper() + task[1:] if task else task
            tasks[speaker].append((task, None))
        
        # Pattern 2: Someone assigning a task to another person
        # Only match if assigned to a real speaker name from the transcript
        else:
            # Remove the ^ anchor to find assignments anywhere in the content
            assign_match = re.search(r"([A-Za-z]+)[\s,]+(?:can you|could you|please)?\s*(.+?)(?:[.!?]|$)", content, re.IGNORECASE)
            if assign_match:
                assigned_to = assign_match.group(1)
                # Only accept if it's a known speaker name
                if assigned_to in speakers:
                    task = assign_match.group(2).strip()
                    
                    # Clean up the task - remove leading punctuation and spaces
                    task = re.sub(r"^[,:\s]+", "", task)
                    task = re.sub(r"\?$", "", task)  # Remove trailing question mark
                    task = re.sub(r"^[,.:;!?\s]+", "", task)  # Clean up any remaining punctuation
                    task = task[0].upper() + task[1:] if task else task
                    
                    # Only add if it's a real task (not conversational)
                    if task and len(task) > 5 and not task.lower().startswith("how"):
                        tasks[assigned_to].append((task, speaker))
    
    return tasks


def format_readable(tasks):
    """Format tasks in clean readable output."""
    if not tasks:
        return "No tasks found."
    
    output = []
    for person in sorted(tasks.keys()):
        output.append(f"{person}:")
        for task, assigned_by in tasks[person]:
            if assigned_by:
                output.append(f"  - {task} (assigned by {assigned_by})")
            else:
                output.append(f"  - {task}")
        output.append("")
    
    return "\n".join(output)


if __name__ == "__main__":
    try:
        tasks = extract_tasks_with_assignees("transcripts.txt")
        print(format_readable(tasks))
    except Exception as e:
        logger.error(f"Task extraction failed: {e}")
        exit(1)