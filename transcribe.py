#!/usr/bin/env python3
"""
Audio Transcription Module using Faster-Whisper

Transcribes audio files using faster-whisper with optimized settings.
Usage: python transcribe.py <audio_file>
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import timedelta


def format_timestamp(seconds: float) -> str:
    """Format seconds to HH:MM:SS format."""
    return str(timedelta(seconds=int(seconds)))


def transcribe_audio(
    audio_path: str | Path,
    output_path: str | Path = None,
    model_size: str = "base",
    language: str = "zh",
    compute_type: str = "int8"
) -> Path:
    """
    Transcribe audio file using faster-whisper.

    Args:
        audio_path: Path to input audio file
        output_path: Path to output transcript file (optional)
        model_size: Whisper model size (tiny, base, small, medium, large-v2, large-v3)
        language: Language code ('zh' for Chinese, 'en' for English, etc.)
        compute_type: Computation type (float16, int8, int8_float16)

    Returns:
        Path: Path to the transcript file
    """
    from faster_whisper import WhisperModel

    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Default output path
    if output_path is None:
        output_path = audio_path.with_suffix('.txt')
    else:
        output_path = Path(output_path)

    print(f"Loading model: {model_size}")
    print(f"Compute type: {compute_type}")
    print(f"Language: {language}")

    # Initialize model with optimized settings
    model = WhisperModel(
        model_size,
        device="cpu",
        compute_type=compute_type,
        num_workers=4,
        download_root=None  # Use default cache directory
    )

    print(f"\nTranscribing: {audio_path.name}")
    print("This may take a while...")

    # Transcribe with segmentation for better accuracy
    segments, info = model.transcribe(
        str(audio_path),
        language=language,
        beam_size=5,
        vad_filter=True,  # Enable voice activity detection
        vad_parameters={
            "min_silence_duration_ms": 500,
            "speech_pad_ms": 300
        },
        word_timestamps=True
    )

    print(f"\nDetected language: {info.language} (probability: {info.language_probability:.2f})")

    # Write transcript with timestamps
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"# Transcript: {audio_path.stem}\n")
        f.write(f"# Language: {info.language}\n")
        f.write(f"# Duration: {format_timestamp(info.duration)}\n")
        f.write("# " + "="*50 + "\n\n")

        for segment in segments:
            start_time = format_timestamp(segment.start)
            end_time = format_timestamp(segment.end)
            text = segment.text.strip()

            f.write(f"[{start_time} - {end_time}] {text}\n")

            # Progress indicator
            print(f"\rProcessed: {format_timestamp(segment.end)}", end='', flush=True)

    print(f"\n\nTranscript saved to: {output_path}")

    return output_path


def main():
    parser = argparse.ArgumentParser(
        description='Transcribe audio files using faster-whisper'
    )
    parser.add_argument('audio', help='Path to audio file (mp3, wav, m4a, etc.)')
    parser.add_argument(
        '-o', '--output',
        help='Output transcript file path (default: audio_file.txt)'
    )
    parser.add_argument(
        '-m', '--model',
        default='base',
        choices=['tiny', 'base', 'small', 'medium', 'large-v2', 'large-v3'],
        help='Whisper model size (default: base)'
    )
    parser.add_argument(
        '-l', '--language',
        default='zh',
        help='Language code (default: zh for Chinese)'
    )
    parser.add_argument(
        '--compute-type',
        default='int8',
        choices=['float16', 'int8', 'int8_float16'],
        help='Computation type (default: int8 for efficiency)'
    )

    args = parser.parse_args()

    try:
        transcribe_audio(
            args.audio,
            args.output,
            args.model,
            args.language,
            args.compute_type
        )
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
