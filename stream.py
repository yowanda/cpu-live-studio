#!/usr/bin/env python3
"""CPU-only live streaming relay: encode with x264 (no GPU) and push RTMP.

Backup route for TikTok LIVE without a GPU: TikTok LIVE Studio requires an
NVIDIA GTX 10-series (or AMD Radeon) GPU, but TikTok also grants PC live
access with a per-broadcast server URL + stream key (LIVE Producer). Any
RTMP encoder can push to that ingest, and x264 on CPU is enough for a
720x1280 vertical stream. This script is that encoder, with auto-restart.

Secrets: RTMP_URL and STREAM_KEY come from environment variables only.
They are never printed (masked in logs) and must never be committed.
"""
import argparse
import os
import subprocess
import sys
import time


def mask(text: str, secret: str) -> str:
    return text.replace(secret, "***") if secret else text


def build_cmd(args, output: str) -> list:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "info"]
    if args.source == "test":
        cmd += ["-re", "-f", "lavfi", "-i",
                f"testsrc2=size={args.width}x{args.height}:rate={args.fps}"]
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
    elif args.source == "file":
        if not args.input:
            sys.exit("--input wajib untuk --source file")
        cmd += ["-re", "-stream_loop", "-1", "-i", args.input]
        if args.audio:
            cmd += ["-stream_loop", "-1", "-i", args.audio,
                    "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    else:
        sys.exit(f"source tidak dikenal: {args.source}")
    cmd += [
        "-vf", f"scale={args.width}:{args.height}:force_original_aspect_ratio=decrease,"
               f"pad={args.width}:{args.height}:(ow-iw)/2:(oh-ih)/2,fps={args.fps}",
        "-c:v", "libx264", "-preset", args.preset, "-tune", "zerolatency",
        "-b:v", f"{args.bitrate}k", "-maxrate", f"{args.bitrate}k",
        "-bufsize", f"{args.bitrate * 2}k",
        "-g", str(args.fps * 2), "-keyint_min", str(args.fps * 2),
        "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
    ]
    if args.duration:
        cmd += ["-t", str(args.duration)]
    if output.endswith(".mp4"):
        cmd += ["-movflags", "+faststart", output]
    else:
        cmd += ["-f", "flv", output]
    return cmd


def main() -> int:
    p = argparse.ArgumentParser(description="Live tanpa GPU: x264 CPU -> RTMP")
    p.add_argument("--source", choices=["test", "file"], default="file")
    p.add_argument("--input", help="file video sumber (loop)")
    p.add_argument("--audio", help="file audio/musik sumber (loop, opsional)")
    p.add_argument("--width", type=int, default=720)
    p.add_argument("--height", type=int, default=1280)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--bitrate", type=int, default=2500, help="video kbps")
    p.add_argument("--preset", default="veryfast",
                   help="x264 preset: ultrafast/superfast/veryfast/faster")
    p.add_argument("--duration", type=int, default=0, help="detik, 0 = terus")
    p.add_argument("--test-out", help="encode ke file mp4 lokal, tidak push RTMP")
    p.add_argument("--no-restart", action="store_true")
    args = p.parse_args()

    if args.test_out:
        cmd = build_cmd(args, args.test_out)
        print("TEST encode ->", args.test_out)
        return subprocess.call(cmd)

    rtmp_url = os.environ.get("RTMP_URL", "").strip()
    stream_key = os.environ.get("STREAM_KEY", "").strip()
    if not rtmp_url or not stream_key:
        sys.exit("RTMP_URL dan STREAM_KEY wajib diisi lewat environment. "
                 "Ambil dari LIVE Producer (livecenter.tiktok.com/producer), "
                 "satu key per sesi live, buat <1 jam sebelum live.")
    target = rtmp_url.rstrip("/") + "/" + stream_key

    attempt = 0
    while True:
        attempt += 1
        cmd = build_cmd(args, target)
        print(f"[live] mulai attempt {attempt}: {args.width}x{args.height} "
              f"{args.fps}fps {args.bitrate}kbps preset={args.preset} "
              f"-> {mask(target, stream_key)}", flush=True)
        started = time.time()
        proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True)
        try:
            for line in proc.stderr:
                line = mask(line.rstrip(), stream_key)
                if any(k in line for k in ("frame=", "error", "Error", "failed")):
                    print(line, flush=True)
            proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
            print("[live] berhenti atas perintah user")
            return 0
        ran = time.time() - started
        print(f"[live] ffmpeg keluar rc={proc.returncode} setelah {ran:.0f}s")
        if args.no_restart or args.duration:
            return proc.returncode
        wait = 5 if ran > 60 else min(60, 5 * attempt)
        print(f"[live] restart dalam {wait}s (Ctrl+C untuk berhenti)")
        time.sleep(wait)


if __name__ == "__main__":
    raise SystemExit(main())
