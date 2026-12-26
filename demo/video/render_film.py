"""index.html을 프레임 단위로 찍고 소리를 입혀 walkthrough.mp4로 만든다.
playwright(chromium), numpy, supertonic, ffmpeg가 필요하다.

    python3 demo/video/render_film.py                  # 전체 녹화
    python3 demo/video/render_film.py --stills 3 12.5  # 지정한 시각만 PNG로 저장
    python3 demo/video/render_film.py --sound         # 화면은 두고 소리만 다시 입히기
"""

from __future__ import annotations

import argparse
import math
import os
import pathlib
import shutil
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
PAGE, OUTPUT = HERE / "index.html", HERE / "walkthrough.mp4"
FPS = 30
WORKERS = max(1, min(6, (os.cpu_count() or 2) - 2))
SIZE = {"width": 1920, "height": 1080}


def shoot(times: list[float], paths: list[str], source: pathlib.Path = PAGE) -> dict:
    """시각마다 한 장씩 찍고 영상 정보(전체 길이, 장면, 효과음 시각)를 돌려준다."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=SIZE)
        errors: list[str] = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(source.as_uri() + "#capture", wait_until="networkidle")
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
        info = page.evaluate("({total: film.TOTAL, scenes: film.scenes, cues: film.cues()})")
        browser.close()
        if errors:
            raise RuntimeError(errors[0])
        return info


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def build_sound(info: dict, track: pathlib.Path) -> None:
    import sound  # 정지 화면만 찍을 때는 음성 모델이 필요 없다.

    sound.build(info, track)


def make_sound(info: dict, folder: str, build) -> str:
    track = f"{folder}/sound.wav"
    build(info, pathlib.Path(track))
    return track


def merge(picture: str, track: str, folder: str, output: pathlib.Path) -> None:
    """화면은 다시 압축하지 않고 소리를 입혀 output에 저장한다."""
    merged = f"{folder}/merged.mp4"
    ffmpeg("-i", picture, "-i", track, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-metadata", "comment=나레이션은 Supertonic 3로 만든 AI 합성 음성입니다.", "-metadata:s:a:0", "language=kor",
           "-shortest", "-movflags", "+faststart", merged)
    shutil.move(merged, output)
    print(f"{output} ({output.stat().st_size:,} bytes)")


def record(source: pathlib.Path, output: pathlib.Path, build) -> None:
    info = shoot([], [], source)
    frames = math.floor(info["total"] * FPS)
    with tempfile.TemporaryDirectory() as folder:
        track = make_sound(info, folder, build)   # 원고가 길면 화면을 찍기 전에 바로 멈춘다.
        jobs = [range(start, frames, WORKERS) for start in range(WORKERS)]
        with ProcessPoolExecutor(WORKERS) as pool:
            done = [pool.submit(shoot, [i / FPS for i in job], [f"{folder}/{i:05d}.jpg" for i in job], source) for job in jobs]
            for job in done:
                job.result()
        picture = f"{folder}/picture.mp4"
        ffmpeg("-framerate", str(FPS), "-i", f"{folder}/%05d.jpg",
               "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", picture)
        merge(picture, track, folder, output)


def main(source: pathlib.Path = PAGE, output: pathlib.Path = OUTPUT, build=build_sound, about: str = __doc__) -> None:
    """다른 영상도 화면(source), 저장할 파일(output), 소리 만드는 함수(build)를 넘겨 같은 방법으로 녹화한다."""
    parser = argparse.ArgumentParser(description=about, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stills", type=float, nargs="+", help="PNG로 저장할 시각(초)")
    parser.add_argument("--sound", action="store_true", help="이미 있는 mp4의 소리만 바꾸기")
    parser.add_argument("--out", default=tempfile.gettempdir(), help="PNG를 저장할 폴더")
    args = parser.parse_args()
    if args.stills:
        shoot(args.stills, [os.path.join(args.out, f"film_{time:07.2f}.png") for time in args.stills], source)
        return
    if args.sound:
        with tempfile.TemporaryDirectory() as folder:
            merge(str(output), make_sound(shoot([], [], source), folder, build), folder, output)
        return
    record(source, output, build)


if __name__ == "__main__":
    main()
