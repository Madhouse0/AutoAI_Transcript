# AutoAI Transcript Task Extractor

Automatically extract action items from meeting recordings. Transcribes audio/video using OpenAI's Whisper API, then intelligently parses the transcript to identify tasks and their assignees.

## Features

- 🎙️ Transcribe audio/video files (MP4, MP3, WAV, etc.) - *requires OpenAI API key*
- 🎯 Extract action items with speaker attribution
- 👥 Identify task assignments and delegations
- 📤 Multiple output formats (text, JSON, CSV)
- 🔍 Human-readable task organization
- ⚠️ Robust error handling and logging

### What You Can Do Without an API Key
- Extract action items from existing transcripts (text files)
- Analyze meeting notes and parse task assignments
- Export results in multiple formats

### What Requires OpenAI API Key
- Transcribe audio/video files using Whisper API
- Requires a valid OpenAI account with API credits

## Setup

### Prerequisites
- Python 3.8+
- OpenAI API key (get one at https://platform.openai.com/api-keys)

### Installation

1. Clone the repository
```bash
git clone <repo-url>
cd AutoAITranscript
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Create `.env` file with your API key
```bash
cp .env.example .env
# Then edit .env and add your actual OpenAI API key
```

Get your API key from: https://platform.openai.com/api-keys

⚠️ **Important:** Never commit `.env` to version control. It contains your API key.

## Usage

### Command Line

Extract tasks from a meeting recording:
```bash
python main.py meeting.mp4
```

Save output as JSON:
```bash
python main.py meeting.mp4 --output json
```

Save output as CSV:
```bash
python main.py meeting.mp4 --output csv
```

Specify output file:
```bash
python main.py meeting.mp4 --output json --outfile tasks.json
```

Get full help:
```bash
python main.py --help
```

### Python API

```python
from main import transcribe_and_extract

# Transcribe and extract in one step
tasks = transcribe_and_extract("meeting.mp4")

# Print formatted output
from extract import format_readable
print(format_readable(tasks))
```

## Examples

### Input
A meeting transcript with speakers and dialog:
```
Alice: Perfect. Sarah, can you update the presentation slides for the client meeting?
Sarah: Sure, I'll prepare the slides by tomorrow afternoon.
John: Morning! I'll finish the quarterly report by Friday.
```

### Output
```
John:
  - Finish the quarterly report by Friday and send it to the team for review.

Sarah:
  - Update the presentation slides for the client meeting (assigned by Alice)
  - Prepare the slides by tomorrow afternoon.
```

## Testing

Run the test suite:
```bash
pytest
```

Run with verbose output:
```bash
pytest -v
```

## File Structure

- `main.py` - CLI and integration layer
- `transcript.py` - Audio transcription using OpenAI API
- `extract.py` - Task extraction from transcripts
- `transcripts.txt` - Sample transcript file
- `README.md` - This file

## Supported Formats

**Audio/Video:** MP4, MP3, WAV, MPEG, FLAC, WebM, M4A (up to 25MB)

**Output:** Text, JSON, CSV

## Limitations

- Max file size: 25MB (OpenAI Whisper API limit)
- Regex-based extraction works best with clear task language
- Speaker names must appear consistently in transcript
- No support for overlapping speech analysis

## Future Enhancements

- [ ] Support for other transcription services (Whisper, AssemblyAI)
- [ ] ML-based task extraction
- [ ] Speaker diarization
- [ ] Integration with task managers (Jira, Notion)
- [ ] Web UI dashboard
- [ ] Confidence scores for extracted tasks

## License

MIT

## Support

For issues or questions, please open a GitHub issue.
