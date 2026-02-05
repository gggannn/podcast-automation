#!/usr/bin/env python3
"""
Xiaoyuzhou Podcast Skill - Complete Pipeline

Combines download, transcription, and preparation for AI summarization.
Usage: python podcast_skill.py <xiaoyuzhou_url>
"""

import os
import sys
import argparse
from pathlib import Path

from xiaoyuzhou_processor import XiaoyuzhouDownloader
from transcribe import transcribe_audio


class PodcastSkill:
    """Complete podcast processing pipeline."""

    def __init__(self, url: str, output_dir: str = "output"):
        self.url = url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.downloads_dir = self.output_dir / "audio"
        self.transcripts_dir = self.output_dir / "transcripts"
        self.downloads_dir.mkdir(exist_ok=True)
        self.transcripts_dir.mkdir(exist_ok=True)

    def run(self, model_size: str = "base") -> dict:
        """
        Run the complete pipeline.

        Returns:
            dict: Contains paths to downloaded audio, transcript, and metadata
        """
        print("="*60)
        print("Xiaoyuzhou Podcast Skill - Starting Pipeline")
        print("="*60)

        # Step 1: Download audio
        print("\n[Step 1/2] Downloading audio...")
        downloader = XiaoyuzhouDownloader(self.url, str(self.downloads_dir))
        audio_path, info = downloader.process()

        # Step 2: Transcribe
        print("\n[Step 2/2] Transcribing audio...")
        transcript_name = f"{info['episode_id']}_{info['title']}.txt"
        transcript_path = self.transcripts_dir / transcript_name

        transcribe_audio(
            audio_path,
            transcript_path,
            model_size=model_size,
            language="zh",
            compute_type="int8"
        )

        # Summary
        print("\n" + "="*60)
        print("Pipeline Complete!")
        print("="*60)
        print(f"\nTitle: {info['original_title']}")
        print(f"Audio: {audio_path}")
        print(f"Transcript: {transcript_path}")
        print("\nNext step: Run AI summarization on the transcript.")

        return {
            'audio_path': str(audio_path),
            'transcript_path': str(transcript_path),
            'title': info['original_title'],
            'episode_id': info['episode_id']
        }


def main():
    parser = argparse.ArgumentParser(
        description='Xiaoyuzhou Podcast Skill: Download + Transcribe + Summarize'
    )
    parser.add_argument('url', help='Xiaoyuzhou episode URL')
    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory (default: output/)'
    )
    parser.add_argument(
        '-m', '--model',
        default='base',
        choices=['tiny', 'base', 'small', 'medium', 'large-v2', 'large-v3'],
        help='Whisper model size (default: base)'
    )

    args = parser.parse_args()

    try:
        skill = PodcastSkill(args.url, args.output)
        result = skill.run(model_size=args.model)
        return 0

    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        return 130
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
