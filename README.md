# Workshop Preparation Script

A Python script that processes audio recordings and text documents to generate workshop themes and discussion points using OpenAI's Whisper and GPT models.

## Features

- **Audio Transcription**: Converts MP3/M4A audio recordings to text using OpenAI's Whisper API
- **Text Consolidation**: Combines audio transcripts with existing text documents
- **Theme Analysis**: Identifies 4-6 key themes using GPT-5
- **Consensus & Divergence**: Highlights points of agreement and difference
- **Discussion Questions**: Generates relevant questions for workshop discussions
- **Progress Tracking**: Shows real-time progress during processing
- **File Management**: Automatically moves processed audio files to a "done" folder
- **Incremental Updates**: Processes only new files and updates existing summaries

## Prerequisites

- Python 3.8 or higher
- OpenAI API key with access to Whisper and GPT-5

## Installation

1. Clone or download this repository:
```bash
git clone <repository-url>
cd input_analyzer
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Set up your OpenAI API key as an environment variable:
```bash
export OPENAI_API_KEY=your-api-key-here
```

## Usage

### Basic Usage

Place your audio files (MP3/M4A) and text documents (.txt) in the `inputs` folder and run:

```bash
python workshop_prep.py
```

### Advanced Usage

Specify custom input and output directories:

```bash
python workshop_prep.py --input-dir /path/to/input --output-dir /path/to/output
```

### Command Line Options

- `--input-dir`: Directory containing input files (default: inputs)
- `--output-dir`: Directory for output files (default: ./output)

## File Structure

```
input_analyzer/
├── workshop_prep.py      # Main script
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── inputs/              # Input folder for source files
│   ├── *.mp3/*.m4a     # Place audio files here
│   ├── *.txt           # Place text documents here
│   └── done/           # Processed audio files (created automatically)
└── output/              # Output directory (created automatically)
    ├── consolidated_transcript.txt  # All transcripts and texts combined
    ├── workshop_summary.txt        # Final analysis and themes
    └── .metadata.json              # Tracking file for processed content
```

## Output Files

### consolidated_transcript.txt
Contains all audio transcripts and text documents in a single file, organized by source.

### workshop_summary.txt
Contains:
- Overall summary of all inputs
- 4-6 identified themes, each with:
  - Theme description
  - Points of agreement (consensus views)
  - Points of difference (varying opinions)
  - Discussion questions for the workshop

## How It Works

1. **File Discovery**: Scans for MP3, M4A and TXT files in the input directory
2. **Audio Processing**: Transcribes new MP3/M4A files using Whisper API
3. **Text Collection**: Reads all text documents
4. **Consolidation**: Combines all content into a single document
5. **Theme Analysis**: Uses GPT-5 to identify themes and patterns
6. **Summary Generation**: Creates structured output with actionable insights
7. **File Management**: Moves processed audio to "done" folder

## Incremental Processing

The script tracks processed files using a metadata file. When run again:
- Only new or modified audio files are transcribed
- Existing consolidated content is preserved
- The summary is regenerated with all available content

## API Usage

This script uses:
- **Whisper API**: For audio transcription
- **GPT-5**: For theme analysis

## Troubleshooting

### "OPENAI_API_KEY not found"
Ensure your API key is set as an environment variable:
```bash
export OPENAI_API_KEY=your-api-key-here
```

### "Error transcribing file"
- Check that the file is a valid MP3 or M4A
- Ensure your API key has access to Whisper
- Check your OpenAI account has sufficient credits

### "Error analyzing themes"
- Ensure your API key has access to GPT-5
- Check that the consolidated content isn't corrupted
- Verify your OpenAI account status

## Privacy and Security

- API keys should be set as environment variables
- Audio files are processed through OpenAI's secure API
- Processed files remain local on your machine

## License

MIT License - feel free to use and modify for your needs.