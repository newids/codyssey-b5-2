"""평가 답변 영상의 소리. 나레이션, 효과음, 배경 음악을 만드는 일은 demo/video의 sound.py와 synth.py가 한다."""

from __future__ import annotations

import pathlib
import wave

import numpy as np

import answers
from sound import EFFECT_DUCK, EFFECT_LEVEL, MUSIC_DUCK, RATE, ducking, place, speak
from synth import add, effects, music

MUSIC_LEVEL = 0.32   # 말이 많은 영상이라 가이드 영상보다 작게 깐다
# 음악이 바뀌는 대목(synth.music의 이름)과 그때 시작하는 장면
MARKS = {"쌓기": "1-1", "정렬": "2-1", "실행": "4-1", "마무리": "outro"}


def measure() -> list[dict]:
    """읽을 말마다 음성 길이(초)를 잰다. 순번이 난수 씨앗이라 영상과 같은 순서로 만들어야 길이가 맞는다."""
    texts = answers.spoken()
    clips = speak([{"text": text} for text in texts])
    return [{"text": text, "seconds": round(len(clip) / RATE, 2)} for text, clip in zip(texts, clips)]


def build(film: dict, output: pathlib.Path) -> None:
    """film: 화면에서 읽은 {total, scenes, cues}. 스테레오 16비트 WAV로 저장한다."""
    lines = [{"scene": scene["id"], **line} for scene in answers.scenes() for line in scene["voice"]]
    clips = speak(lines)
    starts = place(lines, clips, film["scenes"])
    begin = {scene["name"]: scene["start"] for scene in film["scenes"]}
    backing = music(film["total"], {mark: begin[name] for mark, name in MARKS.items()})
    duck = ducking(starts, clips, backing.shape[1])
    mixed = backing * MUSIC_LEVEL * (1 - (1 - MUSIC_DUCK) * duck)
    mixed += effects(film["cues"], film["total"]) * EFFECT_LEVEL * (1 - (1 - EFFECT_DUCK) * duck)
    for at, clip in zip(starts, clips):
        add(mixed, clip, at, gain=np.sqrt(2))
    mixed = np.tanh(mixed * 1.5) * 0.84
    with wave.open(str(output), "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(RATE)
        fh.writeframes((mixed.T * 32767).astype("<i2").tobytes())
