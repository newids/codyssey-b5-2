"""stage.html을 evaluation.mp4로 녹화한다. 녹화 코드는 demo/video/render_film.py의 것을 쓴다.
playwright(chromium), numpy, supertonic, ffmpeg가 필요하다.

    python3 demo/evaluation/render_evaluation.py                  # 전체 녹화
    python3 demo/evaluation/render_evaluation.py --stills 3 12.5  # 지정한 시각만 PNG로 저장
    python3 demo/evaluation/render_evaluation.py --sound          # 화면은 두고 소리만 다시 입히기
    python3 demo/evaluation/render_evaluation.py --voice          # 대본을 고친 뒤 음성 길이(timing.json)를 다시 재기
"""

from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "video")]

import render_film  # noqa: E402


def write_timing() -> None:
    import soundtrack

    clips = soundtrack.measure()
    rows = ",\n".join("  " + json.dumps(clip, ensure_ascii=False) for clip in clips)
    (HERE / "timing.json").write_text(f"[\n{rows}\n]\n", encoding="utf-8")
    print(f"음성 {len(clips)}개, {sum(clip['seconds'] for clip in clips):.1f}초. build_evaluation.py를 이어서 실행하세요.")


def build_sound(info: dict, track: pathlib.Path) -> None:
    import soundtrack

    soundtrack.build(info, track)


if __name__ == "__main__":
    if sys.argv[1:] == ["--voice"]:
        write_timing()
    else:
        render_film.main(HERE / "stage.html", HERE / "evaluation.mp4", build_sound, __doc__)
