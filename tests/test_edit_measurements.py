import contextlib
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tests.media_require import has_ffmpeg


SCRIPT = Path(__file__).resolve().parents[1] / "skills/short-drama-edit/scripts/edit_tool.py"
SPEC = importlib.util.spec_from_file_location("edit_measurements", SCRIPT)
assert SPEC and SPEC.loader
edit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(edit)


class EditMeasurementsTests(unittest.TestCase):
    def test_checks_reject_mixed_dimensions_or_fps_before_rendering(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cuts = [edit.Cut(f"CUT-{i}", "shot", f"MOTION-{i}", f"{i}.mp4",
                             0, 2, 2, (), {}, i) for i in (1, 2)]
            (root / edit.MOTION_DOCUMENT).write_text("## MOTION-1\n\n## MOTION-2\n")
            for i in (1, 2):
                (root / f"{i}.mp4").touch()
            first = {"width": 1344, "height": 768, "fps": 24, "duration": 5}
            cases = (
                ({}, 0, 0),
                ({"width": 1282, "height": 718}, 0, 1),
                ({"fps": 30}, 0, 1),
                ({"width": 768, "height": 1344}, 1, 0),
            )
            for changes, expected_findings, expected_notices in cases:
                with self.subTest(changes=changes), patch.object(
                    edit, "probe_stream", side_effect=[first, {**first, **changes}]
                ):
                    findings, notices = edit._inspect_cuts(root, cuts, root, probe=True)
                self.assertEqual(len(findings), expected_findings, findings)
                self.assertEqual(len(notices), expected_notices, notices)

    def test_a_tolerance_written_on_the_loudness_line_keeps_its_target(self):
        for line in (
            "- Độ lớn âm thanh bàn giao：-16 LUFS",
            "- Độ lớn âm thanh bàn giao：-16 LUFS（容差 ±0.5 LU，真峰 ≤ -2 dBTP）",
            "- Độ lớn âm thanh bàn giao：-16 LUFS（容差 ±1.5 LU，创作者已接受）",
        ):
            with self.subTest(line=line):
                self.assertEqual(edit._parse_delivery([line]).loudness_lufs, -16.0)

    def test_omission_requires_exact_id_and_nonempty_reason(self):
        known = {"MOTION-EP001-001"}
        for note in (
            "MOTION-EP001-0010（Lý do：重复）",
            "MOTION-EP001-002（Lý do：已用 MOTION-EP001-001）",
            "MOTION-EP001-001",
            "MOTION-EP001-001（Lý do： ）",
        ):
            with self.subTest(note=note):
                self.assertTrue(edit._unaccounted_shots(known, [], [note]))
        self.assertEqual(
            edit._unaccounted_shots(known, [], ["MOTION-EP001-001（Lý do：重复信息）"]), []
        )
        self.assertEqual(
            edit._unaccounted_shots(known, [SimpleNamespace(motion=next(iter(known)))], []), []
        )

    def test_colour_observations_follow_current_cuts_and_report_missing_media(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            segments = root / edit.SEGMENT_DIRECTORY
            segments.mkdir()
            for name in ("DAY", "NIGHT", "STALE"):
                (segments / f"{name}.mp4").touch()
            cuts = [SimpleNamespace(cut_id=name) for name in ("NIGHT", "MISSING", "DAY")]
            with patch.object(edit, "_segment_colour", side_effect=[(30, 20), (180, -10)]) as measure:
                rows = edit._segment_colours("ffmpeg", root, cuts)
            self.assertEqual([c.args[1].stem for c in measure.call_args_list], ["NIGHT", "DAY"])
            self.assertEqual(rows, [
                {"Đoạn": "NIGHT.mp4", "Độ sáng trung bình": 30, "Kênh xanh dương trừ kênh đỏ": 20},
                {"Đoạn": "MISSING.mp4", "Phép đo": "Chưa đo（Thiếu hoặc không thể đọc được）"},
                {"Đoạn": "DAY.mp4", "Độ sáng trung bình": 180, "Kênh xanh dương trừ kênh đỏ": -10},
            ])

    def test_unreadable_colour_sample_is_not_silently_dropped(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / edit.SEGMENT_DIRECTORY).mkdir()
            (root / edit.SEGMENT_DIRECTORY / "BROKEN.mp4").touch()
            with patch.object(edit, "_segment_colour", return_value=None):
                rows = edit._segment_colours("ffmpeg", root, [SimpleNamespace(cut_id="BROKEN")])
            self.assertEqual(rows, [{"Đoạn": "BROKEN.mp4", "Phép đo": "Chưa đo（Thiếu hoặc không thể đọc được）"}])


STORYBOARD = "## SHOT-1 · 甲\n- Nguồn：EP001-SC001\n\n## SHOT-2 · 乙\n- Nguồn：EP001-SC001\n"
S1, S2 = ("EP001-SC001",), ("EP001-SC002",)
SPEC_LINE = "- Tỷ lệ khung và tốc độ khung：180×320 · 24fps\n"
EXCUSE_TWO = "- Cú máy không dùng：SHOT-2（Lý do：叙事Lý do lựa chọn）\n"


def still_block(number, source, extra=(), *, start=0.0, end=2.0):
    return (
        f"## CUT-{number} · đoạn\n\n- Nguồn：{source}\n"
        f"- Điểm vào：{start:.2f}\n- Điểm ra：{end:.2f}\n- Thời lượng：{end - start:.2f}\n"
        "- Lý do lựa chọn：Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n- Âm thanh：Lồng tiếng\n"
        + "".join(f"{line}\n" for line in extra) + "\n"
    )


class StillProject:
    """An episode whose cuts are keyframes; every file named below exists, empty."""

    def __init__(self, root: Path):
        self.root = root
        self.episode = root / "Tập phim" / "EP001"
        (self.episode / "media").mkdir(parents=True)
        (self.episode / edit.STORYBOARD_DOCUMENT).write_text(STORYBOARD, encoding="utf-8")
        for name in ("1.png", "2.jpg", "1.mp4", "line.wav", "reply.wav"):
            (self.episode / "media" / name).write_bytes(b"")

    def write(self, *blocks, head=SPEC_LINE):
        (self.episode / edit.CUT_LIST_NAME).write_text(
            "# Danh sách dựng\n\n" + head + "\n" + "".join(blocks), encoding="utf-8"
        )

    def parse(self):
        return edit.parse_cut_list(self.episode / edit.CUT_LIST_NAME)

    def findings(self, *, sounds=None, partial=False):
        delivery, cuts, unused = self.parse()
        if sounds is None:
            return edit.check_cuts(self.episode, cuts, self.root, probe=False,
                                   unused=unused, delivery=delivery, partial=partial)
        # The only media fact the voice rules need is where each file is audible.
        with patch.object(edit, "probe_stream", return_value={}), patch.object(
            edit, "probe_audible", side_effect=lambda media: sounds[media.name]
        ):
            return edit.check_cuts(self.episode, cuts, self.root, probe=True,
                                   unused=unused, delivery=delivery, partial=partial)

    def notices(self, *, sounds=None, partial=False):
        delivery, cuts, unused = self.parse()
        if sounds is None:
            return edit.collect_notices(self.episode, cuts, self.root, probe=False,
                                        unused=unused, delivery=delivery, partial=partial)
        with patch.object(edit, "probe_stream", return_value={}), patch.object(
            edit, "probe_audible", side_effect=lambda media: sounds[media.name]
        ):
            return edit.collect_notices(self.episode, cuts, self.root, probe=True,
                                        unused=unused, delivery=delivery, partial=partial)


class StillCutParsingTests(unittest.TestCase):
    def test_keyframe_sources_moves_and_voice_lines_parse(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(
                still_block(1, "SHOT-1 · media/1.png", [
                    "- Chuyển động máy：Tiến máy 8%",
                    "- Lồng tiếng 1：0.20 media/line.wav（Độ lợi：-3）",
                    "- Lồng tiếng 2：1.20 media/reply.wav",
                ]),
                still_block(2, "IMG-A · media/2.jpg"),
                still_block(3, "MOTION-3 · media/1.mp4", ["- Lồng tiếng：0.50 media/line.wav"]),
            )
            _, cuts, _ = project.parse()
        self.assertEqual([cut.still for cut in cuts], [True, True, False])
        self.assertEqual(cuts[0].move, edit.CameraMove("Tiến máy", 8))
        self.assertEqual(cuts[1].move, edit.CameraMove("Cố định", 0))
        self.assertIsNone(cuts[2].move)
        self.assertEqual(cuts[0].voices, (edit.Voice(0.2, "media/line.wav", -3.0),
                                          edit.Voice(1.2, "media/reply.wav", 0.0)))
        # Post-dubbing a video cut is allowed; it is mixed over the original sound.
        self.assertEqual(cuts[2].voices, (edit.Voice(0.5, "media/line.wav", 0.0),))

    def test_malformed_still_lines_are_refused_at_parse(self):
        refused = {
            "video id on an image": ("MOTION-1 · media/1.png", []),
            "still id on a video": ("SHOT-1 · media/1.mp4", []),
            "move on a video cut": ("MOTION-1 · media/1.mp4", ["- Chuyển động máy：Tiến máy 8%"]),
            "move too far": ("SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 31%"]),
            "move of nothing": ("SHOT-1 · media/1.png", ["- Chuyển động máy：Trượt trái 0%"]),
            "unknown move": ("SHOT-1 · media/1.png", ["- Chuyển động máy：旋转 10%"]),
            "move without amount": ("SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy"]),
            "rate of nothing": ("SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 0%/giây"]),
            "rate too fast": ("SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 12%/giây"]),
            "rate per minute": ("SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 2.5%/分"]),
            "bed as a window": ("SHOT-1 · media/1.png", ["- Âm thanh môi trường：0.00-2.00 media/line.wav"]),
            "voice as a window": ("SHOT-1 · media/1.png", ["- Lồng tiếng：0.20-1.40 media/line.wav"]),
            "voice gain too loud": ("SHOT-1 · media/1.png", ["- Lồng tiếng：0.20 media/line.wav（Độ lợi：+9）"]),
            "voice plain and numbered": ("SHOT-1 · media/1.png", [
                "- Lồng tiếng：0.20 media/line.wav", "- Lồng tiếng 1：1.20 media/reply.wav"]),
            "voice written twice": ("SHOT-1 · media/1.png", [
                "- Lồng tiếng：0.20 media/line.wav", "- Lồng tiếng：1.20 media/reply.wav"]),
        }
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for name, (source, extra) in refused.items():
                with self.subTest(name):
                    project.write(still_block(1, source, extra))
                    with self.assertRaises(edit.EditError):
                        project.parse()


class StillCutCheckTests(unittest.TestCase):
    def test_effect_offset_must_leave_some_source_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for offset, refused in ((2, True), (1, True), (0.99, False)):
                with self.subTest(offset=offset):
                    project.write(
                        still_block(1, "SHOT-1 · media/1.png", [
                            f"- Hiệu ứng âm thanh：0.00-2.00 media/line.wav（Điểm đầu：{offset}）"]),
                        still_block(2, "SHOT-2 · media/2.jpg"),
                    )
                    delivery, cuts, unused = project.parse()
                    with patch.object(edit, "probe_duration", return_value=1), patch.object(
                        edit, "probe_stream", return_value={}
                    ), patch.object(edit, "probe_audio", return_value=(48000, "stereo")):
                        findings = edit.check_cuts(project.episode, cuts, project.root,
                                                   probe=True, unused=unused, delivery=delivery)
                    self.assertEqual(bool(findings), refused, findings)
                    if refused:
                        self.assertTrue(any("Điểm bắt đầu hiệu ứng âm thanh" in item for item in findings), findings)

    def test_a_still_starts_at_zero_lasts_long_enough_and_needs_a_delivery_frame(self):
        cases = {
            "late in-point": (still_block(1, "SHOT-1 · media/1.png", start=0.5, end=2.0), SPEC_LINE),
            "sub-two-frame": (still_block(1, "SHOT-1 · media/1.png", end=0.04), SPEC_LINE),
            "no frame to draw at": (still_block(1, "SHOT-1 · media/1.png"), ""),
        }
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for name, (block, head) in cases.items():
                with self.subTest(name):
                    project.write(block, head=head + EXCUSE_TWO)
                    self.assertEqual(len(project.findings()), 1, project.findings())
            project.write(still_block(1, "SHOT-1 · media/1.png", end=0.3), head=SPEC_LINE + EXCUSE_TWO)
            self.assertEqual(project.findings(), [])
            self.assertEqual(len(project.notices()), 1, project.notices())
            project.write(still_block(1, "SHOT-1 · media/1.png", end=0.5), head=SPEC_LINE + EXCUSE_TWO)
            self.assertEqual(project.findings(), [])
            self.assertEqual(project.notices(), [])

    def test_ids_resolve_in_their_own_documents(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-9 · media/1.png"), head=SPEC_LINE + EXCUSE_TWO)
            findings = project.findings()
            self.assertTrue(any("SHOT-9" in f and edit.STORYBOARD_DOCUMENT in f for f in findings))
            project.write(still_block(1, "IMG-A · media/1.png"))
            self.assertTrue(any(edit.IMAGE_DOCUMENT in f for f in project.findings()),
                            "Prompt ảnh不存在时必须报无法核对")
            (project.episode / edit.IMAGE_DOCUMENT).write_text("## IMG-A · 甲\n", encoding="utf-8")
            self.assertEqual(project.findings(), [])
            project.write(still_block(1, "IMG-B · media/1.png"))
            self.assertEqual(len(project.findings()), 1)

    def test_every_storyboard_shot_is_in_the_film_or_excused_once_one_is_used_as_a_still(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png"))
            (missing,) = project.findings()
            self.assertIn("SHOT-2", missing)
            project.write(still_block(1, "SHOT-1 · media/1.png"), head=SPEC_LINE + EXCUSE_TWO)
            self.assertEqual(project.findings(), [])
            # Image-prompt stills name no storyboard shot, so none is owed.
            (project.episode / edit.IMAGE_DOCUMENT).write_text("## IMG-A · 甲\n", encoding="utf-8")
            project.write(still_block(1, "IMG-A · media/1.png"))
            self.assertEqual(project.findings(), [])

    def test_a_mixed_list_counts_each_shot_once_however_it_reached_the_film(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            (project.episode / edit.STORYBOARD_DOCUMENT).write_text(
                STORYBOARD + "\n## SHOT-3 · 丙\n- Nguồn：EP001-SC001\n", encoding="utf-8")
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n\n"
                "## MOTION-3\n- Phân cảnh：SHOT-3\n", encoding="utf-8")
            # SHOT-1 is in as video; SHOT-2 as a still in place of its video.
            blocks = (still_block(1, "MOTION-1 · media/1.mp4"), still_block(2, "SHOT-2 · media/2.jpg"))
            project.write(*blocks)
            findings = project.findings()
            self.assertEqual(len(findings), 2, findings)
            self.assertTrue("MOTION-3" in findings[0] and "SHOT-3" in findings[1], findings)
            # An excused video excuses its shot too; an excused shot leaves its video owed.
            for excused, remaining in (("MOTION-3", 0), ("SHOT-3", 1)):
                with self.subTest(excused):
                    project.write(*blocks, head=SPEC_LINE + f"- Cú máy không dùng：{excused}（Lý do：叙事Lý do lựa chọn）\n")
                    self.assertEqual(len(project.findings()), remaining, project.findings())

    def test_a_video_only_list_is_held_to_video_prompts_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n", encoding="utf-8")
            project.write(still_block(1, "MOTION-1 · media/1.mp4"), head="")
            # SHOT-2 has no video prompt and no still: not this list's concern.
            self.assertEqual(project.findings(), [])

    def test_video_beside_stills_must_match_the_delivery_frame(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n", encoding="utf-8")
            project.write(still_block(1, "MOTION-1 · media/1.mp4"), still_block(2, "SHOT-2 · media/2.jpg"))
            delivery, cuts, unused = project.parse()
            cases = (
                ({"width": 180, "height": 320, "fps": 24.0}, 0, 0),
                ({"width": 1080, "height": 1920, "fps": 24.0}, 0, 1),
                ({"width": 1920, "height": 1080, "fps": 24.0}, 1, 0),
            )
            for video, expected_findings, expected_notices in cases:
                with self.subTest(video), patch.object(
                    edit, "probe_stream", return_value={**video, "duration": 5.0}
                ):
                    findings, notices = edit._inspect_cuts(
                        project.episode, cuts, project.root, probe=True,
                        unused=unused, delivery=delivery,
                    )
                self.assertEqual(len(findings), expected_findings, findings)
                self.assertEqual(len(notices), expected_notices, notices)

    def test_a_move_can_be_written_as_a_speed_and_is_held_to_its_reach(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 2.5%/giây"]),
                          still_block(2, "SHOT-2 · media/2.jpg", ["- Chuyển động máy：Trượt phải 1.2％／giây"]))
            _, cuts, _ = project.parse()
            self.assertEqual([cut.move for cut in cuts],
                             [edit.CameraMove("Tiến máy", 0, 2.5), edit.CameraMove("Trượt phải", 0, 1.2)])
            self.assertEqual(project.findings(), [])
            # 10%/s over a 4 s cut is a 40% push: past the 30% a still can take.
            project.write(still_block(1, "SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 10%/giây"], end=4.0),
                          head=SPEC_LINE + EXCUSE_TWO)
            (finding,) = project.findings()
            self.assertIn("40%", finding)

    def test_a_move_ramps_only_where_it_starts_or_stops_from_rest(self):
        def cut(move, cut_id):
            return edit.Cut(cut_id, "đoạn", "SHOT-1", "a.png", 0.0, 2.0, 2.0, (), {}, 1, move=move)

        rate = lambda kind: edit.CameraMove(kind, 0, 2.5)  # noqa: E731
        cuts = [
            cut(rate("Tiến máy"), "A"), cut(rate("Tiến máy"), "B"),    # one move through the cut
            cut(rate("Trượt trái"), "C"),                            # another direction
            cut(edit.CameraMove("Tiến máy", 5), "D"),              # the distance form eases both ends
            cut(edit.CameraMove(), "E"),                       # held
            cut(rate("Tiến máy"), "F"), cut(rate("Tiến máy"), "G"),    # F ends a scene, G starts the next
            cut(rate("Tiến máy"), "H"),                            # no scene known
        ]
        scenes = [S1, S1, S1, S1, S1, S1, S2, None]
        self.assertEqual(edit._move_ease(cuts, scenes), [
            (True, False), (False, True), (True, True), (True, True), (True, True),
            (True, True), (True, True), (True, True),
        ])

    def test_speed_jumps_and_reversals_inside_a_scene_are_noticed_not_refused(self):
        def cut(move, cut_id):
            return edit.Cut(cut_id, "đoạn", "SHOT-1", "a.png", 0.0, 2.0, 2.0, (), {}, 1, move=move)

        rate = lambda kind, speed=2.5: edit.CameraMove(kind, 0, speed)  # noqa: E731
        cases = {
            "steady": ([rate("Tiến máy"), rate("Tiến máy", 3.0)], [S1, S1], 0),
            "percent at the same speed": ([edit.CameraMove("Tiến máy", 5), rate("Tiến máy")], [S1, S1], 0),
            "speed jump": ([rate("Tiến máy"), rate("Tiến máy", 4.0)], [S1, S1], 1),
            "push then pull": ([rate("Tiến máy"), rate("Lùi máy")], [S1, S1], 1),
            "left then right": ([edit.CameraMove("Trượt trái", 5), edit.CameraMove("Trượt phải", 5)], [S1, S1], 1),
            "across a scene change": ([rate("Tiến máy"), rate("Lùi máy", 6.0)], [S1, S2], 0),
            "held between": ([rate("Tiến máy"), edit.CameraMove(), rate("Lùi máy")], [S1, S1, S1], 0),
        }
        for name, (moves, scenes, expected) in cases.items():
            with self.subTest(name):
                cuts = [cut(move, f"CUT-{i}") for i, move in enumerate(moves, start=1)]
                notices = edit.move_notices(cuts, scenes, [2.0] * len(cuts))
                self.assertEqual(len(notices), expected, notices)
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 2%/giây"]),
                          still_block(2, "SHOT-2 · media/2.jpg", ["- Chuyển động máy：Tiến máy 4%/giây"]))
            argv = ["check", str(project.episode), "--project-root", str(project.root)]
            with patch.object(edit, "_which", return_value=None), patch.object(edit, "_emit") as emit:
                self.assertEqual(edit.main(argv), 0, "提醒不挡渲染")
            payload = emit.call_args.args[0]
            self.assertEqual((payload["findings"], len(payload["Lưu ý"])), ([], 1))

    def test_a_room_bed_runs_from_its_line_to_the_next_one(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(
                still_block(1, "SHOT-1 · media/1.png", ["- Âm thanh môi trường：media/line.wav"]),
                still_block(2, "SHOT-2 · media/2.jpg"),
                still_block(3, "SHOT-1 · media/1.png", ["- Âm thanh môi trường：-0.40 media/reply.wav（Độ lợi：+3）"]),
                still_block(4, "SHOT-2 · media/2.jpg", ["- Âm thanh môi trường：0.50 Không"]),
            )
            _, cuts, _ = project.parse()
            self.assertEqual([cut.bed for cut in cuts], [
                edit.Bed(0.0, "media/line.wav"), None, edit.Bed(-0.4, "media/reply.wav", 3.0), edit.Bed(0.5, None),
            ])
            self.assertEqual(project.findings(), [])
            beds = edit._placed_beds(cuts, [2.0] * 4)
            # The office runs to CUT-3's start; the next room comes in 0.4 s under it and stops at 6.5 s.
            self.assertEqual([(b.path, round(b.start, 2), round(b.start + b.duration, 2), b.loop) for b in beds],
                             [("media/line.wav", 0.0, 4.0, True), ("media/reply.wav", 3.6, 6.5, True)])
            for name, block in {
                "first cut reaching back": still_block(1, "SHOT-1 · media/1.png", ["- Âm thanh môi trường：-0.20 media/line.wav"]),
                "missing file": still_block(1, "SHOT-1 · media/1.png", ["- Âm thanh môi trường：media/none.wav"]),
            }.items():
                with self.subTest(name):
                    project.write(block, head=SPEC_LINE + EXCUSE_TWO)
                    self.assertEqual(len(project.findings()), 1, project.findings())

    def test_one_keyframe_may_serve_several_cuts(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png"), still_block(2, "SHOT-2 · media/1.png"),
                          still_block(3, "SHOT-1 · media/1.png"))
            self.assertEqual(project.findings(), [])

    def test_an_odd_delivery_size_is_refused_when_stills_are_drawn_at_it(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            blocks = (still_block(1, "SHOT-1 · media/1.png"), still_block(2, "SHOT-2 · media/2.jpg"))
            project.write(*blocks, head="- Tỷ lệ khung và tốc độ khung：181×321 · 24fps\n")
            (odd,) = project.findings()
            self.assertIn("181×321", odd)
            project.write(*blocks, head="- Tỷ lệ khung và tốc độ khung：182×322 · 24fps\n")
            self.assertEqual(project.findings(), [])

    def test_odd_dimensions_and_missing_fps_aspect_mismatches_are_caught_on_video_cuts(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            (project.episode / "media" / "1.mp4").write_bytes(b"")
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n",
                encoding="utf-8",
            )
            video_cut = still_block(1, "MOTION-1 · media/1.mp4")

            # Odd delivery frame_size on video-only cuts (no stills) fails check.
            project.write(video_cut, head="- Tỷ lệ khung và tốc độ khung：1081×1920 · 24fps\n- Cú máy không dùng：MOTION-2（Lý do：叙事Lý do lựa chọn——删减）\n")
            delivery, cuts, unused = project.parse()
            with patch.object(edit, "probe_stream", return_value={"width": 1081, "height": 1920, "fps": 24.0, "duration": 3.0}):
                findings = edit.check_cuts(
                    project.episode, cuts, project.root, probe=True, unused=unused, delivery=delivery, listen=False
                )
            self.assertTrue(any("1081×1920" in item and "cạnh lẻ" in item for item in findings), findings)

            # No delivery frame_size, but first video clip has an odd dimension.
            project.write(video_cut, head="- Cú máy không dùng：MOTION-2（Lý do：叙事Lý do lựa chọn——删减）\n")
            delivery, cuts, unused = project.parse()
            with patch.object(edit, "probe_stream", return_value={"width": 721, "height": 1280, "fps": 24.0, "duration": 3.0}):
                findings = edit.check_cuts(
                    project.episode, cuts, project.root, probe=True, unused=unused, delivery=delivery, listen=False
                )
            self.assertTrue(any("721×1280" in item and "cạnh lẻ" in item for item in findings), findings)

            # Delivery states 1920×1080 WITHOUT fps: 9:16 portrait clip is rejected; 16:9 1280×720 clip is a notice.
            project.write(video_cut, head="- Tỷ lệ khung và tốc độ khung：1920×1080\n- Cú máy không dùng：MOTION-2（Lý do：叙事Lý do lựa chọn——删减）\n")
            delivery, cuts, unused = project.parse()
            with patch.object(edit, "probe_stream", return_value={"width": 1080, "height": 1920, "fps": 24.0, "duration": 3.0}):
                findings, notices = edit._inspect_cuts(
                    project.episode, cuts, project.root, probe=True, unused=unused, delivery=delivery, listen=False
                )
            self.assertTrue(any("Tỷ lệ khung hình" in item and "1920×1080" in item for item in findings), findings)
            self.assertEqual(notices, [])

            with patch.object(edit, "probe_stream", return_value={"width": 1280, "height": 720, "fps": 24.0, "duration": 3.0}):
                findings, notices = edit._inspect_cuts(
                    project.episode, cuts, project.root, probe=True, unused=unused, delivery=delivery, listen=False
                )
            self.assertEqual(findings, [])
            self.assertEqual(len(notices), 1)

    def test_voice_overlap_tag_is_bidirectional_even_when_tts_silence_swaps_onset(self):
        sounds = {
            "line.wav": edit.Audible(1.4, 0.2, 1.2),
            "slow_lead.wav": edit.Audible(2.0, 0.60, 1.80),
            "fast_lead.wav": edit.Audible(1.6, 0.05, 1.50),
        }
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for extra_audio in ("slow_lead.wav", "fast_lead.wav"):
                (project.episode / "media" / extra_audio).write_bytes(b"")
            # Tagging Chồng âm on the earlier cut's voice permits overlap with the un-tagged reply.
            project.write(
                still_block(1, "SHOT-1 · media/1.png", ["- Lồng tiếng：1.50 media/line.wav（Chồng âm）"]),
                still_block(2, "SHOT-2 · media/2.jpg", ["- Lồng tiếng：-0.10 media/line.wav"]),
            )
            self.assertEqual(project.findings(sounds=sounds), [])
            self.assertEqual(len(project.notices(sounds=sounds)), 1)

            # Leading TTS silence causes voice 2 (0.20 + 0.05 = 0.25s) to start speaking before
            # voice 1 (0.00 + 0.60 = 0.60s); tagging Chồng âm on either line still permits the overlap.
            for lines in (
                ["- Lồng tiếng 1：0.00 media/slow_lead.wav（Chồng âm）", "- Lồng tiếng 2：0.20 media/fast_lead.wav"],
                ["- Lồng tiếng 1：0.00 media/slow_lead.wav", "- Lồng tiếng 2：0.20 media/fast_lead.wav（Chồng âm）"],
            ):
                with self.subTest(lines=lines):
                    project.write(
                        still_block(1, "SHOT-1 · media/1.png", lines),
                        still_block(2, "SHOT-2 · media/2.jpg"),
                    )
                    self.assertEqual(project.findings(sounds=sounds), [])
                    self.assertEqual(len(project.notices(sounds=sounds)), 1)

    def test_partial_mode_turns_unaccounted_shots_into_notices_but_still_rejects_missing_media(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png"), head=SPEC_LINE)
            delivery, cuts, unused = project.parse()
            findings, notices = edit._inspect_cuts(
                project.episode, cuts, project.root, probe=False, unused=unused, delivery=delivery, partial=True
            )
            self.assertEqual(findings, [])
            self.assertTrue(any("SHOT-2" in item for item in notices), notices)

            project.write(still_block(1, "SHOT-1 · media/missing.png"), head=SPEC_LINE)
            delivery, cuts, unused = project.parse()
            findings, notices = edit._inspect_cuts(
                project.episode, cuts, project.root, probe=False, unused=unused, delivery=delivery, partial=True
            )
            self.assertEqual(len(findings), 1, findings)
            self.assertIn("media/missing.png", findings[0])

    def test_media_outside_the_project_is_not_read(self):
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory) / "outside"
            outside.mkdir()
            (outside / "x.png").write_bytes(b"")
            (outside / "x.wav").write_bytes(b"")
            project = StillProject(Path(directory) / "project")
            cases = {
                "picture up and out": still_block(1, "SHOT-1 · ../../../outside/x.png"),
                "picture by absolute path": still_block(1, f"SHOT-1 · {outside / 'x.png'}"),
                "voice up and out": still_block(1, "SHOT-1 · media/1.png", ["- Lồng tiếng：0.20 ../../../outside/x.wav"]),
            }
            for name, block in cases.items():
                with self.subTest(name):
                    project.write(block, head=SPEC_LINE + EXCUSE_TWO)
                    (finding,) = project.findings()
                    self.assertIn("không nằm trong thư mục dự án", finding)
            project.write(still_block(1, "SHOT-1 · Tập phim/EP001/media/1.png"), head=SPEC_LINE + EXCUSE_TWO)
            self.assertEqual(project.findings(), [], "项目根下的相对路径照常可用")

    def test_without_ffmpeg_the_voice_checks_are_reported_unmeasured(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png", ["- Lồng tiếng：0.20 media/line.wav"]),
                          head=SPEC_LINE + EXCUSE_TWO)
            argv = ["check", str(project.episode), "--project-root", str(project.root)]
            for tools, unmeasured in (({"ffprobe"}, ["Lồng tiếng"]), (set(), ["Khoảng", "Lồng tiếng"])):
                with self.subTest(tools=tools), patch.object(
                    edit, "_which", side_effect=lambda name, tools=tools: name if name in tools else None
                ), patch.object(edit, "probe_stream", return_value={}), patch.object(edit, "_emit") as emit:
                    self.assertEqual(edit.main(argv), 0)
                payload = emit.call_args.args[0]
                self.assertEqual(payload["findings"], [])
                self.assertEqual([next(label for label in unmeasured if item.startswith(label)) for item in payload["Chưa đo"]], unmeasured)

    def test_voice_lines_are_held_to_the_film_not_to_their_cut(self):
        # Two 2-second stills, a 4-second film. line.wav is heard 0.2-1.2 of
        # its 1.4 s; reply.wav 0.2-0.5 of its 0.8 s.
        sounds = {"line.wav": edit.Audible(1.4, 0.2, 1.2), "reply.wav": edit.Audible(0.8, 0.2, 0.5)}
        cases = {
            "runs on over the next cut": ([" Lồng tiếng：1.50 media/line.wav"], [], 0, 0),
            "is still talking when the film ends": ([], [" Lồng tiếng：1.20 media/line.wav"], 1, 0),
            "only its silent tail passes the end": ([], [" Lồng tiếng：0.80 media/line.wav"], 0, 0),
            "short tail overlap (<0.5s) becomes a notice": (
                [" Lồng tiếng：1.50 media/line.wav"], [" Lồng tiếng：0.30 media/reply.wav"], 0, 1),
            "long overlap (>=0.5s) without tag is refused": (
                [" Lồng tiếng：1.50 media/line.wav"], [" Lồng tiếng：-0.10 media/line.wav"], 1, 0),
            "long overlap (>=0.5s) marked Chồng âm becomes a notice": (
                [" Lồng tiếng：1.50 media/line.wav"], [" Lồng tiếng：-0.10 media/line.wav（Chồng âm）"], 0, 1),
            "sits tight where only the silences overlap": (
                [" Lồng tiếng 1：0.00 media/line.wav", " Lồng tiếng 2：1.00 media/reply.wav"], [], 0, 0),
            "starts over the previous cut (J-cut)": ([], [" Lồng tiếng：-0.50 media/reply.wav"], 0, 0),
            "reaches back past the previous cut": ([], [" Lồng tiếng：-2.50 media/reply.wav"], 1, 0),
            "reaches back from the first cut": ([" Lồng tiếng：-0.20 media/reply.wav"], [], 1, 0),
            "starts after its cut": ([" Lồng tiếng：2.10 media/reply.wav"], [], 1, 0),
            "short in-point overlap (<0.5s) becomes a notice": (
                [" Lồng tiếng 1：0.00 media/line.wav", " Lồng tiếng 2：1.00 media/line.wav（Điểm đầu：0.20）"], [], 0, 1),
            "long in-point overlap (>=0.5s) is refused": (
                [" Lồng tiếng 1：0.00 media/line.wav", " Lồng tiếng 2：0.50 media/line.wav（Điểm đầu：0.20）"], [], 1, 0),
            "starts past everything audible": ([" Lồng tiếng：0.00 media/line.wav（Điểm đầu：1.30）"], [], 1, 0),
        }
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for name, (first, second, expected_findings, expected_notices) in cases.items():
                with self.subTest(name):
                    project.write(
                        still_block(1, "SHOT-1 · media/1.png", ["-" + line for line in first]),
                        still_block(2, "SHOT-2 · media/2.jpg", ["-" + line for line in second]),
                    )
                    findings = project.findings(sounds=sounds)
                    notices = project.notices(sounds=sounds)
                    self.assertEqual(len(findings), expected_findings, findings)
                    self.assertEqual(len(notices), expected_notices, notices)
            project.write(still_block(1, "SHOT-1 · media/1.png", ["- Lồng tiếng：0.20 media/none.wav"]),
                          head=SPEC_LINE + EXCUSE_TWO)
            self.assertEqual(len(project.findings()), 1, "缺Lồng tiếng文件必须报")

    def test_a_cross_cut_subtitle_ends_with_its_voice_when_the_cut_rounds_to_the_frame(self):
        # 0.52 s at 24 fps is 12 frames, 0.50 s. The line and its subtitle both run 5 s from there.
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(
                still_block(1, "SHOT-1 · media/1.png",
                            ["- Lồng tiếng：0.00 media/line.wav", "- Phụ đề 1：0.00-5.00 可我不懂Nhạc"], end=0.52),
                still_block(2, "SHOT-2 · media/2.jpg", end=6.0),
            )
            delivery, cuts, _ = project.parse()
            spans = edit._film_spans(cuts, delivery.fps)
            self.assertEqual(spans, [0.5, 6.0])
            (cue,) = edit._subtitle_cues(cuts, spans)
            ((_, voice_end, _, _),) = edit._voice_spans(
                cuts, {"media/line.wav": edit.Audible(5.0, 0.0, 5.0)}, spans)
            self.assertAlmostEqual(cue[1], 5.0)
            self.assertAlmostEqual(cue[1], voice_end)
            self.assertEqual(project.findings(sounds={"line.wav": edit.Audible(5.0, 0.0, 5.0)}), [])

    def test_the_film_end_is_where_the_rounded_cuts_end(self):
        # Ten 0.52 s stills: 5.0 s of film at 24 fps (12 frames each), 5.2 s at 25 fps (13 frames).
        blocks = [still_block(n, "SHOT-1 · media/1.png", ["- Lồng tiếng：0.00 media/line.wav"] if n == 1 else [],
                              end=0.52) for n in range(1, 11)]
        sounds = {"line.wav": edit.Audible(5.2, 0.0, 5.2)}
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for rate, expected in ((24, 1), (25, 0)):
                with self.subTest(fps=rate):
                    project.write(*blocks, head=f"- Tỷ lệ khung và tốc độ khung：180×320 · {rate}fps\n" + EXCUSE_TWO)
                    findings = project.findings(sounds=sounds)
                    self.assertEqual(len(findings), expected, findings)

    def test_a_subtitle_may_cross_its_cut_but_not_the_film_end_or_another_subtitle(self):
        cases = {
            "runs on over the next cut": (["- Phụ đề 1：1.50-2.80 可我不懂Nhạc"], ["- Phụ đề：Không"], 0),
            "runs past the film end": ([], ["- Phụ đề 1：1.50-2.20 可我不懂Nhạc"], 1),
            "starts after its own cut": (["- Phụ đề 1：2.10-2.80 可我不懂Nhạc"], [], 1),
            "meets the next cut's subtitle": (
                ["- Phụ đề 1：1.50-2.80 可我不懂Nhạc"], ["- Phụ đề 1：0.50-1.00 五天？够了"], 1),
            "meets a whole-cut subtitle": (["- Phụ đề 1：1.50-2.80 可我不懂Nhạc"], ["- Phụ đề：五天？够了"], 1),
            "hands over cleanly": (
                ["- Phụ đề 1：1.50-2.80 可我不懂Nhạc"], ["- Phụ đề 1：0.80-1.60 五天？够了"], 0),
        }
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            for name, (first, second, expected) in cases.items():
                with self.subTest(name):
                    project.write(still_block(1, "SHOT-1 · media/1.png", first),
                                  still_block(2, "SHOT-2 · media/2.jpg", second))
                    self.assertEqual(len(project.findings()), expected, project.findings())

    def test_sound_lines_take_an_in_point_and_a_gain_in_either_order(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(still_block(1, "SHOT-1 · media/1.png", [
                "- Lồng tiếng：0.20 media/line.wav（Điểm đầu：0.15；Độ lợi：-3 dB）",
                "- Hiệu ứng âm thanh：0.00-0.60 media/reply.wav（Độ lợi：+2；Điểm đầu：1.40）",
            ]), head=SPEC_LINE + EXCUSE_TWO)
            _, cuts, _ = project.parse()
            self.assertEqual(cuts[0].voices, (edit.Voice(0.2, "media/line.wav", -3.0, 0.15),))
            self.assertEqual(cuts[0].sound_effects, (edit.SoundEffect(0.0, 0.6, "media/reply.wav", 2.0, 1.4),))
            for refused in ("（Điểm đầu：-1）", "（Điểm đầu：1；Điểm đầu：2）", "（Điểm đầu：1 dB）", "（Độ lợi：-50）",
                            "（Điểm đầu：1，Độ lợi：2）"):
                with self.subTest(refused):
                    project.write(still_block(1, "SHOT-1 · media/1.png", [
                        f"- Lồng tiếng：0.20 media/line.wav{refused}"]))
                    with self.assertRaises(edit.EditError):
                        project.parse()

    def test_the_audible_span_skips_padding_and_breath_below_the_floor(self):
        rate = 1000
        samples = [0] * 300 + [1000, -1000] * 250 + [5, -5] * 200
        sound = edit._audible_span(samples, rate)
        self.assertAlmostEqual(sound.duration, 1.2)
        self.assertAlmostEqual(sound.head, 0.30, delta=edit.AUDIBLE_WINDOW)
        self.assertAlmostEqual(sound.tail, 0.80, delta=edit.AUDIBLE_WINDOW)
        self.assertEqual(edit._audible_span([0] * 500, rate), edit.Audible(0.5, 0.0, 0.0))

    def test_partial_mode_moves_unaccounted_shots_to_notices_in_check_and_render(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            # SHOT-2 is omitted without an excuse line.
            project.write(still_block(1, "SHOT-1 · media/1.png"), head=SPEC_LINE)
            self.assertEqual(len(project.findings(partial=False)), 1)
            self.assertEqual(project.findings(partial=True), [])
            self.assertEqual(len(project.notices(partial=True)), 1)

            base_argv = [str(project.episode), "--project-root", str(project.root)]
            with patch.object(edit, "_which", return_value=None), patch.object(edit, "_emit") as emit:
                self.assertEqual(edit.main(["check", *base_argv]), 1)
                self.assertEqual(edit.main(["check", "--partial", *base_argv]), 0)
            partial_check = emit.call_args.args[0]
            self.assertEqual(partial_check["findings"], [])
            self.assertEqual(len(partial_check["Lưu ý"]), 1)

            with patch.object(edit, "probe_stream", return_value={}), \
                    patch.object(edit, "render", return_value={"Phim hoàn chỉnh": "ok.mp4"}) as fake_render, \
                    patch.object(edit, "_emit") as emit:
                self.assertEqual(edit.main(["render", *base_argv]), 1)
                self.assertEqual(fake_render.call_count, 0)
                self.assertEqual(edit.main(["render", "--partial", *base_argv]), 0)
                self.assertEqual(fake_render.call_count, 1)
            rendered_payload = emit.call_args.args[0]
            self.assertEqual(rendered_payload["Phim hoàn chỉnh"], "ok.mp4")
            self.assertEqual(len(rendered_payload["Lưu ý"]), 1)

    def test_stale_media_mtime_is_reported_in_notices_without_blocking_render(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(
                still_block(1, "SHOT-1 · media/1.png", ["- Hiệu ứng âm thanh：0.10-0.50 media/line.wav"]),
                head=SPEC_LINE + EXCUSE_TWO,
            )
            listing = project.episode / edit.CUT_LIST_NAME
            newer = listing.stat().st_mtime + 120.0
            os.utime(project.episode / "media" / "line.wav", (newer, newer))
            # Video cuts also report stale mtime on their video file.
            (project.episode / edit.MOTION_DOCUMENT).write_text("## MOTION-1\n", encoding="utf-8")
            project.write(
                still_block(1, "MOTION-1 · media/1.mp4", ["- Phụ đề 1：0.10-1.00 甲"]),
                head="",
            )
            os.utime(project.episode / "media" / "1.mp4", (newer + 60.0, newer + 60.0))

            self.assertEqual(project.findings(), [])
            notices = project.notices()
            self.assertTrue(any("Tư liệu mới hơn Danh sách dựng" in item for item in notices), notices)
            with patch.object(
                edit, "probe_stream", return_value={"width": 180, "height": 320, "fps": 24.0, "duration": 5.0}
            ), patch.object(edit, "render", return_value={"Phim hoàn chỉnh": "ok.mp4"}) as fake_render, \
                    patch.object(edit, "_emit") as emit:
                status = edit.main(["render", str(project.episode), "--project-root", str(project.root)])
            self.assertEqual(status, 0)
            self.assertEqual(fake_render.call_count, 1)
            self.assertTrue(any("Tư liệu mới hơn Danh sách dựng" in item for item in emit.call_args.args[0]["Lưu ý"]))

    def test_fps_only_delivery_spec_reports_rate_mismatch_notice(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n", encoding="utf-8"
            )
            (project.episode / "media" / "1.mp4").write_bytes(b"video")
            project.write(
                still_block(1, "MOTION-1 · media/1.mp4", end=2.0),
                head="- Tỷ lệ khung và tốc độ khung：24fps\n" + EXCUSE_TWO,
            )
            delivery, cuts, unused = project.parse()
            self.assertIsNone(delivery.frame_size)
            self.assertEqual(delivery.fps, 24.0)
            with patch.object(
                edit,
                "probe_stream",
                return_value={"width": 180, "height": 320, "fps": 30.0, "duration": 5.0},
            ):
                findings, notices = edit._inspect_cuts(
                    project.episode,
                    cuts,
                    project.root,
                    probe=True,
                    unused=unused,
                    delivery=delivery,
                    listen=False,
                )
            self.assertEqual(findings, [])
            self.assertEqual(len(notices), 1)
            self.assertIn("24fps", notices[0])

    def test_stale_mtime_checks_offset_sound_effect_files_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            project.write(
                still_block(
                    1,
                    "SHOT-1 · media/1.png",
                    [
                        "- Hiệu ứng âm thanh 1：0.10-0.50 media/line.wav（Điểm đầu：0.20）",
                        "- Hiệu ứng âm thanh 2：0.80-1.20 media/line.wav（Điểm đầu：0.40）",
                    ],
                ),
                head=SPEC_LINE + EXCUSE_TWO,
            )
            listing = project.episode / edit.CUT_LIST_NAME
            newer = listing.stat().st_mtime + 120.0
            os.utime(project.episode / "media" / "line.wav", (newer, newer))
            stale_notices = [
                item for item in project.notices() if "Tư liệu mới hơn Danh sách dựng" in item
            ]
            self.assertEqual(len(stale_notices), 1, stale_notices)
            self.assertIn("media/line.wav", stale_notices[0])

    def test_require_missing_binary_raises_edit_error(self):
        with patch.object(edit, "_which", return_value=None):
            with self.assertRaisesRegex(edit.EditError, "ffmpeg"):
                edit._require("ffmpeg")


@unittest.skipUnless(has_ffmpeg(), "needs ffmpeg")
class StillRenderTests(unittest.TestCase):
    WIDTH, HEIGHT, FPS = 180, 320, 24

    def test_two_moving_stills_and_a_voice_line_render_to_the_delivery_spec(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            # A white square on black grows as the frame pushes in; a frame
            # dark on its left darkens as the camera moves left across it.
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=black:size=300x400", "-vf",
                                    "drawbox=x=75:y=125:w=150:h=150:color=white:t=fill",
                                    "-frames:v", "1", str(media / "1.png")], check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=white:size=400x300", "-vf",
                                    "drawbox=x=0:y=0:w=200:h=300:color=black:t=fill",
                                    "-frames:v", "1", str(media / "2.jpg")], check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "sine=frequency=440:duration=0.8",
                                    str(media / "line.wav")], check=True)
            project.write(
                still_block(1, "SHOT-1 · media/1.png", ["- Chuyển động máy：Tiến máy 20%",
                                                        "- Lồng tiếng：0.50 media/line.wav"]),
                still_block(2, "SHOT-2 · media/2.jpg", ["- Chuyển động máy：Trượt trái 12%"]),
                head=SPEC_LINE + "- Độ lớn âm thanh bàn giao：-16 LUFS\n",
            )
            delivery, cuts, unused = project.parse()
            self.assertEqual(edit.check_cuts(project.episode, cuts, project.root, probe=True,
                                             unused=unused, delivery=delivery), [])
            report = edit.render(project.episode, project.root, cuts, delivery, burn_subtitles=False)
            measured = edit.verify(project.episode, cuts, delivery, project.root)
            film = Path(report["Phim hoàn chỉnh"])
            timestamps = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
                 "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", str(film)],
                text=True,
            ))["frames"]
            self.assertEqual(len(timestamps), 4 * self.FPS)
            self.assertAlmostEqual(float(timestamps[0]["best_effort_timestamp_time"]), 0, places=5)
            self.assertAlmostEqual(float(timestamps[2 * self.FPS]["best_effort_timestamp_time"]),
                                   2, places=5)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-f", "rawvideo",
                                  "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
            size = self.WIDTH * self.HEIGHT
            luma = [sum(raw[at:at + size]) / size for at in range(0, len(raw), size)]

            def peak(start, length):
                result = subprocess.run(
                    ["ffmpeg", "-hide_banner", "-ss", str(start), "-t", str(length), "-i", str(film),
                     "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
                return float(re.search(r"max_volume: (\S+) dB", result.stderr).group(1))

            dubbed, before, after = peak(0.7, 0.4), peak(0.0, 0.4), peak(2.2, 1.6)

        self.assertEqual((measured["Kích thước khung hình khớp quy cách bàn giao"], measured["Tốc độ khung hình khớp quy cách bàn giao"]), (True, True))
        self.assertAlmostEqual(measured["Thời lượng thực tế"], 4.0, delta=0.15)
        self.assertEqual(len(luma), 4 * self.FPS, "每段按Bàn giaoTốc độ khung出足帧数")
        push, pan = luma[:2 * self.FPS], luma[2 * self.FPS:]
        self.assertGreater(push[-1] - push[0], 10, "Tiến máy时白方块应变大")
        self.assertGreater(pan[0] - pan[-1], 10, "Trượt trái时暗的左半边应进画")
        # Eased: the move is slow at both ends and fastest in the middle.
        middle = abs(push[self.FPS] - push[self.FPS - 1])
        self.assertLess(max(abs(push[1] - push[0]), abs(push[-1] - push[-2])), middle / 2)
        self.assertGreater(dubbed, -20)
        self.assertLess(max(before, after), -60)
        self.assertEqual([row["Tệp"] for row in measured["Vị trí lồng tiếng"]], ["media/line.wav"])
        self.assertEqual(set(report["Tự khớp nối cảnh"]), {"CUT-1", "CUT-2"}, "同场Ảnh tĩnh也参与Tự khớp nối cảnh")
        self.assertEqual(measured["Khung hình bị lỗi"], [])

    def test_a_voice_line_runs_over_the_next_cut_and_an_effect_starts_inside_its_file(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            for name in ("1.png", "2.jpg"):
                subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=gray:size=180x320",
                                        "-frames:v", "1", str(media / name)], check=True)
            # A 1.2 s low voice, and a high beep that sits a second into its file.
            subprocess.run(quiet + ["-f", "lavfi", "-i", "sine=frequency=300:duration=1.2",
                                    str(media / "line.wav")], check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "sine=frequency=3000:duration=1.3",
                                    "-af", "volume=enable='lt(t,1)':volume=0",
                                    str(media / "reply.wav")], check=True)
            project.write(
                still_block(1, "SHOT-1 · media/1.png", ["- Lồng tiếng：1.00 media/line.wav"], end=1.5),
                still_block(2, "SHOT-2 · media/2.jpg",
                            ["- Hiệu ứng âm thanh：0.80-1.20 media/reply.wav（Điểm đầu：1.00）"], end=1.5),
            )
            delivery, cuts, unused = project.parse()
            self.assertEqual(edit.check_cuts(project.episode, cuts, project.root, probe=True,
                                             unused=unused, delivery=delivery), [])
            report = edit.render(project.episode, project.root, cuts, delivery, burn_subtitles=False)
            measured = edit.verify(project.episode, cuts, delivery, project.root)
            film = Path(report["Phim hoàn chỉnh"])

            def peak(start, length, band):
                # Filtered, then trimmed: cutting a tone mid-cycle before the
                # filter, or seeking the AAC input, clicks across every band.
                result = subprocess.run(
                    ["ffmpeg", "-hide_banner", "-i", str(film), "-af",
                     f"{band},atrim={start}:{start + length},volumedetect", "-f", "null", "-"],
                    capture_output=True, text=True)
                return float(re.search(r"max_volume: (\S+) dB", result.stderr).group(1))

            low, high = "lowpass=f=800,lowpass=f=800", "highpass=f=2000,highpass=f=2000"
            voice_in_second_cut = peak(1.6, 0.5, low)
            voice_after_it_ends = peak(2.65, 0.35, low)
            beep_where_placed = peak(2.35, 0.2, high)
            beep_before = peak(1.6, 0.5, high)

        # The line starts 1.0 s into CUT-1 and is still heard well inside CUT-2.
        self.assertGreater(voice_in_second_cut, -25)
        self.assertLess(voice_after_it_ends, -50)
        # Điểm đầu skipped the beep's silent second: it lands at 1.5 + 0.8, not a second later.
        self.assertGreater(beep_where_placed, -25)
        self.assertLess(beep_before, -50)
        (line,) = measured["Vị trí lồng tiếng"]
        self.assertEqual((line["đoạn"], line["Bắt đầu"]), ("CUT-1", 1.0))
        self.assertAlmostEqual(line["Kết thúc"], 2.2, delta=0.05)

    def test_a_silent_video_beside_stills_keeps_every_sound_in_place(self):
        # A clip with no audio track used to shift every sound after it, or,
        # placed first, leave the joined film without sound at all.
        for order in (("still", "video", "still"), ("video", "still")):
            with self.subTest(order=order):
                self.render_with_silent_video(order)

    def render_with_silent_video(self, order):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=gray:size=180x320", "-frames:v", "1",
                                    str(media / "1.png")], check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=gray:size=180x320:rate=24:duration=2",
                                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(media / "1.mp4")],
                           check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "sine=frequency=300:duration=0.8",
                                    str(media / "line.wav")], check=True)
            (project.episode / edit.MOTION_DOCUMENT).write_text("## MOTION-1\n- Phân cảnh：SHOT-9\n", encoding="utf-8")
            blocks, shots = [], iter(("SHOT-1", "SHOT-2"))
            for number, kind in enumerate(order, start=1):
                if kind == "video":
                    video_at = 2.0 * (number - 1)
                    blocks.append(still_block(number, "MOTION-1 · media/1.mp4", ["- Lồng tiếng：1.00 media/line.wav"]))
                else:
                    blocks.append(still_block(number, f"{next(shots)} · media/1.png"))
            project.write(*blocks, head=SPEC_LINE + "- Độ lớn âm thanh bàn giao：-16 LUFS\n"
                          + ("" if len(order) == 3 else EXCUSE_TWO))
            delivery, cuts, unused = project.parse()
            self.assertEqual(edit.check_cuts(project.episode, cuts, project.root, probe=True,
                                             unused=unused, delivery=delivery), [])
            film = Path(edit.render(project.episode, project.root, cuts, delivery,
                                    burn_subtitles=False)["Phim hoàn chỉnh"])

            def peak(start, length):
                result = subprocess.run(
                    ["ffmpeg", "-hide_banner", "-i", str(film), "-af",
                     f"atrim={start}:{start + length},volumedetect", "-f", "null", "-"],
                    capture_output=True, text=True)
                return float(re.search(r"max_volume: (\S+) dB", result.stderr).group(1))

            quiet_from = max(0.0, video_at - 1.0)
            voiced, before = peak(video_at + 1.2, 0.4), peak(quiet_from, video_at + 0.9 - quiet_from)
            seconds = edit.probe_duration(film)
        self.assertGreater(voiced, -25, "Lồng tiếng应落在无声Video段的 1.0 秒处")
        self.assertLess(before, -50)
        self.assertAlmostEqual(seconds, 2.0 * len(order), delta=0.15)

    def test_mixed_video_audio_formats_keep_the_timeline_and_pitch(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            for number, rate, channels in ((1, 44100, 1), (2, 48000, 2)):
                subprocess.run(quiet + [
                    "-f", "lavfi", "-i", "color=c=gray:size=180x320:rate=24:duration=1",
                    "-f", "lavfi", "-i", f"sine=frequency=1000:sample_rate={rate}:duration=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-ac", str(channels), str(media / f"{number}.mp4"),
                ], check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=gray:size=180x320",
                                    "-frames:v", "1", str(media / "1.png")], check=True)
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n", encoding="utf-8")
            project.write(
                still_block(1, "MOTION-1 · media/1.mp4", end=1),
                still_block(2, "SHOT-1 · media/1.png", end=1),
                still_block(3, "MOTION-2 · media/2.mp4", end=1),
            )
            delivery, cuts, unused = project.parse()
            self.assertEqual(edit.check_cuts(project.episode, cuts, project.root, probe=True,
                                             unused=unused, delivery=delivery), [])
            film = edit.render(project.episode, project.root, cuts, delivery,
                               burn_subtitles=False)["Phim hoàn chỉnh"]
            streams = json.loads(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_streams", "-of", "json", film,
            ], text=True))["streams"]
            for stream in streams:
                self.assertAlmostEqual(float(stream["duration"]), 3, delta=0.05)
            pcm = subprocess.check_output([
                "ffmpeg", "-v", "error", "-i", film, "-af", "atrim=2.2:2.8",
                "-ac", "1", "-ar", "8000", "-f", "s16le", "-",
            ])
            samples = [int.from_bytes(pcm[at:at + 2], "little", signed=True)
                       for at in range(0, len(pcm), 2)]
            crossings = sum(a <= 0 < b for a, b in zip(samples, samples[1:]))
            self.assertAlmostEqual(crossings / (len(samples) / 8000), 1000, delta=15)

    def test_a_voice_plays_whole_when_its_cut_rounds_to_the_frame(self):
        # 0.52 s at 24 fps renders as 12 frames, 0.50 s. The voice that starts
        # there and runs 5 s over the next cut must still play all 5 s.
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=gray:size=180x320", "-frames:v", "1",
                                    str(media / "1.png")], check=True)
            subprocess.run(quiet + ["-f", "lavfi", "-i", "sine=frequency=300:duration=5",
                                    str(media / "line.wav")], check=True)
            project.write(
                still_block(1, "SHOT-1 · media/1.png", ["- Lồng tiếng：0.00 media/line.wav"], end=0.52),
                still_block(2, "SHOT-2 · media/1.png", end=6.0),
            )
            delivery, cuts, unused = project.parse()
            self.assertEqual(edit.check_cuts(project.episode, cuts, project.root, probe=True,
                                             unused=unused, delivery=delivery), [])
            film = Path(edit.render(project.episode, project.root, cuts, delivery,
                                    burn_subtitles=False)["Phim hoàn chỉnh"])
            measured = edit.verify(project.episode, cuts, delivery, project.root)
            result = subprocess.run(
                ["ffmpeg", "-hide_banner", "-i", str(film), "-af", "atrim=4.85:4.95,volumedetect",
                 "-f", "null", "-"], capture_output=True, text=True)
            tail = float(re.search(r"max_volume: (\S+) dB", result.stderr).group(1))
        self.assertGreater(tail, -25, "Lồng tiếng的最后 0.15 秒被按Hình ảnh取整截掉了")
        (line,) = measured["Vị trí lồng tiếng"]
        self.assertAlmostEqual(line["Kết thúc"] - line["Bắt đầu"], 5.0, delta=0.05)

    def test_a_scene_moves_on_through_its_cuts_over_an_unbroken_room(self):
        # Two 2 s stills in one scene, both panning left. The picture is dark on
        # its left, so the frame's mean brightness falls as fast as the pan goes.
        continuous = self.render_pan("- Chuyển động máy：Trượt trái 5%/giây", bed=True)
        eased = self.render_pan("- Chuyển động máy：Trượt trái 9%")
        cut = 2 * self.FPS
        for name, (luma, _) in (("rate", continuous), ("percent", eased)):
            steps = [abs(b - a) for a, b in zip(luma, luma[1:])]
            cruise = sum(steps[18:28]) / 10
            near = (sum(steps[cut - 4:cut - 1]) / 3, sum(steps[cut:cut + 3]) / 3)
            with self.subTest(name):
                if name == "rate":
                    self.assertGreater(min(near), 0.6 * cruise, f"Điểm cắt两侧不该停下来: {near} vs {cruise}")
                else:
                    self.assertLess(max(near), 0.3 * cruise, "百分比写法两头缓停（对照）")
        # The room bed loops a 1 s tone across the cut with no dip.
        levels = continuous[1]
        at_cut = min(levels[195:206])
        self.assertGreater(at_cut, max(levels[50:60]) - 3, f"Âm thanh môi trường在Điểm cắt处掉了: {levels[195:206]}")
        self.assertGreater(levels[350], max(levels[50:60]) - 3, "Âm thanh môi trường应循环到第二段")

    def render_pan(self, move, bed=False):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            subprocess.run(quiet + ["-f", "lavfi", "-i", "color=c=white:size=400x300", "-vf",
                                    "drawbox=x=0:y=0:w=200:h=300:color=black:t=fill",
                                    "-frames:v", "1", str(media / "1.png")], check=True)
            # 300 whole cycles: the loop has no seam.
            subprocess.run(quiet + ["-f", "lavfi", "-i", "sine=frequency=300:duration=1",
                                    str(media / "line.wav")], check=True)
            project.write(
                still_block(1, "SHOT-1 · media/1.png", [move] + (["- Âm thanh môi trường：media/line.wav"] if bed else [])),
                still_block(2, "SHOT-2 · media/1.png", [move]),
            )
            delivery, cuts, unused = project.parse()
            self.assertEqual(edit.check_cuts(project.episode, cuts, project.root, probe=True,
                                             unused=unused, delivery=delivery), [])
            film = Path(edit.render(project.episode, project.root, cuts, delivery,
                                    burn_subtitles=False)["Phim hoàn chỉnh"])
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-f", "rawvideo",
                                  "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
            size = self.WIDTH * self.HEIGHT
            luma = [sum(raw[at:at + size]) / size for at in range(0, len(raw), size)]
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-ac", "1", "-ar", "8000",
                                  "-f", "s16le", "-"], capture_output=True, check=True).stdout
        samples = [int.from_bytes(pcm[at:at + 2], "little", signed=True) for at in range(0, len(pcm) - 1, 2)]
        # dB per 10 ms window.
        levels = []
        for at in range(0, len(samples) - 80, 80):
            window = samples[at:at + 80]
            power = sum(value * value for value in window) / len(window)
            levels.append(10 * (math.log10(power) if power > 0 else -12))
        return luma, levels

    def test_same_aspect_mixed_resolutions_and_fps_scale_and_conform_at_render(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            subprocess.run(quiet + [
                "-f", "lavfi", "-i", "color=c=navy:size=180x320:rate=24:duration=1.5",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(media / "1.mp4"),
            ], check=True)
            subprocess.run(quiet + [
                "-f", "lavfi", "-i", "color=c=darkred:size=360x640:rate=30:duration=1.5",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(media / "2.mp4"),
            ], check=True)
            (project.episode / edit.MOTION_DOCUMENT).write_text(
                "## MOTION-1\n- Phân cảnh：SHOT-1\n\n## MOTION-2\n- Phân cảnh：SHOT-2\n", encoding="utf-8"
            )
            project.write(
                still_block(1, "MOTION-1 · media/1.mp4", end=1.0),
                still_block(2, "MOTION-2 · media/2.mp4", end=1.0),
                head=SPEC_LINE,
            )
            delivery, cuts, unused = project.parse()
            findings, notices = edit._inspect_cuts(
                project.episode, cuts, project.root, probe=True, unused=unused, delivery=delivery
            )
            self.assertEqual(findings, [])
            self.assertEqual(len(notices), 1)
            report = edit.render(project.episode, project.root, cuts, delivery, burn_subtitles=False)
            measured = edit.verify(project.episode, cuts, delivery, project.root)
            stream = edit.probe_stream(Path(report["Phim hoàn chỉnh"]))
        self.assertEqual((stream["width"], stream["height"]), (180, 320))
        self.assertAlmostEqual(stream["fps"], 24.0, places=2)
        self.assertEqual((measured["Kích thước khung hình khớp quy cách bàn giao"], measured["Tốc độ khung hình khớp quy cách bàn giao"]), (True, True))
        self.assertAlmostEqual(measured["Thời lượng thực tế"], 2.0, delta=0.1)

    def test_silent_film_skips_pass2_loudnorm_cleanly_and_emits_strict_json(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            media = project.episode / "media"
            subprocess.run(
                quiet + [
                    "-f", "lavfi", "-i", "color=c=darkslategray:size=180x320",
                    "-frames:v", "1", str(media / "1.png"),
                ],
                check=True,
            )
            project.write(
                "## CUT-EP001-001 · 静默段一\n"
                "- Nguồn：SHOT-1 · media/1.png\n"
                "- Điểm vào：0\n- Điểm ra：1.0\n- Thời lượng：1.0\n"
                "- Lý do lựa chọn：Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n- Âm thanh：im lặng\n\n"
                "## CUT-EP001-002 · 静默段二\n"
                "- Nguồn：SHOT-2 · media/1.png\n"
                "- Điểm vào：0\n- Điểm ra：1.0\n- Thời lượng：1.0\n"
                "- Lý do lựa chọn：Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n- Âm thanh：im lặng\n\n",
                head=SPEC_LINE + "- Độ lớn âm thanh bàn giao：-16 LUFS\n",
            )
            delivery, cuts, _ = project.parse()
            report = edit.render(
                project.episode, project.root, cuts, delivery, burn_subtitles=False
            )
            self.assertIn("Lưu ý", report)
            self.assertTrue(
                any("im lặng" in item for item in report["Lưu ý"]), report["Lưu ý"]
            )
            self.assertTrue(Path(report["Phim hoàn chỉnh"]).exists())

            measured = edit.verify(project.episode, cuts, delivery, project.root)
            self.assertEqual(measured["Độ lớn âm thanh đo được LUFS"], "Chưa đo（Âm thanh phim hoàn chỉnh bị tắt tiếng）")
            self.assertEqual(measured["Đo đỉnh thực dBTP"], "Chưa đo（Âm thanh phim hoàn chỉnh bị tắt tiếng）")
            self.assertEqual(measured["Âm lượng mục tiêu khi bàn giao"], -16.0)

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                edit._emit(measured)
            strict_parsed = json.loads(buf.getvalue())
            self.assertEqual(strict_parsed["Độ lớn âm thanh đo được LUFS"], "Chưa đo（Âm thanh phim hoàn chỉnh bị tắt tiếng）")

            with self.assertRaises(ValueError):
                edit._emit({"bad": float("-inf")})

    def test_single_quote_paths_and_missing_libass_filter_handling(self):
        quiet = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        with tempfile.TemporaryDirectory() as directory:
            quoted_root = Path(directory) / "creator's project"
            project = StillProject(quoted_root)
            media = project.episode / "media"
            quoted_png = media / "hero's_frame.png"
            quoted_sfx = media / "door's_click.wav"
            subprocess.run(
                quiet + [
                    "-f", "lavfi", "-i", "color=c=teal:size=180x320",
                    "-frames:v", "1", str(quoted_png),
                ],
                check=True,
            )
            subprocess.run(
                quiet + [
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=0.8",
                    str(quoted_sfx),
                ],
                check=True,
            )
            project.write(
                still_block(
                    1,
                    "SHOT-1 · media/hero's_frame.png",
                    ["- Hiệu ứng âm thanh：0.10-0.60 media/door's_click.wav"],
                    end=1.0,
                ),
                still_block(2, "SHOT-2 · media/hero's_frame.png", end=1.0),
                head=SPEC_LINE,
            )
            delivery, cuts, unused = project.parse()
            self.assertEqual(
                edit.check_cuts(
                    project.episode,
                    cuts,
                    project.root,
                    probe=True,
                    unused=unused,
                    delivery=delivery,
                ),
                [],
            )
            report = edit.render(
                project.episode, project.root, cuts, delivery, burn_subtitles=False
            )
            self.assertTrue(Path(report["Phim hoàn chỉnh"]).exists())
            self.assertAlmostEqual(
                edit.probe_duration(Path(report["Phim hoàn chỉnh"])), 2.0, delta=0.15
            )

            # Subtitle burn-in with missing `ass` filter gives an actionable Chinese EditError.
            project.write(
                still_block(
                    1,
                    "SHOT-1 · media/hero's_frame.png",
                    ["- Phụ đề：0.10-0.90 Lời thoại测试。"],
                    end=1.0,
                ),
                head=SPEC_LINE,
            )
            delivery_sub, cuts_sub, _ = project.parse()
            with patch.object(edit, "_has_ffmpeg_filter", return_value=False):
                with self.assertRaises(edit.EditError) as ctx:
                    edit.render(
                        project.episode,
                        project.root,
                        cuts_sub,
                        delivery_sub,
                        burn_subtitles=True,
                        renderer="ffmpeg",
                    )
                self.assertIn("libass", str(ctx.exception))
                self.assertIn("--subtitles remotion", str(ctx.exception))

        escaped = edit._ffmpeg_filter_path(Path("/tmp/a'b:c[1],d;e/sub.ass"))
        self.assertIn(r"\\\'", escaped)
        self.assertIn(r"\:", escaped)
        self.assertIn(r"\[", escaped)


class Round3ParserAndProbeTests(unittest.TestCase):
    def test_parser_strips_html_comments_preserving_line_numbers_and_accepts_markdown_emphasis(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            cut_list = project.episode / edit.CUT_LIST_NAME
            cut_list.write_text(
                "# Danh sách dựng\n"
                "<!--\n"
                "多行 HTML 注释：\n"
                "## CUT-EP001-999 · 不该被解析的注释Cú máy\n"
                "- Nguồn：SHOT-999 · media/missing.png\n"
                "-->\n"
                "* **Tỷ lệ khung và tốc độ khung**: 180×320 · 24 fps\n"
                "+ __Thời lượng phim mục tiêu__: 1.2s\n"
                "- *Độ lớn âm thanh bàn giao*: -16 LUFS\n"
                "* _Cú máy không dùng_: SHOT-2（Lý do：注释行号校准对照）\n\n"
                "## CUT-EP001-001 · 首段\n"
                "<!-- 段内单行注释 -->\n"
                "* **Nguồn**: SHOT-1 · media/1.png\n"
                "+ *Điểm vào*: 0\n"
                "- __Điểm ra__: 1.20\n"
                "- **Thời lượng**: 1.20\n"
                "- _Lý do lựa chọn_: Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n"
                "- **Âm thanh**: im lặng\n",
                encoding="utf-8",
            )
            delivery, cuts, unused = edit.parse_cut_list(cut_list)
            self.assertEqual((delivery.frame_size, delivery.fps), ((180, 320), 24.0))
            self.assertEqual(delivery.target_seconds, 1.2)
            self.assertEqual(delivery.loudness_lufs, -16.0)
            self.assertEqual(unused, ["SHOT-2（Lý do：注释行号校准对照）"])
            self.assertEqual(len(cuts), 1)
            self.assertEqual(cuts[0].cut_id, "CUT-EP001-001")
            # Line 12 is the exact 1-based line number of `## CUT-EP001-001 · 首段` in the file.
            self.assertEqual(cuts[0].line_number, 12)

            # Unbalanced emphasis on field key is NOT stripped as valid emphasis.
            bad_text = cut_list.read_text(encoding="utf-8").replace(
                "* **Nguồn**: SHOT-1 · media/1.png",
                "* **Nguồn_: SHOT-1 · media/1.png",
            )
            cut_list.write_text(bad_text, encoding="utf-8")
            with self.assertRaises(edit.EditError):
                edit.parse_cut_list(cut_list)

    def test_probe_handles_na_duration_missing_streams_and_zero_offset_sound_checks(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            video_file = Path(directory) / "clip.mp4"
            still_file = Path(directory) / "frame.png"
            video_file.write_bytes(b"x")
            still_file.write_bytes(b"x")

            with patch.object(edit, "_require", return_value="ffprobe"), patch.object(
                subprocess,
                "run",
                return_value=SimpleNamespace(returncode=0, stdout="N/A\n", stderr=""),
            ):
                with self.assertRaisesRegex(edit.EditError, "ffprobe Không thể đọc được thời lượng"):
                    edit.probe_duration(video_file)

            for bad_payload in (
                {"streams": [], "format": {"duration": "1.0"}},
                {
                    "streams": [{"r_frame_rate": "24/1"}],
                    "format": {"duration": "1.0"},
                },
                {
                    "streams": [{"width": 720, "height": 1280, "r_frame_rate": "24/1"}],
                    "format": {"duration": "N/A"},
                },
            ):
                with self.subTest(payload=bad_payload):
                    with patch.object(
                        edit, "_require", return_value="ffprobe"
                    ), patch.object(
                        subprocess,
                        "run",
                        return_value=SimpleNamespace(
                            returncode=0, stdout=json.dumps(bad_payload), stderr=""
                        ),
                    ):
                        with self.assertRaises(edit.EditError):
                            edit.probe_stream(video_file)

            # Single-frame still images legitimately omit format.duration in ffprobe.
            with patch.object(edit, "_require", return_value="ffprobe"), patch.object(
                subprocess,
                "run",
                return_value=SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps(
                        {
                            "streams": [
                                {"width": 720, "height": 1280, "r_frame_rate": "25/1"}
                            ],
                            "format": {},
                        }
                    ),
                    stderr="",
                ),
            ):
                still_meta = edit.probe_stream(still_file)
                self.assertEqual(still_meta["duration"], 0.0)

            # Zero-offset Hiệu ứng âm thanh and Âm thanh môi trường still verify audio stream existence & readable duration.
            project = StillProject(Path(directory) / "proj")
            project.write(
                still_block(
                    1,
                    "SHOT-1 · media/1.png",
                    [
                        "- Hiệu ứng âm thanh：0.00-1.00 media/line.wav",
                        "- Âm thanh môi trường：media/reply.wav",
                    ],
                ),
                still_block(2, "SHOT-2 · media/2.jpg"),
            )
            delivery, cuts, unused = project.parse()
            with patch.object(edit, "probe_stream", return_value={}), patch.object(
                edit, "probe_audio", return_value=None
            ):
                no_audio_findings = edit.check_cuts(
                    project.episode,
                    cuts,
                    project.root,
                    probe=True,
                    unused=unused,
                    delivery=delivery,
                )
            self.assertTrue(
                any("File âm thanh không có track âm" in item for item in no_audio_findings),
                no_audio_findings,
            )
            self.assertTrue(
                any("File âm thanh môi trường không có track âm" in item for item in no_audio_findings),
                no_audio_findings,
            )

            with patch.object(edit, "probe_stream", return_value={}), patch.object(
                edit, "probe_audio", return_value=(48000, "stereo")
            ), patch.object(
                edit,
                "probe_duration",
                side_effect=edit.EditError("无法读取媒体Thời lượng: bad"),
            ):
                bad_dur_findings = edit.check_cuts(
                    project.episode,
                    cuts,
                    project.root,
                    probe=True,
                    unused=unused,
                    delivery=delivery,
                )
            self.assertEqual(len(bad_dur_findings), 2, bad_dur_findings)

    def test_remotion_workspace_rejects_inside_project_inside_source_and_symlinks(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project_root = base / "project"
            project_root.mkdir()
            outside = base / "remotion-ws"

            for invalid_ws in (
                project_root,
                project_root / "nested-remotion",
                edit.REMOTION_SOURCE,
                edit.REMOTION_SOURCE / "src",
            ):
                with self.subTest(invalid_ws=str(invalid_ws)):
                    with self.assertRaises(edit.EditError):
                        edit._sync_remotion_workspace(invalid_ws, project_root=project_root)

            real_dir = base / "real-ws"
            real_dir.mkdir()
            symlink_ws = base / "symlink-ws"
            try:
                symlink_ws.symlink_to(real_dir)
                outside.mkdir()
                (outside / "sneaky-link").symlink_to(project_root)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            with self.assertRaisesRegex(edit.EditError, "liên kết tượng trưng"):
                edit._sync_remotion_workspace(symlink_ws, project_root=project_root)
            with self.assertRaisesRegex(edit.EditError, "liên kết tượng trưng"):
                edit._sync_remotion_workspace(outside, project_root=project_root)

    def test_group_video_cuts_excused_groups_and_parenthesized_unused_items(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = root / "Tập phim" / "EP001"
            (episode / "media").mkdir(parents=True)
            for name in ("g1.mp4", "s3.png"):
                (episode / "media" / name).write_bytes(b"")
            (episode / edit.STORYBOARD_DOCUMENT).write_text(
                "## SHOT-EP001-001 · \u4e00\n\n"
                "## SHOT-EP001-002 · 二\n\n"
                "## SHOT-EP001-003 · 三\n\n"
                "## SHOT-EP001-004 · 四\n",
                encoding="utf-8",
            )
            (episode / edit.MOTION_DOCUMENT).write_text(
                "<!--\n## GROUP-EP001-999 · 注释掉的合拍\n- Thành viên：MOTION-EP001-004\n-->\n"
                "## MOTION-EP001-001 · \u4e00\n- Phân cảnh：SHOT-EP001-001\n\n"
                "## MOTION-EP001-002 · 二\n- Phân cảnh：SHOT-EP001-002\n\n"
                "## MOTION-EP001-003 · 三\n- Phân cảnh：SHOT-EP001-003\n\n"
                "## MOTION-EP001-004 · 四\n- Phân cảnh：SHOT-EP001-004\n\n"
                "## GROUP-EP001-01 · 合拍一二\n- Thành viên：MOTION-EP001-001、MOTION-EP001-002\n\n"
                "## GROUP-EP001-02 · 合拍四\n- Thành viên：MOTION-EP001-004\n",
                encoding="utf-8",
            )
            cut_list = (
                "# EP001 Danh sách dựng\n\n"
                "- Tỷ lệ khung và tốc độ khung：1080×1920 · 24fps\n"
                "- Cú máy không dùng：MOTION-EP001-003（Lý do：改用Ảnh tĩnh（保留Bố cục；省Thời lượng））；"
                "GROUP-EP001-02（Lý do：整组合拍删减；叙事收紧）\n\n"
                "## CUT-EP001-001 · 合拍段\n"
                "- Nguồn：GROUP-EP001-01 · media/g1.mp4\n"
                "- Điểm vào：0.00\n- Điểm ra：4.00\n- Thời lượng：4.00\n"
                "- Lý do lựa chọn：Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n- Âm thanh：保留原声\n- Phụ đề：Không\n\n"
                "## CUT-EP001-002 · Ảnh tĩnhđoạn\n"
                "- Nguồn：SHOT-EP001-003 · media/s3.png\n"
                "- Điểm vào：0.00\n- Điểm ra：1.50\n- Thời lượng：1.50\n"
                "- Lý do lựa chọn：Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n- Âm thanh：im lặng\n- Phụ đề：Không\n"
            )
            (episode / edit.CUT_LIST_NAME).write_text(cut_list, encoding="utf-8")
            delivery, cuts, unused = edit.parse_cut_list(episode / edit.CUT_LIST_NAME)
            self.assertFalse(cuts[0].still)
            self.assertTrue(cuts[1].still)
            self.assertEqual(len(unused), 2)
            self.assertEqual(
                edit.check_cuts(
                    episode, cuts, root, probe=False, unused=unused, delivery=delivery
                ),
                [],
            )

            # Commented-out GROUP-EP001-999 or malformed unused note must be caught.
            bad_list = cut_list.replace(
                "GROUP-EP001-02（Lý do：整组合拍删减；叙事收紧）",
                "GROUP-EP001-999（Lý do：不存在）；MOTION-EP001-004（缺少Lý do前缀）",
            )
            (episode / edit.CUT_LIST_NAME).write_text(bad_list, encoding="utf-8")
            delivery2, cuts2, unused2 = edit.parse_cut_list(episode / edit.CUT_LIST_NAME)
            findings = edit.check_cuts(
                episode, cuts2, root, probe=False, unused=unused2, delivery=delivery2
            )
            self.assertTrue(any("GROUP-EP001-999" in f for f in findings), findings)
            self.assertTrue(any("Cú máy không dùng" in f and "Định dạng mục không hợp lệ" in f for f in findings), findings)

    def test_delivery_loudness_parses_leading_parens_custom_dbtp_and_concurrency_bounds(self):
        delivery = edit._parse_delivery(
            [
                "- Độ lớn âm thanh bàn giao：（平台规格 2.0）-14 LUFS · 真峰 -1.0 dBTP",
            ]
        )
        self.assertEqual(delivery.loudness_lufs, -14.0)
        self.assertEqual(delivery.true_peak_dbtp, -1.0)

        fake_stderr = json.dumps(
            {
                "input_i": "-18.2",
                "input_tp": "-3.1",
                "input_lra": "6.5",
                "input_thresh": "-28.4",
                "target_offset": "0.2",
            }
        )
        completed = subprocess.CompletedProcess(["ffmpeg"], 0, "", fake_stderr)
        with patch.object(edit.subprocess, "run", return_value=completed) as run_mock:
            filt = edit._loudnorm_filter(
                "ffmpeg", Path("dummy.mp4"), delivery.loudness_lufs, delivery.true_peak_dbtp
            )
        self.assertIsNotNone(filt)
        assert filt is not None
        self.assertIn("I=-14.0:TP=-1:LRA=11", filt)
        self.assertIn("TP=-1:LRA=11", run_mock.call_args[0][0][run_mock.call_args[0][0].index("-af") + 1])

        with self.assertRaises(edit.EditError):
            edit._parse_delivery(["- Độ lớn âm thanh bàn giao：-14 LUFS · 真峰 +2.0 dBTP"])

        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                edit.main(["render", "ep", "--remotion-concurrency", "0"])

        with self.assertRaises(edit.EditError):
            edit._render_remotion_overlay(
                Path("/tmp"), [], [], {}, 1.0, Path("/tmp/ws"), concurrency=0
            )

    def test_shot_match_filter_grain_delivery_and_basic_cut_list_defects(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            episode = root / "Tập phim" / "EP001"
            (episode / "media").mkdir(parents=True)
            (episode / "Prompt video.md").write_text(
                "# EP001\n\n## MOTION-EP001-010 · cú máy\n", encoding="utf-8"
            )
            (episode / "Kịch bản.md").write_text(
                "# EP001\n\n## EP001-SC001 Nội · 房间 · Đêm\n\nVai diễn甲：这条路我自己走。\n",
                encoding="utf-8",
            )
            (episode / "media" / "010.mp4").write_bytes(b"")
            base = (
                "# EP001 Danh sách dựng\n\n"
                "- Thời lượng phim mục tiêu：3.00 giây\n"
                "- Độ lớn âm thanh bàn giao：-16 LUFS\n\n"
                "## CUT-EP001-001 · cú máy\n\n"
                "- Nguồn：MOTION-EP001-010 · media/010.mp4\n"
                "- Điểm vào：0.00\n"
                "- Điểm ra：3.00\n"
                "- Thời lượng：3.00\n"
                "- Lý do lựa chọn：Điểm vào=Bắt đầu；Điểm ra=Kết thúc\n"
                "- Âm thanh：保留原声\n"
                "- Phụ đề：这条路我自己走\n"
            )
            path = episode / edit.CUT_LIST_NAME
            path.write_text(base, encoding="utf-8")
            delivery, cuts, _ = edit.parse_cut_list(path)
            self.assertEqual(delivery.target_seconds, 3.0)
            self.assertEqual(delivery.loudness_lufs, -16.0)
            self.assertIsNone(delivery.grain)
            self.assertEqual(edit._shot_match_filter(cuts[0]), "")
            self.assertEqual(edit.check_cuts(episode, cuts, root, probe=False), [])

            # Grain is delivery-wide and bounded.
            path.write_text(base.replace("- Độ lớn âm thanh bàn giao：", "- Hạt phim：6\n- Độ lớn âm thanh bàn giao：", 1), encoding="utf-8")
            self.assertEqual(edit.parse_cut_list(path)[0].grain, 6.0)
            path.write_text(base.replace("- Độ lớn âm thanh bàn giao：", "- Hạt phim：Không\n- Độ lớn âm thanh bàn giao：", 1), encoding="utf-8")
            self.assertIsNone(edit.parse_cut_list(path)[0].grain)
            path.write_text(base.replace("- Độ lớn âm thanh bàn giao：", "- Hạt phim：80\n- Độ lớn âm thanh bàn giao：", 1), encoding="utf-8")
            with self.assertRaises(edit.EditError):
                edit.parse_cut_list(path)

            # Explicit shot-match terms compile cleanly; out-of-range or vague ones fail.
            path.write_text(
                base.replace("- Âm thanh：保留原声", "- Âm thanh：保留原声\n- Hình ảnh：Độ sáng +0.06；Nhiệt màu -6", 1),
                encoding="utf-8",
            )
            chain = edit._shot_match_filter(edit.parse_cut_list(path)[1][0])
            self.assertIn("brightness=0.06", chain)
            self.assertIn("colorbalance", chain)
            self.assertIn("rm=-0.06", chain)
            for bad_picture in ("Độ bão hòa -1.5", "Độ sáng +0.9", "调暖一点"):
                with self.subTest(bad_picture=bad_picture):
                    path.write_text(
                        base.replace(
                            "- Âm thanh：保留原声",
                            f"- Âm thanh：保留原声\n- Hình ảnh：{bad_picture}",
                            1,
                        ),
                        encoding="utf-8",
                    )
                    with self.assertRaises(edit.EditError):
                        edit.parse_cut_list(path)

            # Duration drift, invented subtitle, and missing required field are reported.
            path.write_text(base.replace("- Thời lượng：3.00", "- Thời lượng：2.50"), encoding="utf-8")
            findings = edit.check_cuts(episode, edit.parse_cut_list(path)[1], root, probe=False)
            self.assertTrue(any("khác với Thời lượng đã khai báo" in item for item in findings), findings)

            path.write_text(
                base.replace("- Phụ đề：这条路我自己走", "- Phụ đề：这条陆我自己走"),
                encoding="utf-8",
            )
            findings = edit.check_cuts(episode, edit.parse_cut_list(path)[1], root, probe=False)
            self.assertTrue(any("Không tìm thấy nguyên văn phụ đề" in item for item in findings), findings)

            path.write_text(base.replace("- Điểm ra：3.00\n", ""), encoding="utf-8")
            with self.assertRaises(edit.EditError) as raised:
                edit.parse_cut_list(path)
            self.assertIn("Điểm ra", str(raised.exception))

    def test_which_falls_back_to_common_bin_dirs_for_ffmpeg_and_ffprobe(self):
        def fake_which(name, path=None):
            if path == "/opt/homebrew/bin" and name in {"ffmpeg", "ffprobe"}:
                return f"/opt/homebrew/bin/{name}"
            return None

        with patch.dict(os.environ, {"PATH": "/usr/bin:/bin"}), \
                patch.object(edit.shutil, "which", side_effect=fake_which):
            self.assertEqual(edit._which("ffmpeg"), "/opt/homebrew/bin/ffmpeg")
            self.assertEqual(edit._which("ffprobe"), "/opt/homebrew/bin/ffprobe")
            self.assertIsNone(edit._which("npx"))

        # Respects intentionally cleared PATH="".
        with patch.dict(os.environ, {"PATH": ""}), \
                patch.object(edit.shutil, "which", side_effect=fake_which):
            self.assertIsNone(edit._which("ffmpeg"))

    def test_soft_gate_notices_in_check_and_verify_do_not_block(self):
        with tempfile.TemporaryDirectory() as directory:
            project = StillProject(Path(directory))
            # Target duration 60s vs 2s total + cramped 0.25s window for 10 CJK chars -> soft notices only.
            project.write(
                still_block(
                    1,
                    "SHOT-1 · media/1.png",
                    ["- Phụ đề 1：0.10-0.35 这是một câu非常长但Thời gian很短的话"],
                    end=2.0,
                ),
                head="- Thời lượng phim mục tiêu：60.00 giây\n" + SPEC_LINE + EXCUSE_TWO,
            )
            delivery, cuts, unused = project.parse()
            findings, notices = edit._inspect_cuts(
                project.episode, cuts, project.root, probe=False, unused=unused, delivery=delivery
            )
            self.assertEqual(findings, [])
            self.assertTrue(any("Thời lượng mục tiêu" in item for item in notices), notices)
            self.assertTrue(any("Khoảng thời gian hiển thị phụ đề quá ngắn" in item for item in notices), notices)

            # verify aggregates loudness/true-peak deviation into soft `提醒` without raising.
            final = project.episode / edit.OUTPUT_DIRECTORY / "Phim hoàn chỉnh.mp4"
            final.parent.mkdir(parents=True, exist_ok=True)
            final.write_bytes(b"mp4")
            loud_delivery = edit.Delivery(60.0, -16.0, False, (180, 320), 24.0, None, True, -1.5)
            loudnorm_out = json.dumps({"input_i": "-12.0", "input_tp": "-0.4"})
            with patch.object(edit, "_require", return_value="ffmpeg"), \
                    patch.object(
                        edit, "probe_stream",
                        return_value={"width": 180, "height": 320, "fps": 24.0, "duration": 2.0},
                    ), \
                    patch.object(edit, "probe_audio", return_value=None), \
                    patch.object(edit, "_segment_colours", return_value=[]), \
                    patch.object(edit, "_grey_frames", return_value=None), \
                    patch.object(
                        edit.subprocess, "run",
                        return_value=subprocess.CompletedProcess(["ffmpeg"], 0, "", loudnorm_out),
                    ):
                measured = edit.verify(project.episode, cuts, loud_delivery, project.root)
            self.assertIn("Lưu ý", measured)
            self.assertTrue(any("Độ lớn âm thanh đo được" in item for item in measured["Lưu ý"]), measured["Lưu ý"])
            self.assertTrue(any("Đo đỉnh thực" in item for item in measured["Lưu ý"]), measured["Lưu ý"])


if __name__ == "__main__":
    unittest.main()
