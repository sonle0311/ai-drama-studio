import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.media_require import has_ffmpeg


SCRIPT = Path(__file__).resolve().parents[1] / "skills/short-drama-edit/scripts/edit_tool.py"
SPEC = importlib.util.spec_from_file_location("edit_cut_continuity", SCRIPT)
assert SPEC and SPEC.loader
edit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(edit)

S1 = ("EP001-SC001",)
S2 = ("EP001-SC002",)


def cut(cut_id, picture=None, untouched=False, screen_texts=()):
    return edit.Cut(cut_id, "đoạn", f"MOTION-{cut_id}", f"{cut_id}.mp4", 0.0, 1.0, 1.0, (),
                    picture or {}, 1, screen_texts, (), untouched)


def stats(mean, spread):
    return edit.ChannelStats((mean,) * 3, (spread,) * 3)


def frame(level, size=64):
    return bytes([level]) * size


class ShotMatchTests(unittest.TestCase):
    def test_each_cut_moves_seventy_percent_toward_the_scene_median(self):
        cuts = [cut("A"), cut("B"), cut("C")]
        measured = {"A": stats(100, 40), "B": stats(120, 50), "C": stats(150, 60)}
        plan = edit._plan_shot_match(cuts, [S1, S1, S1], lambda c: measured[c.cut_id])

        self.assertEqual(set(plan), {"A", "B", "C"})
        # A: mean 100 → 114, spread 40 → 47, so gain 47/40 and offset 114 − gain·100.
        self.assertAlmostEqual(plan["A"].gains[0], 1.175)
        self.assertAlmostEqual(plan["A"].offsets[0], -3.5)
        # The median cut is left as it is.
        self.assertAlmostEqual(plan["B"].gains[0], 1.0)
        self.assertAlmostEqual(plan["B"].offsets[0], 0.0)
        for cut_id, before in measured.items():
            match = plan[cut_id]
            after_mean = before.mean[0] * match.gains[0] + match.offsets[0]
            self.assertAlmostEqual(after_mean, before.mean[0] + 0.7 * (120 - before.mean[0]))
        # Gains and offsets are on the 0-255 scale they were measured on, so the
        # lookup has to run on 8-bit RGB whatever the source's bit depth.
        self.assertTrue(edit._auto_match_filter(plan["A"]).startswith(
            "format=rgb24,lutrgb=r='val*1.1750-3.500'"))

    def test_gain_is_held_to_a_plausible_grade_for_a_flat_clip(self):
        cuts = [cut("A"), cut("B")]
        measured = {"A": stats(10, 2), "B": stats(120, 60)}
        plan = edit._plan_shot_match(cuts, [S1, S1], lambda c: measured[c.cut_id])
        self.assertEqual(plan["A"].gains[0], edit.SHOT_MATCH_GAIN_LIMITS[1])

    def test_stated_correction_and_untouched_cuts_are_neither_matched_nor_counted(self):
        cuts = [cut("A"), cut("B", picture={"brightness": 0.05}), cut("C", untouched=True), cut("D")]
        measured = {"A": stats(100, 50), "B": stats(250, 50), "C": stats(5, 50), "D": stats(140, 50)}
        filters, plan = edit._picture_plan(
            cuts, [S1] * 4, lambda c: measured[c.cut_id], enabled=True
        )
        self.assertEqual(set(plan), {"A", "D"})
        # The median is of A and D alone: 120.
        self.assertAlmostEqual(plan["A"].offsets[0], 0.7 * 20)
        self.assertEqual(filters[1], "eq=brightness=0.05")
        self.assertEqual(filters[2], "")
        self.assertTrue("lutrgb=" in filters[0] and "lutrgb=" in filters[3])

        off, plan = edit._picture_plan(cuts, [S1] * 4, lambda c: measured[c.cut_id], enabled=False)
        self.assertEqual(plan, {})
        self.assertEqual(off, ["", "eq=brightness=0.05", "", ""])

    def test_only_consecutive_cuts_of_one_scene_are_matched_together(self):
        cuts = [cut(name) for name in "ABCDEF"]
        measured = {"A": stats(100, 50), "B": stats(120, 50), "C": stats(20, 50),
                    "D": stats(40, 50), "E": stats(200, 50), "F": stats(10, 50)}
        read = []

        def measure(c):
            read.append(c.cut_id)
            return measured[c.cut_id]

        plan = edit._plan_shot_match(cuts, [S1, S1, S2, S2, None, S1], measure)
        self.assertEqual(set(plan), {"A", "B", "C", "D"})
        # A cut with no neighbour from its scene is never decoded.
        self.assertEqual(read, ["A", "B", "C", "D"])
        self.assertAlmostEqual(plan["A"].offsets[0], 0.7 * 10)
        self.assertAlmostEqual(plan["C"].offsets[0], 0.7 * 10)
        self.assertEqual(edit._plan_shot_match(
            cuts[:3], [S1, S2, S1], lambda c: measured[c.cut_id]), {})

    def test_scene_is_traced_from_motion_through_storyboard_source(self):
        with tempfile.TemporaryDirectory() as directory:
            episode = Path(directory)
            (episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1 · 甲\n- Phân cảnh：SHOT-1\n\n## MOTION-2 · 乙\n- Phân cảnh：SHOT-2\n\n"
                "## MOTION-3 · 丙\n- Phân cảnh：SHOT-3\n\n## MOTION-4 · 丁\n- Thời lượng：3s\n",
                encoding="utf-8",
            )
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "## SHOT-1 · 甲\n- Nguồn：EP001-SC001 周团推材料\n\n"
                "## SHOT-2 · 乙\n- Nguồn：EP001-SC001\n\n"
                "## SHOT-3 · 丙\n- Nguồn：EP001-SC001、EP001-SC002\n",
                encoding="utf-8",
            )
            cuts = [edit.Cut(f"CUT-{i}", "đoạn", f"MOTION-{i}", "x.mp4", 0, 1, 1, (), {}, 1)
                    for i in (1, 2, 3, 4)]
            keys = edit._scene_keys(episode, cuts)
        self.assertEqual(keys, [S1, S1, ("EP001-SC001", "EP001-SC002"), None])

    def test_cut_list_turns_the_match_off_or_keeps_one_cut_as_generated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / edit.CUT_LIST_NAME
            block = ("## CUT-{n} · đoạn\n- Nguồn：MOTION-{n} · a.mp4\n- Điểm vào：0\n- Điểm ra：1\n"
                     "- Thời lượng：1\n- Hình ảnh：{picture}\n\n")
            body = block.format(n=1, picture="Không") + block.format(n=2, picture="Giữ màu gốc")
            path.write_text("# Danh sách dựng\n\n" + body, encoding="utf-8")
            delivery, cuts, _ = edit.parse_cut_list(path)
            self.assertTrue(delivery.shot_match)
            self.assertEqual([(c.picture, c.untouched) for c in cuts], [({}, False), ({}, True)])

            path.write_text("# Danh sách dựng\n\n- Khớp nối cảnh：Không\n\n" + body, encoding="utf-8")
            self.assertFalse(edit.parse_cut_list(path)[0].shot_match)


class ReplayOverlapTests(unittest.TestCase):
    def test_explicit_replay_reason_exempts_same_source_overlap_while_unmarked_overlap_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            episode = Path(directory) / "Tập phim" / "EP001"
            (episode / "media").mkdir(parents=True)
            (episode / "media" / "shared.mp4").write_bytes(b"")
            cut_list = episode / edit.CUT_LIST_NAME

            def write_cuts(second_extra="", third_block=""):
                motions = "## MOTION-1\n\n## MOTION-2\n" + ("\n## MOTION-3\n" if third_block else "")
                (episode / edit.MOTION_DOCUMENT).write_text(motions, encoding="utf-8")
                cut_list.write_text(
                    "# Danh sách dựng\n\n"
                    "## CUT-1 · 正片\n"
                    "- Nguồn：MOTION-1 · media/shared.mp4\n"
                    "- Điểm vào：0.00\n- Điểm ra：2.00\n- Thời lượng：2.00\n- Âm thanh：保留原声\n\n"
                    "## CUT-2 · 回放\n"
                    "- Nguồn：MOTION-2 · media/shared.mp4\n"
                    "- Điểm vào：0.50\n- Điểm ra：1.50\n- Thời lượng：1.00\n- Âm thanh：保留原声\n"
                    + second_extra + "\n" + third_block,
                    encoding="utf-8",
                )
                return edit.parse_cut_list(cut_list)[1]

            unmarked = write_cuts()
            self.assertEqual(len(edit.check_cuts(episode, unmarked, Path(directory), probe=False)), 1)

            excused = write_cuts("- Phát lại：高潮受击瞬间慢镜闪回\n")
            self.assertEqual(excused[1].replay, "高潮受击瞬间慢镜闪回")
            self.assertEqual(edit.check_cuts(episode, excused, Path(directory), probe=False), [])

            # A third cut overlapping CUT-1 without Phát lại is still caught.
            third = (
                "## CUT-3 · 误重用\n"
                "- Nguồn：MOTION-3 · media/shared.mp4\n"
                "- Điểm vào：1.00\n- Điểm ra：2.00\n- Thời lượng：1.00\n- Âm thanh：保留原声\n"
            )
            partial_excuse = write_cuts("- Phát lại：高潮受击瞬间慢镜闪回\n", third)
            findings = edit.check_cuts(episode, partial_excuse, Path(directory), probe=False)
            self.assertEqual(len(findings), 1)
            self.assertIn("CUT-1", findings[0])
            self.assertIn("CUT-3", findings[0])

            none_replay = write_cuts("- Phát lại：Không\n")
            self.assertIsNone(none_replay[1].replay)
            self.assertEqual(len(edit.check_cuts(episode, none_replay, Path(directory), probe=False)), 1)

            for malformed in ("- Phát lại：\n", "- Phát lại：   \n", "- Phát lại：闪回\n- Phát lại：再写一遍\n"):
                with self.subTest(malformed=malformed):
                    with self.assertRaises(edit.EditError):
                        write_cuts(malformed)


class FrameReportTests(unittest.TestCase):
    def test_one_frame_unlike_both_neighbours_is_flagged(self):
        frames = [frame(100)] * 6 + [bytes([255]) * 16 + bytes([100]) * 48] + [frame(100)] * 6
        self.assertEqual([hit[0] for hit in edit._suspect_frames(frames)], [6])

    def test_smooth_motion_flicker_and_hard_cuts_are_not_flagged(self):
        cases = {
            "fast steady change": [frame(10 * i) for i in range(20)],
            "sub-threshold wobble": [frame(100)] * 5 + [frame(105)] + [frame(100)] * 5,
            "hard cut": [frame(40)] * 6 + [frame(160)] * 6,
        }
        for name, frames in cases.items():
            with self.subTest(name):
                self.assertEqual(edit._suspect_frames(frames), [])

    def test_cut_luma_changes_are_reported_and_large_ones_listed_for_a_look(self):
        frames = [frame(level + i) for level in (100, 140, 145) for i in range(10)]
        cuts = [cut("A"), cut("B"), cut("C")]
        report = edit._frame_report(frames, 10.0, cuts, [1.0, 1.0, 1.0], [S1, S1, S2])
        self.assertEqual(
            [(row["Giây tại điểm cắt"], row["Đoạn trước"], row["Đoạn sau"], row["Chênh lệch độ sáng"], row["Không gian cảnh"])
             for row in report["Thay đổi độ sáng tại điểm cắt"]],
            [(1.0, "A", "B", 31.0, "Cùng cảnh"), (2.0, "B", "C", -4.0, "Đổi cảnh")],
        )
        self.assertEqual(report["Khung hình bị lỗi"], [])
        self.assertEqual(len(report["Cần xem từng khung hình"]), 1)
        self.assertIn("A", report["Cần xem từng khung hình"][0])

    def test_a_suspect_frame_at_a_panel_entrance_is_labelled_as_one(self):
        entering = edit.ScreenText(0.5, 0.9, "Bảng hệ thống", ("认证通过",))
        cuts = [cut("A", screen_texts=(entering,))]
        frames = [frame(100)] * 5 + [frame(160)] + [frame(100)] * 4 + [frame(160)] + [frame(100)] * 4
        report = edit._frame_report(frames, 10.0, cuts, [1.0], [S1])
        self.assertEqual(
            [(row["Khung hình"], row["Chèn chữ vào hình ảnh"]) for row in report["Khung hình bị lỗi"]],
            [(5, True), (10, False)],
        )
        self.assertEqual(len(report["Cần xem từng khung hình"]), 2)

    def test_unreadable_film_is_reported_unmeasured(self):
        report = edit._frame_report(None, 30.0, [cut("A")], [1.0], [S1])
        self.assertTrue(report["Khung hình bị lỗi"].startswith("Chưa đo"))

    def test_silence_and_short_cuts_neither_break_nor_borrow_the_level_comparison(self):
        rate = 1000
        cuts = [cut("A"), cut("B"), cut("C"), cut("D")]
        # A tone, then silence, then a 0.05 s blip too short to judge, then the tone.
        samples = [3000, -3000] * 500 + [0] * 1000 + [30000] * 50 + [3000, -3000] * 500
        report = edit._level_report(samples, rate, cuts, [1.0, 1.0, 0.05, 1.0], [S1] * 4)
        silenced, *blip = report["Thay đổi âm lượng tại điểm cắt"]
        self.assertEqual((silenced["Đoạn sau"], silenced["Sau điểm cắt (dBFS)"]), ("B", edit.CUT_LEVEL_FLOOR))
        # Both cuts around the blip are marked not compared rather than silently left out.
        self.assertEqual([(row["Đoạn trước"], "Chưa so sánh" in row, "Thay đổi âm lượng dB" in row) for row in blip],
                         [("B", True, False), ("C", True, False)])
        self.assertEqual(len(report["Vui lòng nghe lại"]), 1)
        self.assertTrue(edit._level_report(None, rate, cuts, [1.0] * 4, [S1] * 4)
                        ["Thay đổi âm lượng tại điểm cắt"].startswith("Chưa đo"))

    def test_sound_that_stops_before_the_picture_is_heard_as_a_drop_at_the_cut(self):
        rate = 1000
        cuts = [cut("A"), cut("B"), cut("C")]
        # Three seconds of picture, but the sound ends with the second cut.
        samples = [3000, -3000] * 1000
        report = edit._level_report(samples, rate, cuts, [1.0, 1.0, 1.0], [S1] * 3)
        steady, dropped = report["Thay đổi âm lượng tại điểm cắt"]
        self.assertEqual(steady["Thay đổi âm lượng dB"], 0.0)
        self.assertEqual((dropped["Đoạn trước"], dropped["Sau điểm cắt (dBFS)"]), ("B", edit.CUT_LEVEL_FLOOR))
        (listen,) = report["Vui lòng nghe lại"]
        self.assertIn("B → C", listen)

    def test_out_of_phase_stereo_is_measured_per_channel_and_does_not_cancel(self):
        rate = 1000
        cuts = [cut("A"), cut("B")]
        # Left and right are mirror images: a mono downmix would sum them to silence.
        quiet = [300, -300, -300, 300] * 500
        loud = [9000, -9000, -9000, 9000] * 500
        report = edit._level_report(quiet + loud, rate, cuts, [1.0, 1.0], [S1] * 2, channels=2)
        (row,) = report["Thay đổi âm lượng tại điểm cắt"]
        self.assertGreater(row["Trước điểm cắt (dBFS)"], edit.CUT_LEVEL_FLOOR)
        self.assertAlmostEqual(row["Thay đổi âm lượng dB"], 29.5, delta=0.2)
        self.assertEqual(len(report["Vui lòng nghe lại"]), 1)


@unittest.skipUnless(has_ffmpeg(), "needs ffmpeg")
class RenderedMatchTests(unittest.TestCase):
    def test_render_narrows_a_within_scene_jump_and_verify_measures_it(self):
        # A 10-bit source must be corrected by the same amount as an 8-bit one.
        for pixel_format in ("yuv420p", "yuv420p10le"):
            with self.subTest(pixel_format):
                self.render_and_measure(pixel_format)

    def render_and_measure(self, pixel_format):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = root / "Tập phim" / "EP001"
            (episode / "media").mkdir(parents=True)
            for index, level in ((1, "0x505050"), (2, "0x8C8C8C")):
                made = subprocess.run(
                    ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
                     "-i", f"color=c={level}:size=90x160:rate=10:duration=1",
                     "-pix_fmt", pixel_format, str(episode / "media" / f"{index}.mp4")],
                    check=False,
                )
                if made.returncode != 0:
                    self.skipTest(f"this ffmpeg cannot write {pixel_format}")
            (episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n", encoding="utf-8"
            )
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "## SHOT-1\n- Nguồn：EP001-SC001\n\n## SHOT-2\n- Nguồn：EP001-SC001\n", encoding="utf-8"
            )
            cuts = [edit.Cut(f"CUT-{i}", "đoạn", f"MOTION-{i}", f"media/{i}.mp4", 0, 1, 1, (), {}, 1)
                    for i in (1, 2)]
            delivery = edit.Delivery(None, None, False, None, None, None)
            report = edit.render(episode, root, cuts, delivery, burn_subtitles=False)
            measured = edit.verify(episode, cuts, delivery)

        self.assertEqual(set(report["Tự khớp nối cảnh"]), {"CUT-1", "CUT-2"})
        (jump,) = measured["Thay đổi độ sáng tại điểm cắt"]
        # 60 apart before; each side moves 70% toward the middle, leaving 30%.
        self.assertAlmostEqual(jump["Chênh lệch độ sáng"], 0.3 * 60, delta=3)
        self.assertEqual(measured["Khung hình bị lỗi"], [])



@unittest.skipUnless(has_ffmpeg(), "needs ffmpeg")
class RenderedAudioTests(unittest.TestCase):
    def test_a_tone_across_a_cut_has_no_dropout(self):
        """Sound that runs over a cut stays continuous in the film.

        Each segment used to be encoded to AAC on its own and stream-copied
        together, so every cut lost one encoder frame of audio (about 32 ms
        at 32 kHz): a line or a song crossing the cut dropped out.
        """

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = root / "Tập phim" / "EP001"
            (episode / "media").mkdir(parents=True)
            for index in (1, 2):
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
                     "-i", "color=c=gray:size=90x160:rate=24:duration=1",
                     "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=32000:duration=1",
                     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                     str(episode / "media" / f"{index}.mp4")],
                    check=True,
                )
            (episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n", encoding="utf-8"
            )
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "## SHOT-1\n- Nguồn：EP001-SC001\n\n## SHOT-2\n- Nguồn：EP001-SC002\n", encoding="utf-8"
            )
            cuts = [edit.Cut(f"CUT-{i}", "đoạn", f"MOTION-{i}", f"media/{i}.mp4", 0, 0.9, 0.9, (), {}, 1)
                    for i in (1, 2)]
            delivery = edit.Delivery(None, None, False, None, None, None)
            report = edit.render(episode, root, cuts, delivery, burn_subtitles=False)
            samples = subprocess.run(
                ["ffmpeg", "-v", "error", "-i", report["Phim hoàn chỉnh"], "-ac", "1", "-ar", "8000",
                 "-f", "s16le", "-"], capture_output=True, check=True,
            ).stdout
        values = [int.from_bytes(samples[i:i + 2], "little", signed=True)
                  for i in range(0, len(samples) - 1, 2)]
        window = 40  # 5 ms at 8 kHz
        # Skip the first and last 0.1 s, where the tone itself starts and stops.
        levels = [max(abs(v) for v in values[at:at + window])
                  for at in range(800, len(values) - 800 - window, window)]
        self.assertGreater(min(levels), max(levels) * 0.5, "Điểm cắt处不应有掉音")

    def render_three_tones(self, root):
        """Render three 0.9 s cuts whose tones go 0.05, 0.05, 0.7: level, then up about 23 dB."""

        episode = root / "Tập phim" / "EP001"
        (episode / "media").mkdir(parents=True)
        for index, gain in ((1, 0.05), (2, 0.05), (3, 0.7)):
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
                 "-i", "color=c=gray:size=90x160:rate=24:duration=1",
                 "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=32000:duration=1",
                 "-af", f"volume={gain}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-shortest", str(episode / "media" / f"{index}.mp4")],
                check=True,
            )
        (episode / edit.CUT_LIST_NAME).write_text("# Danh sách dựng\n\n- Phụ đề：Không\n\n" + "".join(
            f"## CUT-{i} · đoạn\n\n- Nguồn：MOTION-{i} · media/{i}.mp4\n"
            "- Điểm vào：0.00\n- Điểm ra：0.90\n- Thời lượng：0.90\n- Âm thanh：保留原声\n\n"
            for i in (1, 2, 3)
        ), encoding="utf-8")
        delivery, cuts, _ = edit.parse_cut_list(episode / edit.CUT_LIST_NAME)
        edit.render(episode, root, cuts, delivery, burn_subtitles=False)
        return episode

    def verify_printed(self, root, episode):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            status = edit.main(["verify", str(episode), "--project-root", str(root)])
        return status, json.loads(printed.getvalue())

    def test_verify_lists_a_loud_step_at_a_cut_to_listen_to_and_still_exits_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status, measured = self.verify_printed(root, self.render_three_tones(root))

        self.assertEqual(status, 0)
        smooth, step = measured["Thay đổi âm lượng tại điểm cắt"]
        self.assertEqual((smooth["Đoạn trước"], step["Đoạn trước"]), ("CUT-1", "CUT-2"))
        self.assertLess(abs(smooth["Thay đổi âm lượng dB"]), 1)
        self.assertAlmostEqual(step["Thay đổi âm lượng dB"], 23, delta=2)
        (listen,) = measured["Vui lòng nghe lại"]
        self.assertIn("CUT-2 → CUT-3", listen)

    def test_verify_reports_a_film_without_sound_unmeasured_and_still_exits_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = self.render_three_tones(root)
            final = episode / edit.OUTPUT_DIRECTORY / "Phim hoàn chỉnh.mp4"
            silent = final.with_name("无声.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-an", "-c", "copy",
                            str(silent)], check=True)
            silent.replace(final)
            status, measured = self.verify_printed(root, episode)

        self.assertEqual(status, 0)
        self.assertTrue(measured["Thay đổi âm lượng tại điểm cắt"].startswith("Chưa đo"))
        self.assertNotIn("Vui lòng nghe lại", measured)

    def test_render_normalizes_sar_and_vfr_segments_for_stream_copy_concat(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = root / "Tập phim" / "EP001"
            media = episode / "media"
            media.mkdir(parents=True)
            subprocess.run(
                quiet
                + [
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=navy:size=180x320:rate=24:duration=1.2",
                    "-vf",
                    "setsar=4/3",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(media / "1.mp4"),
                ],
                check=True,
            )
            subprocess.run(
                quiet
                + [
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc=size=180x320:rate=30:duration=1.5",
                    "-vf",
                    "select='not(mod(n,4))+gt(t,0.7)'",
                    "-fps_mode",
                    "vfr",
                    "-enc_time_base",
                    "1/90000",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(media / "2.mp4"),
                ],
                check=True,
            )
            (episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n",
                encoding="utf-8",
            )
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "## SHOT-1\n- Nguồn：EP001-SC001\n\n## SHOT-2\n- Nguồn：EP001-SC002\n",
                encoding="utf-8",
            )
            (episode / edit.CUT_LIST_NAME).write_text(
                "# Danh sách dựng\n\n"
                "- Tỷ lệ khung và tốc độ khung：9:16 · 180×320 · 24fps\n"
                "- Phụ đề：Không\n\n"
                "## CUT-1 · 首镜\n\n"
                "- Nguồn：MOTION-1 · media/1.mp4\n"
                "- Điểm vào：0.00\n- Điểm ra：1.00\n- Thời lượng：1.00\n- Âm thanh：Không\n\n"
                "## CUT-2 · 次镜\n\n"
                "- Nguồn：MOTION-2 · media/2.mp4\n"
                "- Điểm vào：0.00\n- Điểm ra：1.00\n- Thời lượng：1.00\n- Âm thanh：Không\n",
                encoding="utf-8",
            )
            delivery, cuts, _ = edit.parse_cut_list(episode / edit.CUT_LIST_NAME)
            report = edit.render(episode, root, cuts, delivery, burn_subtitles=False)

            def probe_video_stream(path: Path) -> dict:
                return json.loads(
                    subprocess.check_output(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-select_streams",
                            "v:0",
                            "-show_entries",
                            "stream=sample_aspect_ratio,r_frame_rate,avg_frame_rate,time_base,nb_frames",
                            "-of",
                            "json",
                            str(path),
                        ],
                        text=True,
                    )
                )["streams"][0]

            seg1 = probe_video_stream(
                episode / edit.OUTPUT_DIRECTORY / edit.SEGMENT_DIRECTORY / "CUT-1.mp4"
            )
            seg2 = probe_video_stream(
                episode / edit.OUTPUT_DIRECTORY / edit.SEGMENT_DIRECTORY / "CUT-2.mp4"
            )
            final = probe_video_stream(Path(report["Phim hoàn chỉnh"]))

        self.assertEqual(seg1["sample_aspect_ratio"], "1:1")
        self.assertEqual(seg2["sample_aspect_ratio"], "1:1")
        self.assertEqual(final["sample_aspect_ratio"], "1:1")
        self.assertEqual(seg1["r_frame_rate"], "24/1")
        self.assertEqual(seg2["r_frame_rate"], "24/1")
        self.assertEqual(seg1["avg_frame_rate"], "24/1")
        self.assertEqual(seg2["avg_frame_rate"], "24/1")
        self.assertEqual(seg1["time_base"], seg2["time_base"])
        self.assertEqual(int(final["nb_frames"]), 48)


class OverlapContinuityTests(unittest.TestCase):
    def test_overlap_catches_unmarked_cut_overlapping_replay_and_normalizes_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = root / "Tập phim" / "EP001"
            media = episode / "media"
            media.mkdir(parents=True)
            (media / "shared.mp4").write_bytes(b"video")

            cuts = [
                edit.Cut(
                    "CUT-1",
                    "首段",
                    "MOTION-1",
                    "media/shared.mp4",
                    0.0,
                    1.0,
                    1.0,
                    (),
                    {},
                    1,
                ),
                edit.Cut(
                    "CUT-2",
                    "Phát lạiđoạn",
                    "MOTION-1",
                    "media/shared.mp4",
                    0.5,
                    2.0,
                    1.5,
                    (),
                    {},
                    10,
                    replay="高潮Hành động强调Phát lại",
                ),
                edit.Cut(
                    "CUT-3",
                    "同片别名路径未标Phát lại",
                    "MOTION-1",
                    "Tập phim/EP001/media/shared.mp4",
                    1.2,
                    1.9,
                    0.7,
                    (),
                    {},
                    20,
                ),
            ]
            findings = edit._overlap_findings(cuts, episode, root)
            self.assertEqual(len(findings), 1, findings)
            self.assertIn("CUT-2 và CUT-3", findings[0])

    def test_scene_keys_ignore_quoted_scene_mentions_and_accept_markdown_emphasis_and_comments(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            episode = Path(directory)
            (episode / edit.MOTION_DOCUMENT).write_text(
                "<!-- 审阅Ghi chú thêm：旧Phân cảnh SHOT-999 已废弃 -->\n"
                "## MOTION-1 · 首镜\n"
                "* **Phân cảnh**: SHOT-1\n\n"
                "## MOTION-2 · 次镜\n"
                "+ __Phân cảnh__: SHOT-2\n",
                encoding="utf-8",
            )
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "<!--\n## SHOT-999 · 注释草稿\n- Nguồn：EP001-SC099\n-->\n"
                "## SHOT-1 · 首镜\n"
                "- **Nguồn**: EP001-SC001 承接「EP001-SC099」Lời thoại与『B2-SC02』Đạo cụ\n\n"
                "## SHOT-2 · 次镜\n"
                "* _Nguồn_: EP001-SC001\n",
                encoding="utf-8",
            )
            cuts = [
                edit.Cut(f"CUT-{i}", "đoạn", f"MOTION-{i}", "x.mp4", 0, 1, 1, (), {}, 1)
                for i in (1, 2)
            ]
            keys = edit._scene_keys(episode, cuts)
            self.assertEqual(keys, [S1, S1])
            measured = {"CUT-1": stats(90, 40), "CUT-2": stats(130, 40)}
            plan = edit._plan_shot_match(cuts, keys, lambda c: measured[c.cut_id])
            self.assertEqual(set(plan), {"CUT-1", "CUT-2"})

    def test_scene_keys_resolve_group_cuts_and_strip_double_quoted_scene_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            episode = Path(directory)
            (episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1 · \u4e00\n- Phân cảnh：SHOT-1\n\n"
                "## MOTION-2 · 二\n- Phân cảnh：SHOT-2\n\n"
                "## MOTION-3 · 三\n- Phân cảnh：SHOT-3\n\n"
                "## MOTION-4 · 四\n- Phân cảnh：SHOT-MISSING\n\n"
                "## GROUP-SAME · 同场合拍\n- Thành viên：MOTION-1、MOTION-2\n\n"
                "## GROUP-CROSS · 跨场合拍\n- Thành viên：MOTION-1、MOTION-3\n\n"
                "## GROUP-BROKEN · 缺Phân cảnh合拍\n- Thành viên：MOTION-1、MOTION-4\n",
                encoding="utf-8",
            )
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "## SHOT-1 · \u4e00\n"
                '- Nguồn：EP001-SC001 闪回Lời thoại "EP001-SC099" 与 “EP001-SC098”\n\n'
                "## SHOT-2 · 二\n"
                "- Nguồn：EP001-SC001\n\n"
                "## SHOT-3 · 三\n"
                "- Nguồn：EP001-SC002\n",
                encoding="utf-8",
            )
            cuts = [
                edit.Cut("CUT-1", "同场合拍", "GROUP-SAME", "g1.mp4", 0, 2, 2, (), {}, 1),
                edit.Cut("CUT-2", "同场单镜", "MOTION-2", "m2.mp4", 0, 2, 2, (), {}, 2),
                edit.Cut("CUT-3", "跨场合拍", "GROUP-CROSS", "g2.mp4", 0, 2, 2, (), {}, 3),
                edit.Cut("CUT-4", "未解析合拍", "GROUP-BROKEN", "g3.mp4", 0, 2, 2, (), {}, 4),
            ]
            keys = edit._scene_keys(episode, cuts)
            self.assertEqual(keys, [S1, S1, None, None])
            measured = {cut.cut_id: stats(80 + 30 * idx, 35) for idx, cut in enumerate(cuts)}
            plan = edit._plan_shot_match(cuts, keys, lambda c: measured[c.cut_id])
            self.assertEqual(set(plan), {"CUT-1", "CUT-2"})


if __name__ == "__main__":
    unittest.main()
