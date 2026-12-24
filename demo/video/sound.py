"""영상 소리 만들기: 나레이션(narration.json), 효과음(cues.js), 배경 음악(synth.py)을 섞는다.

나레이션은 Supertonic 3 모델이 만든 합성 음성이다. 처음 실행할 때 모델(약 400MB)을 내려받는다.
"""

from __future__ import annotations

import json
import pathlib
import wave

import numpy as np
from supertonic import TTS

from synth import RATE, add, effects, music

HERE = pathlib.Path(__file__).resolve().parent
VOICE, SPEED, STEPS = "F1", 1.05, 8
VOICE_LEVEL, MUSIC_LEVEL, EFFECT_LEVEL = 0.13, 0.42, 0.75   # 나레이션은 RMS, 나머지는 배율
MUSIC_DUCK, EFFECT_DUCK = 0.45, 0.7                          # 말하는 동안 남길 음량
GAP = 0.15                                                   # 문장 사이에 비워 둘 최소 시간(초)
MARKS = {"쌓기": "Step 1", "정렬": "Step 4", "실행": "실행", "마무리": "마무리"}


def trim(speech: np.ndarray, floor=0.01, margin=0.04) -> np.ndarray:
    """앞뒤의 무음을 잘라 원고의 시각과 첫 소리를 맞춘다."""
    loud = np.flatnonzero(np.abs(speech) > floor)
    if not len(loud):
        raise ValueError("나레이션이 비어 있습니다.")
    edge = int(margin * RATE)
    return speech[max(0, loud[0] - edge):loud[-1] + edge]


def speak(lines: list[dict]) -> list[np.ndarray]:
    tts = TTS()
    if tts.sample_rate != RATE:
        raise ValueError(f"음성의 표본화율이 {RATE}가 아닙니다: {tts.sample_rate}")
    style, clips = tts.get_voice_style(VOICE), []
    for i, line in enumerate(lines):
        np.random.seed(i)   # supertonic이 전역 난수를 쓴다. 줄마다 고정해 매번 같은 소리를 얻는다.
        speech, _ = tts.synthesize(line["text"], style, lang="ko", speed=SPEED, total_steps=STEPS)
        clip = trim(np.asarray(speech, dtype=np.float64).squeeze())
        clips.append(clip * VOICE_LEVEL / np.sqrt(np.mean(clip ** 2)))
    return clips


def place(lines: list[dict], clips: list[np.ndarray], scenes: list[dict]) -> list[float]:
    """원고의 장면별 시각을 전체 시각으로 바꾼다. 다음 문장이나 장면 끝을 넘으면 오류를 낸다."""
    where = {s["name"]: s for s in scenes}
    starts = [where[line["scene"]]["start"] + line["at"] for line in lines]
    ends = [where[line["scene"]]["start"] + where[line["scene"]]["dur"] for line in lines]
    limits = [min(end, following) for end, following in zip(ends, [*starts[1:], ends[-1]])]
    late = [f"{line['text']} ({at + len(clip) / RATE + GAP - limit:.2f}초 초과)"
            for line, clip, at, limit in zip(lines, clips, starts, limits) if at + len(clip) / RATE + GAP > limit]
    if late:
        raise ValueError("나레이션이 정해진 시간을 넘습니다:\n" + "\n".join(late))
    return starts


def ducking(starts: list[float], clips: list[np.ndarray], size: int) -> np.ndarray:
    """말하는 동안 1, 쉬는 동안 0. 앞뒤로 천천히 바뀐다."""
    t, level = np.arange(size) / RATE, np.zeros(size)
    for at, clip in zip(starts, clips):
        end = at + len(clip) / RATE
        level = np.maximum(level, np.clip(np.minimum((t - at + 0.3) / 0.3, (end + 0.7 - t) / 0.7), 0, 1))
    return level


def build(film: dict, output: pathlib.Path) -> None:
    """film: 화면에서 읽은 {total, scenes, cues}. 스테레오 16비트 WAV로 저장한다."""
    lines = json.loads((HERE / "narration.json").read_text(encoding="utf-8"))
    clips = speak(lines)
    starts = place(lines, clips, film["scenes"])
    begin = {s["name"]: s["start"] for s in film["scenes"]}
    backing = music(film["total"], {mark: begin[name] for mark, name in MARKS.items()})
    sounds = effects(film["cues"], film["total"])
    voice = np.zeros_like(backing)
    for at, clip in zip(starts, clips):
        add(voice, clip, at, gain=np.sqrt(2))
    duck = ducking(starts, clips, backing.shape[1])
    mixed = voice + backing * MUSIC_LEVEL * (1 - (1 - MUSIC_DUCK) * duck) + sounds * EFFECT_LEVEL * (1 - (1 - EFFECT_DUCK) * duck)
    mixed = np.tanh(mixed * 1.5) * 0.84   # 약 -16 LUFS로 키우고, 봉우리는 -1.5dB 아래로 누른다
    with wave.open(str(output), "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(RATE)
        fh.writeframes((mixed.T * 32767).astype("<i2").tobytes())
