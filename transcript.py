import os
import logging
from pathlib import Path
from openai import OpenAI, APIError, APIConnectionError
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()

def transcribe_audio(file_path: str) -> str:
    """
    Transcribe audio/video file using OpenAI Whisper API.
    
    Args:
        file_path: Path to audio/video file
        
    Returns:
        Transcribed text
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If API key not found
        APIError: If OpenAI API call fails
    """
    # Validate file exists
    if not Path(file_path).exists():
        logger.error(f"File not found: {file_path}")
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    
    # Check file size (25MB limit)
    file_size_mb = Path(file_path).stat().st_size / (1024 * 1024)
    if file_size_mb > 25:
        logger.error(f"File too large: {file_size_mb:.1f}MB (max 25MB)")
        raise ValueError(f"File exceeds 25MB limit: {file_size_mb:.1f}MB")
    
    logger.info(f"Transcribing audio file: {file_path} ({file_size_mb:.1f}MB)")
    
    # Get API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY not found in environment")
        raise ValueError("OPENAI_API_KEY environment variable not set. Create .env file with your API key.")
    
    # Transcribe
    try:
        client = OpenAI(api_key=api_key)
        
        with open(file_path, "rb") as audio_file:
            logger.info("Sending request to OpenAI Whisper API...")
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )
        
        logger.info("Transcription successful")
        return transcript.text
        
    except APIConnectionError as e:
        logger.error(f"Connection error: {e}")
        raise
    except APIError as e:
        logger.error(f"OpenAI API error: {e}")
        raise


if __name__ == "__main__":
    try:
        text = transcribe_audio("meeting.mp4")
        print(text)
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        exit(1)