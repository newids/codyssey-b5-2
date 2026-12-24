"""index.html을 프레임 단위로 찍어 mini-git-guide.mp4로 만든다. playwright(chromium)와 ffmpeg가 필요하다.

    python3 demo/video/render_film.py                  # 전체 녹화
    python3 demo/video/render_film.py --stills 3 12.5  # 지정한 시각만 PNG로 저장
"""

from __future__ import annotations

import argparse
import math
import os
import pathlib
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
OUTPUT = HERE / "mini-git-guide.mp4"
FPS = 30
WORKERS = max(1, min(6, (os.cpu_count() or 2) - 2))
SIZE = {"width": 1920, "height": 1080}


def shoot(times: list[float], paths: list[str]) -> float:
    """시각마다 한 장씩 찍고 영상 전체 길이를 돌려준다."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=SIZE)
        errors: list[str] = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((HERE / "index.html").as_uri() + "#capture", wait_until="networkidle")
        if errors:
            raise RuntimeError(errors[0])
        # 화면에 처음 나올 글자의 글꼴까지 미리 받아 둔다.
        page.evaluate("""async () => {
          for (let t = 0; t < film.TOTAL; t += 0.5) { film.show(t); document.body.offsetWidth; await document.fonts.ready }
        }""")
        page.wait_for_load_state("networkidle")
        for time, path in zip(times, paths):
            page.evaluate("t => film.show(t)", time)
            page.screenshot(path=path, **({"type": "jpeg", "quality": 96} if path.endswith("jpg") else {}))
        total = page.evaluate("film.TOTAL")
        browser.close()
        if errors:
            raise RuntimeError(errors[0])
        return total


def record() -> None:
    total = shoot([], [])
    frames = math.floor(total * FPS)
    with tempfile.TemporaryDirectory() as folder:
        jobs = [range(start, frames, WORKERS) for start in range(WORKERS)]
        with ProcessPoolExecutor(WORKERS) as pool:
            done = [pool.submit(shoot, [i / FPS for i in job], [f"{folder}/{i:05d}.jpg" for i in job]) for job in jobs]
            for job in done:
                job.result()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{folder}/%05d.jpg",
                        "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(OUTPUT)], check=True)
    print(f"{OUTPUT} ({total:.1f}s, {OUTPUT.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stills", type=float, nargs="+", help="PNG로 저장할 시각(초)")
    parser.add_argument("--out", default=tempfile.gettempdir(), help="PNG를 저장할 폴더")
    args = parser.parse_args()
    if args.stills:
        shoot(args.stills, [os.path.join(args.out, f"film_{time:07.2f}.png") for time in args.stills])
        return
    record()


if __name__ == "__main__":
    main()
