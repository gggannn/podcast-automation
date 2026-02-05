#!/usr/bin/env python3
"""
Xiaoyuzhou Podcast Processor

A tool to download and transcribe podcasts from Xiaoyuzhou (小宇宙) platform.
Usage: python xiaoyuzhou_processor.py <xiaoyuzhou_url>
"""

import os
import sys
import re
import time
import argparse
from pathlib import Path
from urllib.parse import urlparse, unquote

import requests
from bs4 import BeautifulSoup


class XiaoyuzhouDownloader:
    """Download audio from Xiaoyuzhou sharing links."""

    def __init__(self, url: str, output_dir: str = "downloads"):
        self.url = url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

    def extract_audio_info(self) -> dict:
        """
        Extract audio URL and metadata from Xiaoyuzhou page.

        Returns:
            dict: Contains 'audio_url', 'title', and 'episode_id'
        """
        print(f"Fetching page: {self.url}")

        try:
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to fetch page: {e}")

        soup = BeautifulSoup(response.text, 'lxml')

        # Try multiple methods to find the audio URL
        audio_url = None

        # Method 1: Look for og:audio meta tag
        audio_meta = soup.find('meta', property='og:audio')
        if audio_meta and audio_meta.get('content'):
            audio_url = audio_meta['content']
            print(f"Found audio URL via og:audio meta tag")

        # Method 2: Look for audio tags in the page
        if not audio_url:
            audio_tag = soup.find('audio')
            if audio_tag and audio_tag.get('src'):
                audio_url = audio_tag['src']
                print(f"Found audio URL via audio tag")

        # Method 3: Search for JSON-LD structured data
        if not audio_url:
            scripts = soup.find_all('script', type='application/ld+json')
            for script in scripts:
                import json
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and 'audio' in data:
                        audio_url = data['audio']
                        break
                    elif isinstance(data, list):
                        for item in data:
                            if 'audio' in item:
                                audio_url = item['audio']
                                break
                except (json.JSONDecodeError, KeyError):
                    continue

        if not audio_url:
            raise RuntimeError("Could not find audio URL in the page. "
                             "The link format might have changed or the page is inaccessible.")

        # Extract title
        title_meta = soup.find('meta', property='og:title')
        title = title_meta['content'] if title_meta else "xiaoyuzhou_podcast"

        # Clean title for filename
        title_clean = re.sub(r'[<>:"/\\|?*]', '_', title)
        title_clean = title_clean.replace(' ', '_')[:50]  # Limit length

        # Extract episode ID from URL for unique identifier
        episode_match = re.search(r'/episode/([^/?]+)', self.url)
        episode_id = episode_match.group(1) if episode_match else str(int(time.time()))

        return {
            'audio_url': audio_url,
            'title': title_clean,
            'episode_id': episode_id,
            'original_title': title
        }

    def download_audio(self, audio_url: str, filename: str) -> Path:
        """Download audio file with progress indicator."""
        output_path = self.output_dir / filename

        print(f"Downloading audio to: {output_path}")

        try:
            response = self.session.get(audio_url, stream=True, timeout=60)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            block_size = 8192
            downloaded = 0

            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=block_size):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"\rProgress: {progress:.1f}%", end='', flush=True)

            print(f"\nDownload complete: {output_path}")
            return output_path

        except requests.RequestException as e:
            # Clean up partial file
            if output_path.exists():
                output_path.unlink()
            raise RuntimeError(f"Failed to download audio: {e}")

    def process(self) -> tuple[Path, dict]:
        """
        Full download process.

        Returns:
            tuple: (audio_file_path, metadata)
        """
        info = self.extract_audio_info()
        filename = f"{info['episode_id']}_{info['title']}.mp3"
        audio_path = self.download_audio(info['audio_url'], filename)

        return audio_path, info


def main():
    parser = argparse.ArgumentParser(
        description='Download and process Xiaoyuzhou podcasts'
    )
    parser.add_argument('url', help='Xiaoyuzhou episode URL')
    parser.add_argument(
        '-o', '--output',
        default='downloads',
        help='Output directory for downloaded files (default: downloads)'
    )

    args = parser.parse_args()

    if not args.url:
        parser.print_help()
        sys.exit(1)

    try:
        downloader = XiaoyuzhouDownloader(args.url, args.output)
        audio_path, info = downloader.process()

        print("\n" + "="*50)
        print("Download Summary:")
        print(f"  Title: {info['original_title']}")
        print(f"  File: {audio_path}")
        print("="*50)

        return audio_path, info

    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
