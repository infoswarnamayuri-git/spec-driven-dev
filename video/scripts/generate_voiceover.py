#!/usr/bin/env python3
"""Generate neural TTS voiceover clips per scene and measure exact durations via ffprobe."""

from __future__ import annotations

import asyncio
import json
import math
import subprocess
from pathlib import Path

VOICE = "en-US-AndrewMultilingualNeural"
FPS = 30
TRANSITION_FRAMES = 15  # 0.5s transition overlap between adjacent scenes

SCENES: list[dict[str, str]] = [
    {
        "id": "hook",
        "text": (
            "Asking an AI coding agent to build from a one-line prompt leads to "
            "silent assumptions, dependency drift, and untestable code."
        ),
    },
    {
        "id": "brand",
        "text": (
            "Spec-Driven Development turns rough ideas into traced, TDD-verified code "
            "across Antigravity, Claude Code, and Cursor, with human sign-off at every gate."
        ),
    },
    {
        "id": "idea",
        "text": (
            "Stage one: SDD Discover interviews you one question at a time as a PM and BA, "
            "maps your to-be user journey, and blocks progress until open questions are resolved."
        ),
    },
    {
        "id": "prd",
        "text": (
            "Stage two: SDD PRD converts only that approved idea into numbered functional "
            "and non-functional requirements, thin vertical milestones, and an optional zero-context Goldfish review."
        ),
    },
    {
        "id": "arch",
        "text": (
            "Stage three, SDD Architecture, puts you in charge of every decision across seven categories, "
            "generates a visual Mermaid system design and ERD, and locks anti-fluff standards "
            "with one-to-one CI parity."
        ),
    },
    {
        "id": "milestone",
        "text": (
            "Stage four, SDD Implement, builds one vertical milestone at a time: zero-decision plans, a strict "
            "file Write Allowlist, test-first TDD linked to requirement IDs, and fresh verification."
        ),
    },
    {
        "id": "review",
        "text": (
            "Then SDD Code Review audits the diff across two independent axes—Standards and Security "
            "separately from Spec and Architecture—so neither masks the other."
        ),
    },
    {
        "id": "cta",
        "text": (
            "Evolving to v2 preserves shipped IDs, and SDD Status always shows your next gate. "
            "Explore the docs at spec-driven-dev dot bredgetech dot com today."
        ),
    },
]


def probe_duration(audio_path: Path) -> float:
    """Return exact duration in seconds using ffprobe."""
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


async def synthesize_all(video_root: Path) -> None:
    import edge_tts

    audio_dir = video_root / "public" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = video_root / "src" / "data" / "audioManifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, dict[str, float | int | str]] = {}
    total_net_frames = 0

    for idx, scene in enumerate(SCENES):
        sid = scene["id"]
        out_mp3 = audio_dir / f"scene_{idx + 1}_{sid}.mp3"
        if not (out_mp3.exists() and out_mp3.stat().st_size > 1024):
            for attempt in range(5):
                try:
                    communicate = edge_tts.Communicate(scene["text"], VOICE, rate="+4%")
                    await communicate.save(str(out_mp3))
                    break
                except Exception as exc:
                    if attempt == 4:
                        raise
                    wait_s = 2 ** attempt
                    print(f"Retrying scene {idx + 1} ({sid}) in {wait_s}s after error: {exc}")
                    await asyncio.sleep(wait_s)
            await asyncio.sleep(0.5)

        dur_sec = probe_duration(out_mp3)
        # Add 0.8s breathing pad + extra 0.5s when transitioning into next scene so audio never clips
        pad_sec = 1.1 if idx < len(SCENES) - 1 else 1.4
        frames = math.ceil((dur_sec + pad_sec) * FPS)
        manifest[sid] = {
            "audioFile": f"audio/{out_mp3.name}",
            "audioDurationSec": round(dur_sec, 3),
            "durationInFrames": frames,
            "caption": scene["text"],
        }
        total_net_frames += frames
        if idx < len(SCENES) - 1:
            total_net_frames -= TRANSITION_FRAMES

        print(f"Scene {idx + 1} ({sid}): {dur_sec:.2f}s -> {frames} frames")

    payload = {
        "fps": FPS,
        "transitionFrames": TRANSITION_FRAMES,
        "totalFrames": total_net_frames,
        "totalSeconds": round(total_net_frames / FPS, 2),
        "scenes": manifest,
    }
    manifest_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {manifest_path} (total: {payload['totalSeconds']}s / {total_net_frames} frames)")


def main() -> None:
    video_root = Path(__file__).resolve().parents[1]
    asyncio.run(synthesize_all(video_root))


if __name__ == "__main__":
    main()
