"""Compare short speech patterns directly in the audio. No ASR or transcript input."""
import subprocess
import tempfile
from collections import deque

import numpy as np

RATE = 16000
FPS = 50  # feature frames per second


def decode(video, spans=None):
    """Decode the first audio stream, optionally assembling kept pieces in playback order.

    Keep the decoded source on disk. A sped-up plan uses the original voice for matching
    and maps times through the speed factor. The final check decodes the actual output.
    """
    with tempfile.TemporaryFile() as raw:
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(video), "-map", "0:a:0",
                        "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], stdout=raw, check=True)
        if not raw.tell():
            raise ValueError("empty audio stream")
        pcm = np.memmap(raw, mode="r", dtype="<i2")
        if spans is None:
            return np.array(pcm)
        parts = []
        for a, b in spans:
            start, end = round(a * RATE), round(b * RATE)
            if not 0 <= start < end <= len(pcm) + RATE // 10 or start >= len(pcm):
                raise ValueError(f"span outside decoded audio: {a}-{b}")
            parts.append(pcm[start:end])
        return np.concatenate(parts)


def features(pcm):
    """Log mel cepstra and their change over time. Downweight quiet frames."""
    freq = np.fft.rfftfreq(512, 1 / RATE)[:, None]
    edges = np.geomspace(700 + 70, 700 + 7600, 42) - 700
    rise = (freq - edges[:-2]) / np.diff(edges)[:-1]
    fall = (edges[2:] - freq) / np.diff(edges)[1:]
    filters = np.maximum(0, np.minimum(rise, fall)).astype("f")
    frames = np.lib.stride_tricks.sliding_window_view(pcm, 480)[::RATE // FPS]
    window = np.hanning(480).astype("f")
    mel = np.empty((len(frames), 40), dtype="f")
    for i in range(0, len(frames), 1500):
        spectrum = np.fft.rfft(frames[i:i + 1500] * window, 512)
        mel[i:i + 1500] = np.abs(spectrum) ** 2 @ filters
    energy = 10 * np.log10(1 + mel.mean(axis=1))
    live = np.clip((energy - max(25, np.percentile(energy, 80)) + 25) / 14, 0, 1)
    z = 10 * np.log10(1 + mel)
    z -= z.mean(axis=0)
    z -= z.mean(axis=1, keepdims=True)
    basis = np.cos((np.arange(40) + .5)[:, None] * np.arange(1, 18) * np.pi / 40)
    z = z @ basis
    z /= np.maximum(z.std(axis=0), 1e-5)
    z *= np.linspace(1, .35, z.shape[1])

    def norm(x):
        return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-6)

    delta = np.zeros_like(z)
    delta[2:-2] = z[4:] - z[:-4]
    return norm(np.column_stack([norm(z), .55 * norm(delta)])).astype("f") * np.sqrt(live[:, None])


def matches(pcm, threshold):
    """Find local maxima for each lag, allowing small changes in pronunciation speed.

    Windows are in 20 ms frames. Reward longer agreements, and coalesce neighbouring
    peaks for the same pair of sounds. A match is a review prompt, never a cut.
    """
    if len(pcm) < RATE // 2:
        return []
    z = features(pcm)
    nearby = deque(maxlen=5)
    peaks = []
    for lag in range(20, min(362, len(z))):
        nearby.append(np.einsum("ij,ij->i", z[:-lag], z[lag:]))
        if len(nearby) < 5:
            continue
        k = lag - 2
        n = len(z) - lag
        score = np.maximum.reduce([v[:n] for v in nearby])
        sums = np.r_[0, np.cumsum(score, dtype=np.float64)]
        for size in (23, 41, 65, 92, 120, 165):
            if size > min(k + 3, n):
                break
            values = (sums[size:] - sums[:-size]) / size ** .79
            hits = np.flatnonzero(values >= threshold)
            if hits.size:
                for run in np.split(hits, np.where(np.diff(hits) > 1)[0] + 1):
                    i = int(run[values[run].argmax()])
                    peaks.append((float(values[i]), i, i + k, size))
    picked = []
    for score, a, b, size in sorted(peaks, reverse=True):
        if any(abs((a+b) - (x+y)) < max(70, size+length) * .85 and abs(b-a+x-y) < 34
               for _, x, y, length in picked):
            continue
        picked.append((score, a, b, size))
    return [(round(score, 3), a / FPS, b / FPS, size / FPS) for score, a, b, size in picked]


def probe(pcm, flags, speed):
    """Transcribe the two sides independently, with no shared context or overlap."""
    if not flags:
        return {}
    from faster_whisper import WhisperModel
    model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    scale = RATE * speed
    cache = {}

    def side(start, end):
        if (start, end) not in cache:
            audio = pcm[start:end].astype("f") / 32768
            segments, _ = model.transcribe(audio, language="en", beam_size=2, temperature=0.0,
                                          condition_on_previous_text=False, vad_filter=False,
                                          word_timestamps=True)
            cache[start, end] = {
                "range": [round(start / scale, 3), round(end / scale, 3)],
                "words": [[w.word.strip(), round((start + w.start * RATE) / scale, 3)]
                          for segment in segments for w in segment.words or []]}
        return cache[start, end]

    results = {}
    for flag in flags:
        cut = min(len(pcm)-1, max(1, round(flag["split"] * scale)))
        a = min(cut-1, max(0, round((flag["start"] - 1.5) * scale)))
        b = max(cut+1, min(len(pcm), round((flag["end"] + 1.5) * scale)))
        results[flag["id"]] = [side(a, cut), side(cut, b)]
    return results
