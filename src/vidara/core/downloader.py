"""
Handles the media stream download process.

This module downloads stream segments and remuxes them to mp4 via FFmpeg.
"""

import os
import re
import concurrent.futures
from urllib.parse import urljoin, urlparse
from typing import List, Optional
import requests
import ffmpeg
from ..config import get_default_headers
from ..utils import sanitize_filename
from ..exceptions import DownloadError, NetworkError
from ..interface.logger import logger

class FFmpegDownloader:
    """
    Downloads HLS segments directly and merges them into MP4 using FFmpeg.
    """
    def __init__(self, output_dir: str = "."):
        self.output_dir = output_dir

    def _fetch_m3u8(self, url: str, referer: Optional[str] = None) -> str:
        headers = get_default_headers(urlparse(url).netloc)
        if referer:
            headers["Referer"] = referer
            ref_parsed = urlparse(referer)
            headers["Origin"] = f"{ref_parsed.scheme}://{ref_parsed.netloc}"

        try:
            res = requests.get(url, headers=headers, timeout=30)
            res.raise_for_status()
            return res.text
        except requests.RequestException as e:
            raise NetworkError(f"Failed to fetch m3u8 playlist: {e}")

    def _extract_segment_urls(self, stream_url: str, referer: Optional[str] = None) -> List[str]:
        content = self._fetch_m3u8(stream_url, referer=referer)
        target_url = stream_url

        # Follow master playlist to media playlist
        if "#EXT-X-STREAM-INF" in content:
            lines = [l.strip() for l in content.splitlines() if l.strip()]
            for idx, line in enumerate(lines):
                if line.startswith("#EXT-X-STREAM-INF"):
                    for next_line in lines[idx + 1:]:
                        if not next_line.startswith("#"):
                            target_url = urljoin(stream_url, next_line)
                            content = self._fetch_m3u8(target_url, referer=referer)
                            break
                    break

        segments = []
        for line in content.splitlines():
            line_str = line.strip()
            if line_str and not line_str.startswith("#"):
                segments.append(urljoin(target_url, line_str))
        return segments

    def _download_chunk(self, url: str, headers: dict) -> bytes:
        res = requests.get(url, headers=headers, timeout=30)
        res.raise_for_status()
        return res.content

    def download_hls(self, stream_url: str, title: str, referer: Optional[str] = None) -> str:
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir, exist_ok=True)

        filename = f"{sanitize_filename(title)}.mp4"
        output_path = os.path.join(self.output_dir, filename)
        temp_ts_path = os.path.join(self.output_dir, f".{sanitize_filename(title)}_temp.ts")

        logger.info(f"Extracting segments from: {stream_url}")
        segment_urls = self._extract_segment_urls(stream_url, referer=referer)
        if not segment_urls:
            raise DownloadError("No media segments found in m3u8 playlist.")

        logger.info(f"Downloading {len(segment_urls)} segments...")
        parsed = urlparse(segment_urls[0])
        headers = get_default_headers(parsed.netloc)
        if referer:
            headers["Referer"] = referer
            ref_parsed = urlparse(referer)
            headers["Origin"] = f"{ref_parsed.scheme}://{ref_parsed.netloc}"

        # ponytail: parallel fetch chunks preserving index order, concatenate directly to .ts file
        try:
            with open(temp_ts_path, "wb") as f_out:
                with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
                    futures = [executor.submit(self._download_chunk, u, headers) for u in segment_urls]
                    for idx, future in enumerate(futures):
                        f_out.write(future.result())
                        if (idx + 1) % 20 == 0 or (idx + 1) == len(futures):
                            logger.info(f"Progress: {idx + 1}/{len(futures)} segments downloaded")

            logger.info("Remuxing TS to MP4 via FFmpeg...")
            stream = ffmpeg.input(temp_ts_path)
            stream = ffmpeg.output(stream, output_path, c='copy', loglevel='warning')
            ffmpeg.run(stream, capture_stdout=True, capture_stderr=True, overwrite_output=True)
            return os.path.abspath(output_path)
        except Exception as e:
            if isinstance(e, ffmpeg.Error):
                err_msg = e.stderr.decode('utf8', errors='ignore') if e.stderr else str(e)
                raise DownloadError(f"FFmpeg Error: {err_msg}")
            raise DownloadError(f"Download failed: {e}")
        finally:
            if os.path.exists(temp_ts_path):
                try:
                    os.remove(temp_ts_path)
                except OSError:
                    pass
