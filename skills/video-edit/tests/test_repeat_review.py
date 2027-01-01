"""Offline regression tests. LORA_TOPIC optionally selects the original LoRA release."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import render
import review_repeats as review
import repeat_audio
import transcribe
import numpy as np

SETTINGS = review.read(review.CONFIG)["repeatReview"]


def words(text):
    return [{"w": w, "start": i * .3, "end": (i+1) * .3} for i, w in enumerate(text.split())]


class Detection(unittest.TestCase):
    def test_exact_lengths(self):
        for n in range(1, 9):
            phrase = " ".join("we will compare the model on both tasks".split()[:n])
            found = list(review.text_flags(words(f"{phrase}, {phrase}"), SETTINGS))
            self.assertTrue(any(f["detail"] == f"{phrase} / {phrase}" for f in found), phrase)

    def test_loop_is_one_review_item(self):
        raw = words("click " * 224)
        found = list(review.text_flags(raw, SETTINGS))
        self.assertEqual(len(raw), 224)
        self.assertEqual([f["kind"] for f in found], ["loop"])
        self.assertIn("224", found[0]["detail"])
        self.assertAlmostEqual(found[0]["end"], raw[-1]["end"])

    def test_restarts_from_earlier_edit(self):
        for phrase in ("once this video when this video", "we are just right we are just",
                       "before setting the before starting", "in the fine-tuned, in the fine-tuned",
                       "when we change the value further so whenever we change the value",
                       "goes through goes through", "it uses the matrix from dub it uses the weights",
                       "when we do when we pass", "so that the fine so that the", "examples example",
                       "you will be using we will be using", "we use this we now use this"):
            self.assertTrue(list(review.text_flags(words(phrase), SETTINGS)), phrase)

    def test_sped_up_moved_join(self):
        spans = [[3, 4], [0, 1]]
        text = words("will pass")
        text += [dict(w, start=w["start"]+3, end=w["end"]+3) for w in text]
        output = list(review.project(text, spans, 1.25))
        flag = next(review.text_flags(output, SETTINGS, 1.25))
        self.assertEqual(flag["split"], .8)
        self.assertEqual(review.source_ranges(flag["start"], flag["end"], spans, 1.25),
                         [[3, 4], [0, .6]])

    def test_stretch_in_source_time(self):
        w = [{"w": "helps", "start": 1, "end": 2.12}]
        self.assertEqual(next(review.text_flags(w, SETTINGS, 1.25))["kind"], "stretch")
        self.assertFalse(list(review.text_flags(w, SETTINGS)))
        self.assertFalse(list(review.project(w, [[3, 4]], 1)))

    def test_audio_without_text(self):
        rng = np.random.default_rng(7)
        # A nonstationary chirp copied at half volume, offset by half a frame.
        # White noise alone has no evolving speech-like spectral envelope.
        t = np.arange(20000) / repeat_audio.RATE
        a = 5000 * np.sin(2*np.pi*(110*t + 950*t**2)) + rng.normal(size=len(t)) * 120
        pcm = np.r_[rng.normal(size=16000)*2000, a, np.zeros(8000), a/2,
                    rng.normal(size=16000)*2000].astype("i2")
        hits = repeat_audio.matches(pcm, SETTINGS["audioScore"])
        self.assertTrue(any(abs(b-a-1.75) < .08 for _, a, b, _ in hits), hits)
        self.assertEqual(repeat_audio.matches(np.zeros(64000, dtype="i2"), SETTINGS["audioScore"]), [])
        self.assertEqual(repeat_audio.matches(pcm[:100], SETTINGS["audioScore"]), [])

    def test_pieces_coverage(self):
        meta = dict(video_sha256="same", model="small", edges_16k=[0, 120000, 200000])
        transcript = dict(review=meta, words=words("it it it it"))
        review.check_pieces(transcript, "same", 200000)
        for change in [dict(video_sha256="wrong"), dict(model="small.en"), dict(edges_16k=[0, 200000]),
                       dict(edges_16k=[0, 100000]), dict(edges_16k=[10, 120000, 200000])]:
            with self.assertRaises(ValueError):
                review.check_pieces(dict(transcript, review=dict(meta, **change)), "same", 200000)

    def test_piece_loops_preserved_and_normal_table_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "clip.mp4"
            path.write_bytes(b"clip")
            wav = words("it it it it")
            with patch.object(sys, "argv", ["transcribe.py", str(path), "--pieces", "--engine",
                                            "local", "--out", tmp]), patch.object(transcribe, "need_ffmpeg"), \
                    patch.object(transcribe, "via_local", return_value=(wav, "local", [0, 19200])), \
                    patch.object(transcribe, "duration", return_value=1.2):
                transcribe.main()
            data = review.read(Path(tmp)/"transcript.json")
            self.assertEqual(data["words"], wav)
            self.assertEqual(data["review"]["video_sha256"], review.file_hash(path))
            self.assertEqual(len(transcribe.collapse_loops(wav)[0]), 1)


class Removals(unittest.TestCase):
    def test_stutter_under_pause_minimum(self):
        w = words("as it it goes")
        w[1]["end"] = w[2]["start"] = .38
        spec = dict(ranges=[[0, 2]])
        reasons, _ = render.mark(w, spec)
        spans, _ = render.plan_spans(w, reasons, spec, 2, 60, [], -60, [], [])
        bad = render.cut_conflicts(w, reasons, spec, spans, 60)
        self.assertEqual(bad[0]["reason"], "stutter")
        self.assertIn("still plays", bad[0]["problem"])
        spec["exact_cut"] = [[.3, .38, "first it"]]
        spans, _ = render.plan_spans(w, reasons, spec, 2, 60, [], -60, [], [])
        self.assertFalse(render.cut_conflicts(w, reasons, spec, spans, 60))

    def test_automatic_cut_does_not_leave_padding_inside_speech(self):
        w = words("as it it goes")
        reasons, _ = render.mark(w, {})
        spans, _ = render.plan_spans(w, reasons, {}, 2, 60, [], -60, [], [])
        self.assertFalse(render.cut_conflicts(w, reasons, {}, spans, 60))
        self.assertEqual(spans[0][1], .3)
        self.assertEqual(spans[1][0], .6)

    def test_protection_cannot_erase_marks(self):
        w = words("and this is this is yours")
        spec = dict(keep=[[.3, .59], [.62, .9]], ranges=[[0, 2]])
        reasons, _ = render.mark(w, spec)
        self.assertEqual(reasons[1:3], ["stutter", "stutter"])
        spans, _ = render.plan_spans(w, reasons, spec, 2, 60, [], -60, [], [])
        bad = render.cut_conflicts(w, reasons, spec, list(reversed(spans)), 60)
        self.assertEqual(len(bad), 2)
        self.assertTrue(all("overlaps keep" in item["problem"] for item in bad))

    def test_explicit_cuts_and_filler(self):
        w = words("and um then")
        spec = dict(extra_fillers=["um"], cut=[[.3, .6, "cut"]], keep=[[.3, .6]],
                    exact_cut=[[1, 1.2, "no transcript"], [2, 2.001, "collapsed"]])
        reasons, _ = render.mark(w, spec)
        issues = render.cut_conflicts(w, reasons, spec, [(1.1, 1.4), (0, .6)], 60)
        self.assertEqual(len(issues), 3)
        self.assertIn("overlaps keep", issues[0]["problem"])
        self.assertIn("still plays", issues[1]["problem"])
        self.assertIn("zero frames", issues[2]["problem"])

    def test_automatic_exception_only(self):
        w = words("the the cat")
        spec = dict(ranges=[[0, 1]], keep_word=[[0, "the", "deliberate emphasis"]])
        self.assertIsNone(render.mark(w, spec)[0][0])
        for bad in [dict(cut=[[0, .3]]), dict(keep_word=[[0, "it", "wrong"]]), dict(ranges=[[.3, 1]])]:
            with self.assertRaises(ValueError):
                render.mark(w, dict(spec, **bad))


class Clearance(unittest.TestCase):
    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            report = dict(binding="A", flags=[{"id":"R001"}], conflicts=[])
            review.write(folder/"report.json", report)
            item = dict(action="keep", reason="Intentional contrast", evidence="Two different counts at 1s and 2s")
            decisions = dict(report=review.digest(report), items=dict(R001=item))
            review.write(folder/"decisions.json", decisions)
            with self.assertRaises(OSError):
                review.require(folder, "A")
            pair = [dict(range=[0, 1], words=[["two", .5]]), dict(range=[1, 2], words=[["two", 1.2]])]
            review.write(folder/"probes.json", dict(report=review.digest(report), items=dict(R001=pair)))
            self.assertEqual(review.require(folder, "A")["reviewed"], 1)
            with self.assertRaises(ValueError):
                review.require(folder, "B")
            for bad in [{}, {"R001":dict(item, reason="")}, {"R001":dict(item, evidence="overlap")},
                        {"R001":dict(item, action="cut")}, {"R001":dict(item, action="unsure")}]:
                review.write(folder/"decisions.json", dict(decisions, items=bad))
                with self.assertRaises(ValueError):
                    review.require(folder, "A")
            review.write(folder/"report.json", dict(report, flags=[]))
            with self.assertRaises(ValueError):
                review.require(folder, "A")

    def test_changed_media_or_order(self):
        m = dict(kept_spans=[[0, 1], [2, 3]], speed=1)
        key = review.binding("plan", m, "video", "edit")
        for stage, spec, media, edit in [("final", m, "video", "edit"), ("plan", m, "new", "edit"),
                 ("plan", m, "video", "changed"), ("plan", dict(m, speed=1.25), "video", "edit"),
                 ("plan", dict(m, kept_spans=m["kept_spans"][::-1]), "video", "edit")]:
            self.assertNotEqual(key, review.binding(stage, spec, media, edit))


@unittest.skipUnless(os.environ.get("LORA_TOPIC"), "set LORA_TOPIC to the original LoRA topic")
class LoRA(unittest.TestCase):
    def test_saved_edit(self):
        folder = Path(os.environ["LORA_TOPIC"])/"youtube"
        spec, made = review.read(folder/"edit.json"), review.read(folder/"manifest.json")
        spans = made["kept_spans"]
        reasons, _ = render.mark(spec["words"], spec)
        conflicts = render.cut_conflicts(spec["words"], reasons, spec, spans, 60)
        for t in [931.35, 1013.61, 1086.37, 1262.91, 1815.31, 2215.59]:
            self.assertTrue(any(c["reason"] == "stutter" and c["start"] <= t <= c["end"]
                                for c in conflicts), t)
        pcm = repeat_audio.decode(folder/"video.mp4")
        flags = review.find_flags(pcm, spec, made, {}, "plan", SETTINGS)
        for t in [103, 199, 230, 393.5, 400, 431.5, 650, 892, 901, 1330, 1524, 2146.5]:
            self.assertTrue(any(f["kind"] == "stretch" and any(a <= t < b for a,b in f["source"])
                                for f in flags), t)
        self.assertFalse(any(any(a <= 1350 < b for a,b in f["source"]) for f in flags))
        for t in [28.84, 66.88, 150.28, 733.08]:
            self.assertTrue(any(f["kind"] == "audio" and abs(f["start"]-t)<.3 for f in flags), t)


if __name__ == "__main__":
    unittest.main()
