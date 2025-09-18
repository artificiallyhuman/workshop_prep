#!/usr/bin/env python3
"""
Workshop Preparation Script
Processes audio recordings and text documents to generate workshop themes and discussion points
"""

import os
import json
import glob
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib

import openai
from tqdm import tqdm
import argparse

class WorkshopPrep:
    def __init__(self, input_dir: str = ".", output_dir: str = "output"):
        """Initialize the Workshop Prep system."""
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.done_dir = self.input_dir / "done"
        
        # Create necessary directories
        self.output_dir.mkdir(exist_ok=True)
        self.done_dir.mkdir(exist_ok=True)
        
        # File paths
        self.consolidated_file = self.output_dir / "consolidated_transcript.txt"
        self.summary_file = self.output_dir / "workshop_summary.txt"
        self.metadata_file = self.output_dir / ".metadata.json"
        
        # Load existing metadata if available
        self.metadata = self.load_metadata()
        
        # Initialize OpenAI API key
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
    def load_metadata(self) -> Dict:
        """Load metadata about previously processed files."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {"processed_files": {}, "last_updated": None}
    
    def save_metadata(self):
        """Save metadata about processed files."""
        self.metadata["last_updated"] = datetime.now().isoformat()
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def get_file_hash(self, filepath: Path) -> str:
        """Generate hash of file content for tracking changes."""
        with open(filepath, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def get_audio_files(self) -> List[Path]:
        """Get list of MP3 and M4A files to process."""
        audio_files = []
        for pattern in ['*.mp3', '*.MP3', '*.m4a', '*.M4A']:
            audio_files.extend(self.input_dir.glob(pattern))
        
        # Filter out already processed files
        unprocessed = []
        for file in audio_files:
            file_hash = self.get_file_hash(file)
            if file.name not in self.metadata["processed_files"] or \
               self.metadata["processed_files"][file.name] != file_hash:
                unprocessed.append(file)
        
        return unprocessed
    
    def get_text_files(self) -> List[Path]:
        """Get list of text files to process."""
        text_files = []
        for pattern in ['*.txt', '*.TXT']:
            text_files.extend(self.input_dir.glob(pattern))
        
        # Exclude our output files if they're in the same directory
        text_files = [f for f in text_files if f.parent != self.output_dir]
        return text_files
    
    def transcribe_audio(self, audio_file: Path) -> str:
        """Transcribe an audio file using OpenAI Whisper."""
        print(f"  Transcribing: {audio_file.name}")
        
        try:
            with open(audio_file, 'rb') as f:
                from openai import OpenAI
                client = OpenAI(api_key=openai.api_key)
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f,
                    response_format="text"
                )
            return transcript
        except Exception as e:
            print(f"  Error transcribing {audio_file.name}: {e}")
            return ""
    
    def process_audio_files(self) -> List[str]:
        """Process all audio files and return transcripts."""
        audio_files = self.get_audio_files()
        
        if not audio_files:
            print("No new audio files to process.")
            return []
        
        print(f"\nProcessing {len(audio_files)} audio file(s)...")
        transcripts = []
        
        for audio_file in tqdm(audio_files, desc="Transcribing audio"):
            transcript = self.transcribe_audio(audio_file)
            
            if transcript:
                transcripts.append(f"=== Transcript from {audio_file.name} ===\n{transcript}\n")
                
                # Move to done folder
                dest = self.done_dir / audio_file.name
                shutil.move(str(audio_file), str(dest))
                
                # Update metadata
                file_hash = self.get_file_hash(dest)
                self.metadata["processed_files"][audio_file.name] = file_hash
                
                print(f"  Moved to done folder: {audio_file.name}")
        
        return transcripts
    
    def process_text_files(self) -> List[str]:
        """Read all text files and return their contents."""
        text_files = self.get_text_files()
        
        if not text_files:
            print("No text files found.")
            return []
        
        print(f"\nReading {len(text_files)} text file(s)...")
        texts = []
        
        for text_file in text_files:
            try:
                with open(text_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    texts.append(f"=== Content from {text_file.name} ===\n{content}\n")
                    print(f"  Read: {text_file.name}")
            except Exception as e:
                print(f"  Error reading {text_file.name}: {e}")
        
        return texts
    
    def consolidate_content(self, new_transcripts: List[str], text_contents: List[str]) -> str:
        """Consolidate all content into a single document."""
        print("\nConsolidating content...")
        
        # Read existing consolidated content if it exists
        existing_content = ""
        if self.consolidated_file.exists():
            with open(self.consolidated_file, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
        # Combine all content
        all_content = []
        
        if existing_content:
            all_content.append("=== EXISTING CONTENT ===\n" + existing_content)
        
        if new_transcripts:
            all_content.append("\n=== NEW AUDIO TRANSCRIPTS ===\n" + "\n".join(new_transcripts))
        
        if text_contents:
            all_content.append("\n=== TEXT DOCUMENTS ===\n" + "\n".join(text_contents))
        
        consolidated = "\n".join(all_content)
        
        # Save consolidated content
        with open(self.consolidated_file, 'w', encoding='utf-8') as f:
            f.write(consolidated)
        
        print(f"  Saved consolidated transcript to: {self.consolidated_file}")
        return consolidated
    
    def analyze_themes(self, content: str) -> Dict[str, Any]:
        """Analyze content to identify themes and discussion points."""
        print("\nAnalyzing themes and generating summary...")
        
        prompt = """Analyze the following workshop input from multiple participants and provide:

1. Identify 4-6 top-level themes from the content
2. For each theme, provide:
   - Points of Agreement: Where there's consensus among participants
   - Points of Difference: Where views vary
   - Discussion Questions: 2-3 questions the group should discuss

Format your response as JSON with this structure:
{
  "themes": [
    {
      "name": "Theme Name",
      "description": "Brief description of the theme",
      "points_of_agreement": ["point 1", "point 2"],
      "points_of_difference": ["point 1", "point 2"],
      "discussion_questions": ["question 1", "question 2"]
    }
  ],
  "overall_summary": "Brief overall summary of all inputs"
}

Content to analyze:
"""
        
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai.api_key)
            response = client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are an expert facilitator analyzing workshop inputs to identify themes and discussion points."},
                    {"role": "user", "content": prompt + content[:50000]}  # Limit content length
                ],
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"  Error analyzing themes: {e}")
            return {"themes": [], "overall_summary": "Analysis failed"}
    
    def generate_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate a formatted summary document."""
        print("\nGenerating summary document...")
        
        summary_parts = []
        summary_parts.append("=" * 80)
        summary_parts.append("WORKSHOP PREPARATION SUMMARY")
        summary_parts.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary_parts.append("=" * 80)
        summary_parts.append("")
        
        # Overall summary
        summary_parts.append("OVERALL SUMMARY")
        summary_parts.append("-" * 40)
        summary_parts.append(analysis.get("overall_summary", "No summary available"))
        summary_parts.append("")
        
        # Themes
        summary_parts.append("KEY THEMES IDENTIFIED")
        summary_parts.append("=" * 80)
        summary_parts.append("")
        
        for i, theme in enumerate(analysis.get("themes", []), 1):
            summary_parts.append(f"{i}. {theme['name']}")
            summary_parts.append("-" * 40)
            summary_parts.append(f"Description: {theme.get('description', '')}")
            summary_parts.append("")
            
            summary_parts.append("Points of Agreement:")
            for point in theme.get("points_of_agreement", []):
                summary_parts.append(f"  • {point}")
            summary_parts.append("")
            
            summary_parts.append("Points of Difference:")
            for point in theme.get("points_of_difference", []):
                summary_parts.append(f"  • {point}")
            summary_parts.append("")
            
            summary_parts.append("Discussion Questions:")
            for question in theme.get("discussion_questions", []):
                summary_parts.append(f"  • {question}")
            summary_parts.append("")
            summary_parts.append("")
        
        return "\n".join(summary_parts)
    
    def run(self):
        """Main execution method."""
        print("=" * 80)
        print("WORKSHOP PREPARATION SCRIPT")
        print("=" * 80)
        
        # Check for API key
        if not os.getenv("OPENAI_API_KEY"):
            print("\nError: OPENAI_API_KEY not found in environment variables.")
            print("Please set your API key in a .env file or as an environment variable.")
            return
        
        # Process audio files
        new_transcripts = self.process_audio_files()
        
        # Process text files
        text_contents = self.process_text_files()
        
        # Check if there's anything to process
        if not new_transcripts and not text_contents and self.consolidated_file.exists():
            print("\nNo new content to process. Using existing consolidated transcript.")
            with open(self.consolidated_file, 'r', encoding='utf-8') as f:
                consolidated_content = f.read()
        elif not new_transcripts and not text_contents:
            print("\nNo input files found. Please add MP3 or TXT files to the current directory.")
            return
        else:
            # Consolidate all content
            consolidated_content = self.consolidate_content(new_transcripts, text_contents)
        
        # Analyze themes
        analysis = self.analyze_themes(consolidated_content)
        
        # Generate and save summary
        summary = self.generate_summary(analysis)
        with open(self.summary_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        # Save metadata
        self.save_metadata()
        
        print("\n" + "=" * 80)
        print("PROCESSING COMPLETE!")
        print("=" * 80)
        print(f"Consolidated transcript: {self.consolidated_file}")
        print(f"Workshop summary: {self.summary_file}")
        print(f"Processed audio files moved to: {self.done_dir}")
        print("\nSummary preview:")
        print("-" * 40)
        print(summary[:500] + "...")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Workshop Preparation Script")
    parser.add_argument(
        "--input-dir",
        default="inputs",
        help="Directory containing input files (default: inputs)"
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory for output files (default: ./output)"
    )
    
    args = parser.parse_args()
    
    # Run the workshop prep
    prep = WorkshopPrep(args.input_dir, args.output_dir)
    prep.run()


if __name__ == "__main__":
    main()