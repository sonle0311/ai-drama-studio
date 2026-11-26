"""Cross-script Markdown parser parity and cross-skill rule tier parity tests.

Exercises all active creator-Markdown scripts against a single episode carrying
HTML comments outside code fences, emphasized bullet field keys, trailing and
interleaved non-entry ``## `` headings, compact/``Nội/Ngoại`` scene headings, clock
action prefixes, multi-word Latin ``[VO]`` speakers, unitless shot durations,
and quoted scene IDs inside ``Nguồn``. Also verifies that every rule ID and tier
referenced across skills resolves consistently to ``trach-nhiem-va-quy-tac.md``.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SUITE = Path(__file__).resolve().parents[1]


def _load_script(module_name: str, relative_path: str) -> Any:
    path = SUITE / relative_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


creator_check = _load_script(
    "parity_creator_markdown_check",
    "skills/short-drama/scripts/creator_markdown_check.py",
)
creator_views = _load_script(
    "parity_creator_views",
    "skills/short-drama/scripts/creator_views.py",
)
duration_estimate = _load_script(
    "parity_duration_estimate",
    "skills/short-drama-write/scripts/duration_estimate.py",
)
production_tool = _load_script(
    "parity_production_tool",
    "skills/short-drama-produce/scripts/production_tool.py",
)
edit_tool = _load_script(
    "parity_edit_tool",
    "skills/short-drama-edit/scripts/edit_tool.py",
)


SCREENPLAY_MD = """\
# EP001 · 夜班读数

<!--
## EP001-SC999 Nội · 假Cảnh · Đêm
幽灵：这段注释里的假Cảnh与假Lời thoại绝不能进入任何解析器。
-->

Nhân vật：许棠、Dr. Lin

## EP001-SC001 Nội·监控室·Đêm

12:00，操作台指示灯忽然熄灭。

许棠：是谁关了电闸？

##  EP001-SC002 Nội/Ngoại · 走廊 · Đêm

冷白应急灯照亮半开放连廊，雨水打在北端玻璃防火门外。

[VO] Dr. Lin (low voice)：记录第二次读数。

## EP001-SC003 Ngoại·天台·Đêm

狂风吹动天台铁门。
"""

SETTINGS_MD = """\
# EP001 Thiết kế hình ảnh

- **Hình thức sản xuất**：写实Khung dọcPhim ngắn，9:16。
- **Bối cảnh thời đại**：当下（2020 年代）；设备：液晶监视器；制服：深灰工装夹克；照明：冷白应急灯。

<!--
## Nhân vật · 幽灵
- Đặc điểm ngoại hình：绝不该被解析出来的注释Nhân vật。
-->

## Nhân vật · 许棠

- 26 岁东亚女性，行事干脆。
- **Đặc điểm ngoại hình**：齐耳短黑发、深灰工装夹克。
- **Tên dùng trong prompt**：Xutang
- **Chất giọng nhân vật**：冷清女中音；不允许娇嗔气声
- **Khóa liên tục**：LOCK-XUTANG-JACKET《许棠深灰工装》（Cú máy：SHOT-EP001-001；Mục prompt ảnh：IMG-XUTANG-SHEET）· Cụm từ cố định：charcoal utility jacket

## Nhân vật · Dr. Lin

- 42 岁男性研究员（Tập này仅Thuyết minh ngoài hình）。
- **Đặc điểm ngoại hình**：银边眼镜、白大褂。
- **Tên dùng trong prompt**：Không
* *Chất giọng nhân vật*: 沉稳低男中音；不允许激昂喊叫

## Bối cảnh · 监控室

- 紧凑监控隔间，一排液晶监视器。
- **Đặc điểm ngoại hình**：黑色操作台、液晶监视器阵列、冷蓝余光。

## Bối cảnh · 走廊

- 半开放连廊，一侧通向室外Đêm mưa。
- **Đặc điểm ngoại hình**：水泥墙面、头顶冷白应急灯、玻璃防火门。

## Ghi chú thêm

- **Đặc điểm ngoại hình**：本段属于自由Ghi chú thêmChương truyện，不应并入「走廊」Thiết kế条目。
"""

IMAGE_PROMPTS_MD = """\
# EP001 Prompt ảnh

<!--
## IMG-DECOY · 假Thiết kế板
- Tham chiếu：REF-BROKEN
-->

## IMG-XUTANG-SHEET · 许棠Vai diễn板

- **Vai trò**：Cố định许棠五官脸型与深灰工装夹克。
- **Tham chiếu**：Không có tham chiếu ngoài；三视图保持同一脸型与Trang phụcChi tiết。

### Prompt có thể sao chép
> 9:16 character turnaround sheet of Xutang, a 26-year-old East Asian woman with chin-length short black hair wearing a charcoal utility jacket, front and side views on neutral grey backdrop, no text.

## 导出Ghi chú

> 本段导出Ghi chú属于Độc lập二级Tiêu đề，不应拼入 IMG-XUTANG-SHEET 的Prompt có thể sao chép。
"""

STORYBOARD_MD = """\
# EP001 Phân cảnh

- **Cảnh không quay**：EP001-SC003（Lý do：顺延至下集冷开场）

<!--
## SHOT-EP001-999 · 假Cú máy
- Thời lượng：99s
-->

## Bố trí cảnh · EP001-SC001 · 监控室

- **方位约定**：黑色操作台在北侧，隔间门在南侧。
- **Nhân vật落位**：许棠站操作台前朝北。

## SHOT-EP001-001 · 电闸熄灭

- **Nguồn**：EP001-SC001「12:00，操作台指示灯忽然熄灭。许棠：是谁关了电闸？屏幕闪过 EP001-SC003」
- **Thời lượng**：4
- **Cỡ cảnh**：Cận cảnh
- **Chuyển động máy**：Cố định
- **Thiết kế xuất hiện**：《Thiết kế hình ảnh.md》·Nhân vật「许棠」（Chi phối：Ngoại hình、Trang phục）；《Thiết kế hình ảnh.md》·Bối cảnh「监控室」（Chi phối：Bố trí không gian、Ánh sáng）
- **Ảnh tham chiếu đầu vào**：Không（文生Khung đầu）。
- **Hình ảnh与Hành động**：操作台指示灯骤灭，许棠抬头追问“是谁关了电闸？”。

### Prompt khung đầu
> 9:16 medium close-up of Xutang in a charcoal utility jacket standing before a black control console with dark LCD monitors in a compact control room, cold blue residual glow on her face, no text.

## Bố trí cảnh · EP001-SC002 · 走廊

- **方位约定**：连廊南北向延伸，玻璃防火门在北端。
- **Nhân vật落位**：空镜无Nhân vậtTrong hình。

## SHOT-EP001-002 · 走廊读数

- **Nguồn**：EP001-SC002「[VO] Dr. Lin (low voice)：记录第二次读数。」
- **Thời lượng**：3
- **Cỡ cảnh**：Trung cảnh
- **Chuyển động máy**：缓慢前推
- **Thiết kế xuất hiện**：《Thiết kế hình ảnh.md》·Bối cảnh「走廊」（Chi phối：Bố trí không gian、应急灯光）
- **Ảnh tham chiếu đầu vào**：Không（文生Khung đầu）。
- **Hình ảnh与Hành động**：冷白应急灯照亮空荡连廊，Ngoài hình传来 Dr. Lin 的记录声。

### Prompt khung đầu
> 9:16 medium shot down a semi-open concrete corridor lit by cold-white overhead emergency light toward a glass fire door against rain outside, no people, no text.
"""

VIDEO_PROMPTS_MD = """\
# EP001 Prompt video

<!--
## MOTION-EP001-999 · 假动态
- Phân cảnh：SHOT-EP001-999
- Thời lượng：99
-->

## MOTION-EP001-001 · 电闸熄灭

- **Phân cảnh**：SHOT-EP001-001
- **Thời lượng**：4
- **Cách tạo**：Văn bản thành video
- **Ảnh tham chiếu đầu vào**：Không（Văn bản thành video）。
- **Hình ảnh mở đầu**：Xutang in a charcoal utility jacket stands before a black control console with LCD monitors in a dark control room.
- **Khung hình đầu**：指示灯刚灭，许棠扶住黑色操作台。
- **Diễn biến hành động**：指示灯熄灭 → 许棠猛抬头环顾并低声发问
- **Điểm cuối**：许棠目光停在门边暗处。

### Prompt có thể sao chép
> Xutang in a charcoal utility jacket stands before a black control console with LCD monitors in a dark control room. Indicator lights go dark; she looks up sharply and asks in Chinese, “是谁关了电闸？”. Static camera. No subtitles, no text.

## MOTION-EP001-002 · 走廊读数

<!--
## MOTION-EP001-002 · 旧版草稿
- Ảnh tham chiếu đầu vào：REF-BROKEN
-->
- **Phân cảnh**：SHOT-EP001-002
- **Thời lượng**：3
- **Cách tạo**：Văn bản thành video
* *Ảnh tham chiếu đầu vào*: Không（Văn bản thành video）。
- **Hình ảnh mở đầu**：Empty semi-open concrete corridor lit by cold-white overhead emergency light with a glass fire door ahead.
- **Khung hình đầu**：冷白应急灯亮着，半开放连廊空无一人。
- **Diễn biến hành động**：Cú máy沿走廊缓慢前推 → Ngoài hình男声沉稳播报读数
- **Điểm cuối**：Cú máy逼近北端玻璃防火门。

### Prompt có thể sao chép
> Empty semi-open concrete corridor lit by cold-white overhead emergency light with a glass fire door ahead. Slow push-in along the corridor while an off-screen calm male voice-over says in Chinese, “记录第二次读数。”. No subtitles, no text.

## 生产批次Ghi chú thêm

> 本段批次Ghi chú thêm属于Độc lập二级Tiêu đề，不应拼入 MOTION-EP001-002 的Prompt có thể sao chép。
"""

CUT_LIST_MD = """\
# EP001 Danh sách dựng

- **Thời lượng phim mục tiêu**：7.00 giây
- **Độ lớn âm thanh bàn giao**：-14 LUFS
- **Tỷ lệ khung và tốc độ khung**：1080×1920 30fps
- **Hạt phim**：2
- **Khớp nối cảnh**：开

<!--
## CUT-EP001-999 · 假Dựng phimđoạn
- Nguồn：MOTION-EP001-999 · Tập phim/EP001/Kết quả sản xuất/ghost.mp4
- Điểm vào：0.00
- Điểm ra：99.00
- Thời lượng：99.00
-->

## CUT-EP001-001 · 电闸熄灭

- **Nguồn**：MOTION-EP001-001 · Tập phim/EP001/Kết quả sản xuất/shot-001.mp4
- **Điểm vào**：0.00
- **Điểm ra**：4.00
- **Thời lượng**：4.00
- **Phụ đề**：是谁关了电闸？

## CUT-EP001-002 · 走廊读数

- **Nguồn**：MOTION-EP001-002 · Tập phim/EP001/Kết quả sản xuất/shot-002.mp4
- **Điểm vào**：0.00
- **Điểm ra**：3.00
- **Thời lượng**：3.00
- **Phụ đề**：记录第二次读数。

## 导出Ghi chú thêm

- **Thời lượng**：999.00
"""

REVIEW_MD = """\
# EP001 Thẩm định报告

- **Kết luận**：PROVISIONAL
- **Phạm vi**：Phân cảnh与Prompt联审

<!--
## blocker · REV-EP001-999 · 假阻断项
- Yêu cầu chỉnh sửa：注释里的假条目不应进入Thẩm địnhKết quả
-->

## major · REV-EP001-001 · 走廊Khung cuối光比待Quay người thật复核

- **规则**：SHT-10
- **Vị trí**：Phân cảnh.md · SHOT-EP001-002
- **Bằng chứng**：前推Điểm cuối靠近玻璃防火门时需确认Đêm mưa反光不遮挡门框Chi tiết。
- **Yêu cầu chỉnh sửa**：补齐走廊Khung cuối光比核验

## Điểm thu hút đã lược bỏ

- 原稿集尾天台铁门硬断（EP001-SC003）已顺延至 EP002 冷开场。
"""


class CrossScriptMarkdownParserParityTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.project = Path(self._tmpdir.name)
        (self.project / "short-drama.json").write_text(
            json.dumps(
                {
                    "schema_version": "2.0",
                    "project_id": "parity-demo",
                    "title": "夜班读数",
                    "format": {"target_seconds_per_episode": 60},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        self.episode = self.project / "Tập phim/EP001"
        self.episode.mkdir(parents=True)
        (self.episode / "Kịch bản.md").write_text(SCREENPLAY_MD, encoding="utf-8")
        (self.episode / "Thiết kế hình ảnh.md").write_text(SETTINGS_MD, encoding="utf-8")
        (self.episode / "Prompt ảnh.md").write_text(IMAGE_PROMPTS_MD, encoding="utf-8")
        (self.episode / "Phân cảnh.md").write_text(STORYBOARD_MD, encoding="utf-8")
        (self.episode / "Prompt video.md").write_text(VIDEO_PROMPTS_MD, encoding="utf-8")
        (self.episode / "Danh sách dựng.md").write_text(CUT_LIST_MD, encoding="utf-8")
        media_dir = self.episode / "Kết quả sản xuất"
        media_dir.mkdir()
        (media_dir / "shot-001.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42")
        (media_dir / "shot-002.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42")
        review_dir = self.project / "Thẩm định"
        review_dir.mkdir()
        (review_dir / "EP001-Thẩm định.md").write_text(REVIEW_MD, encoding="utf-8")

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_all_seven_scripts_agree_on_shared_episode_markdown(self) -> None:
        # 1. Core creator-document validator accepts the episode with zero false positives.
        errors = creator_check.validate_episode(self.episode, self.project)
        self.assertEqual(errors, [])

        # 2. Screenplay scenes, speakers, clock action lines, and HTML comments align.
        self.assertEqual(
            creator_check._screenplay_dialogue(SCREENPLAY_MD),
            {"许棠", "Dr. Lin"},
        )

        view_sp = creator_views.parse_screenplay(SCREENPLAY_MD)
        view_scene_ids = [scene["id"] for scene in view_sp["scenes"]]
        self.assertEqual(
            view_scene_ids,
            ["EP001-SC001", "EP001-SC002", "EP001-SC003"],
        )
        self.assertEqual(view_sp["scenes"][1]["space"], "Nội/Ngoại")
        view_dialogue = [
            (block["who"], block.get("tag") or "on_camera")
            for scene in view_sp["scenes"]
            for block in scene["blocks"]
            if block["k"] == "line"
        ]
        self.assertEqual(
            view_dialogue,
            [("许棠", "on_camera"), ("Dr. Lin", "VO")],
        )

        parsed_blocks, parsed_issues = duration_estimate.parse_screenplay(
            SCREENPLAY_MD.encode("utf-8"), frozenset({"许棠", "Dr. Lin"})
        )
        self.assertEqual(parsed_issues, [])
        parsed_scene_ids = [
            block["scene_id"]
            for block in parsed_blocks
            if block["kind"] == "scene_heading"
        ]
        parsed_speakers = [
            (block["speaker"], block.get("tag") or "on_camera")
            for block in parsed_blocks
            if block.get("speaker")
        ]
        self.assertEqual(parsed_scene_ids, view_scene_ids)
        self.assertEqual(parsed_speakers, [("许棠", "on_camera"), ("Dr. Lin", "VO")])

        de_blocks, de_meta = duration_estimate.parse_script_blocks(
            SCREENPLAY_MD.encode("utf-8")
        )
        self.assertEqual(de_meta["review_status"], "clean")
        self.assertEqual(de_meta["source_issue_count"], 0)
        de_scene_ids = [
            block["scene_id"] for block in de_blocks if block["kind"] == "scene_heading"
        ]
        de_speakers = [
            (block["speaker"], block.get("tag") or "on_camera")
            for block in de_blocks
            if block.get("speaker")
        ]
        self.assertEqual(de_scene_ids, view_scene_ids)
        self.assertEqual(de_speakers, [("许棠", "on_camera"), ("Dr. Lin", "VO")])

        # 3. Settings, interleaved scene blocking, unitless shot durations, and trailing ## cutoff align.
        view_settings = creator_views.parse_settings(SETTINGS_MD)
        setting_names = [(item["cat"], item["name"]) for item in view_settings["items"]]
        self.assertEqual(
            setting_names,
            [
                ("Nhân vật", "许棠"),
                ("Nhân vật", "Dr. Lin"),
                ("Bối cảnh", "监控室"),
                ("Bối cảnh", "走廊"),
            ],
        )
        corridor = next(
            item for item in view_settings["items"] if item["name"] == "走廊"
        )
        self.assertNotIn("自由Ghi chú thêmChương truyện", json.dumps(corridor, ensure_ascii=False))
        xutang = next(
            item for item in view_settings["items"] if item["name"] == "许棠"
        )
        self.assertEqual(xutang["designators"], ["Xutang"])
        self.assertEqual(len(xutang["locks"]), 1)
        self.assertEqual(xutang["locks"][0]["id"], "LOCK-XUTANG-JACKET")

        blockings = creator_views.parse_scene_blocking(STORYBOARD_MD)
        self.assertEqual(
            [item["scene"] for item in blockings],
            ["EP001-SC001", "EP001-SC002"],
        )
        view_sb = creator_views.parse_storyboard(STORYBOARD_MD)
        self.assertEqual(
            [(shot["id"], shot["sec"]) for shot in view_sb["shots"]],
            [("SHOT-EP001-001", 4.0), ("SHOT-EP001-002", 3.0)],
        )

        # 4. Prompt copyable blocks exclude trailing non-entry ## sections in both views and production_tool.
        img_prompt, img_bindings = production_tool._extract_markdown_source_defaults(
            self.project,
            source="Tập phim/EP001/Prompt ảnh.md",
            source_entry="IMG-XUTANG-SHEET",
        )
        self.assertEqual(img_bindings, [])
        self.assertIn("charcoal utility jacket", img_prompt)
        self.assertNotIn("导出Ghi chú", img_prompt)

        vid_prompt, vid_bindings = production_tool._extract_markdown_source_defaults(
            self.project,
            source="Tập phim/EP001/Prompt video.md",
            source_entry="MOTION-EP001-002",
        )
        self.assertEqual(vid_bindings, [])
        self.assertIn("记录第二次读数", vid_prompt)
        self.assertNotIn("批次Ghi chú thêm", vid_prompt)

        view_imgs = creator_views.parse_image_prompts(IMAGE_PROMPTS_MD)
        self.assertEqual([item["id"] for item in view_imgs], ["IMG-XUTANG-SHEET"])
        self.assertEqual(view_imgs[0]["prompt"], img_prompt)

        view_vids = creator_views.parse_video_prompts(VIDEO_PROMPTS_MD)
        self.assertEqual(
            [item["id"] for item in view_vids],
            ["MOTION-EP001-001", "MOTION-EP001-002"],
        )
        self.assertEqual(view_vids[1]["prompt"], vid_prompt)

        # 5. Cut list and quote-stripped scene coverage align between edit_tool and creator_views.
        delivery, cuts, unused = edit_tool.parse_cut_list(self.episode / "Danh sách dựng.md")
        self.assertEqual([cut.cut_id for cut in cuts], ["CUT-EP001-001", "CUT-EP001-002"])
        self.assertAlmostEqual(delivery.target_seconds or 0.0, 7.0)
        self.assertAlmostEqual(delivery.grain or 0.0, 2.0)
        self.assertTrue(delivery.shot_match)
        cut_findings = edit_tool.check_cuts(
            self.episode,
            cuts,
            self.project,
            probe=False,
            unused=unused,
            delivery=delivery,
        )
        self.assertEqual(cut_findings, [])

        view_cuts = creator_views.parse_cut_list(
            CUT_LIST_MD,
            {"MOTION-EP001-001": "SHOT-EP001-001", "MOTION-EP001-002": "SHOT-EP001-002"},
        )
        self.assertEqual(
            [item["id"] for item in view_cuts["cuts"]],
            ["CUT-EP001-001", "CUT-EP001-002"],
        )
        self.assertEqual(view_cuts["grain"], 2.0)
        self.assertTrue(view_cuts["shot_match"])

        # 6. Review verdict PROVISIONAL, Yêu cầu chỉnh sửa, HTML comment stripping, and Điểm thu hút đã lược bỏ align.
        view_rev = creator_views.parse_review(REVIEW_MD)
        self.assertEqual(view_rev["verdict"], "Chờ bổ sung tư liệu")
        self.assertEqual(view_rev["verdictTone"], "warn")
        self.assertEqual(
            [item["id"] for item in view_rev["findings"]],
            ["REV-EP001-001"],
        )
        self.assertEqual(view_rev["findings"][0]["fix"], "补齐走廊Khung cuối光比核验")
        self.assertEqual(len(view_rev["deleted_hooks"]), 1)
        self.assertIn("EP001-SC003", view_rev["deleted_hooks"][0])

    def test_fenced_html_comments_stay_intact_across_comment_strippers(self) -> None:
        sample = (
            "# Tiêu đề\n"
            "<!--\n"
            "## SHOT-EP001-999 · 注释Cú máy\n"
            "-->\n"
            "```markdown\n"
            "<!-- 代码围栏内的注释必须原样保留 -->\n"
            "```\n"
            "~~~\n"
            "<!-- 波浪线围栏内的注释也必须原样保留 -->\n"
            "~~~\n"
            "正文行<!-- 行内注释 -->结尾\n"
        )
        for name, stripper in (
            ("creator_markdown_check", creator_check._strip_html_comments),
            ("production_tool", production_tool._strip_html_comments),
            ("edit_tool", edit_tool._strip_html_comments),
        ):
            with self.subTest(script=name):
                cleaned = stripper(sample)
                self.assertEqual(cleaned.count("\n"), sample.count("\n"))
                self.assertNotIn("SHOT-EP001-999", cleaned)
                self.assertNotIn("行内注释", cleaned)
                self.assertIn("<!-- 代码围栏内的注释必须原样保留 -->", cleaned)
                self.assertIn("<!-- 波浪线围栏内的注释也必须原样保留 -->", cleaned)
                self.assertIn("正文行结尾", cleaned)

    def test_crlf_bom_cast_opus_group_and_inline_backtick_parity(self) -> None:
        # 1. Inline backtick `<!--` never swallows subsequent sections across all 4 strippers.
        backtick_sample = (
            "# Tiêu đề\r\n"
            "Ghi chú：请勿手写裸 `<!--` Khởi đầu符。\r\n"
            "## SHOT-EP001-001 · 真Cú máy\r\n"
            "- Thời lượng：4s（含半拍停顿）\r\n"
        )
        for name, stripper in (
            ("creator_markdown_check", creator_check._strip_html_comments),
            ("production_tool", production_tool._strip_html_comments),
            ("edit_tool", edit_tool._strip_html_comments),
        ):
            with self.subTest(script=name):
                cleaned = stripper(backtick_sample)
                self.assertIn("SHOT-EP001-001", cleaned)
                self.assertIn("Thời lượng：4s", cleaned)

        # 2. End-to-end CRLF + UTF-8 BOM + scene-head cast + known ASCII-colon speaker
        #    + curly quotes in Nguồn + .opus voice ref + GROUP-* across all 7 scripts.
        voice_dir = self.project / "Đầu vào/Âm thanh"
        voice_dir.mkdir(parents=True)
        opus_bytes = (
            b"OggS\x00\x02"
            + b"\x00" * 20
            + b"\x01\x13OpusHead\x01\x02\x38\x01\x80\xbb\x00\x00\x00\x00\x00"
        )
        (voice_dir / "xutang.opus").write_bytes(opus_bytes)
        (self.episode / "Kết quả sản xuất/group-01.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42")

        def to_bom_crlf(text: str) -> bytes:
            return ("\ufeff" + text.replace("\r\n", "\n").replace("\n", "\r\n")).encode("utf-8")

        screenplay_r4 = (
            "# EP001·夜班读数<!-- 场记尾注 -->\n\n"
            "## EP001-SC001 Nội · 监控室 · Đêm\n"
            "Nhân vật：许棠（女主、值班员）、Dr. Lin（顾问/研究员）。\n"
            "许棠：是谁关了电闸？\n\n"
            "Dr. Lin: Hold the line.\n\n"
            "## EP001-SC002 Ngoại · 天台 · Đêm\n\n"
            "狂风吹动天台铁门。\n"
        )
        settings_r4 = (
            "# EP001 Thiết kế hình ảnh\n\n"
            "- **Hình thức sản xuất**：写实Khung dọcPhim ngắn，9:16。\n"
            "- **Bối cảnh thời đại**：当下（2020 年代）；设备：液晶监视器；制服：深灰工装夹克；照明：冷白应急灯。\n\n"
            "## Nhân vật · 许棠\n\n"
            "- **Đặc điểm ngoại hình**：齐耳短黑发、深灰工装夹克。\n"
            "- **Tên dùng trong prompt**：Xutang\n"
            "- **Chất giọng nhân vật**：冷清女中音；不允许娇嗔气声\n"
            "- **Giọng tham chiếu**：Đầu vào/Âm thanh/xutang.opus（Vai trò：Âm sắc；Chi phối：Âm sắc、音区；Không được chi phối：Cảm xúc、录音混响；状态：创作者已Ghi chú）\n"
            "- **Khóa liên tục**：LOCK-XUTANG-JACKET《许棠深灰工装》（Cú máy：Trong hình；Mục prompt ảnh：IMG-XUTANG-SHEET）· Cụm từ cố định：charcoal utility jacket\n\n"
            "## Nhân vật · Dr. Lin\n\n"
            "- **Đặc điểm ngoại hình**：银边眼镜、白大褂。\n"
            "- **Tên dùng trong prompt**：Dr. Lin\n"
            "- **Chất giọng nhân vật**：沉稳低男中音；不允许激昂喊叫\n\n"
            "## Bối cảnh · 监控室\n\n"
            "- **Đặc điểm ngoại hình**：黑色操作台、液晶监视器阵列、冷蓝余光。\n"
        )
        storyboard_r4 = (
            "# EP001 Phân cảnh\n\n"
            "- **Cảnh không quay**：EP001-SC002（Lý do：顺延至下集冷开场）\n\n"
            "## SHOT-EP001-001 · 电闸熄灭\n\n"
            "- **Nguồn**：EP001-SC001 “许棠：是谁关了电闸？屏幕闪过 EP001-SC002”\n"
            "- **Thời lượng**：4s（含半拍停顿）\n"
            "- **Cỡ cảnh**：Cận cảnh\n"
            "- **Chuyển động máy**：Cố định\n"
            "- **Thiết kế xuất hiện**：《Thiết kế hình ảnh.md》·Nhân vật「许棠」（Chi phối：Ngoại hình、Trang phục）；《Thiết kế hình ảnh.md》·Bối cảnh「监控室」（Chi phối：Bố trí không gian）\n"
            "- **Ảnh tham chiếu đầu vào**：Không（文生Khung đầu）。\n"
            "- **Hình ảnh与Hành động**：许棠抬头追问是谁关了电闸。\n\n"
            "### Prompt khung đầu\n"
            "> 9:16 medium close-up of Xutang in a charcoal utility jacket before dark LCD monitors in a compact control room, no text.\n\n"
            "## SHOT-EP001-002 · 顾问回应\n\n"
            "- **Nguồn**：EP001-SC001 “Dr. Lin: Hold the line.”\n"
            "- **Thời lượng**：3s\n"
            "- **Cỡ cảnh**：Cận cảnh\n"
            "- **Chuyển động máy**：缓慢前推\n"
            "- **Thiết kế xuất hiện**：《Thiết kế hình ảnh.md》·Nhân vật「Dr. Lin」（Chi phối：Ngoại hình）；《Thiết kế hình ảnh.md》·Bối cảnh「监控室」（Chi phối：Bố trí không gian）\n"
            "- **Ảnh tham chiếu đầu vào**：Không（文生Khung đầu）。\n"
            "- **Hình ảnh与Hành động**：Dr. Lin 沉声回应稳住阵脚。\n\n"
            "### Prompt khung đầu\n"
            "> 9:16 medium close-up of Dr. Lin in silver-rimmed glasses and a white lab coat inside the dark control room, no text.\n"
        )
        video_r4 = (
            "# EP001 Prompt video\n\n"
            "## MOTION-EP001-001 · 电闸熄灭\n\n"
            "- **Phân cảnh**：SHOT-EP001-001\n"
            "- **Thời lượng**：4\n"
            "- **Cách tạo**：Văn bản thành video\n"
            "- **Ảnh tham chiếu đầu vào**：Không（Văn bản thành video）。\n"
            "- **Âm thanh tham chiếu**：REF-VOICE-XT（Thứ tự：1）· Đầu vào/Âm thanh/xutang.opus《许棠Âm sắc》（Vai trò：Âm sắc；Vai diễn：许棠；Chi phối：Âm sắc、音区；Không được chi phối：Cảm xúc、混响）\n"
            "- **Hình ảnh mở đầu**：Xutang in a charcoal utility jacket stands before dark LCD monitors.\n"
            "- **Khung hình đầu**：指示灯熄灭瞬间。\n"
            "- **Diễn biến hành động**：许棠抬头追问\n"
            "- **Điểm cuối**：许棠盯住门口。\n\n"
            "### Prompt có thể sao chép\n"
            "> Xutang in a charcoal utility jacket stands before dark LCD monitors in the control room and asks in Chinese, “是谁关了电闸？”. Static camera, no text.\n\n"
            "## MOTION-EP001-002 · 顾问回应\n\n"
            "- **Phân cảnh**：SHOT-EP001-002\n"
            "- **Thời lượng**：3\n"
            "- **Cách tạo**：Văn bản thành video\n"
            "- **Ảnh tham chiếu đầu vào**：Không（Văn bản thành video）。\n"
            "- **Hình ảnh mở đầu**：Dr. Lin in silver-rimmed glasses stands beside the console.\n"
            "- **Khung hình đầu**：Dr. Lin 抬手示意。\n"
            "- **Diễn biến hành động**：沉声开口回应\n"
            "- **Điểm cuối**：目光落在屏幕。\n\n"
            "### Prompt có thể sao chép\n"
            "> Dr. Lin in silver-rimmed glasses and a white lab coat stands in the dark control room and says in English, “Hold the line.”. Slow push-in, no text.\n\n"
            "## GROUP-EP001-01 · 监控室问答连拍\n\n"
            "- **Thành viên**：MOTION-EP001-001、MOTION-EP001-002\n"
            "- **Thời lượng**：7s\n"
            "- **Âm thanh tham chiếu**：REF-VOICE-XT（Thứ tự：1）· Đầu vào/Âm thanh/xutang.opus《许棠Âm sắc》（Vai trò：Âm sắc；Vai diễn：许棠；Chi phối：Âm sắc、音区；Không được chi phối：Cảm xúc、混响）\n"
            "- **Lý do**：同场紧邻Đối thoại一气呵成。\n\n"
            "### Prompt có thể sao chép\n"
            "> Shot 1 (0-4s): Xutang in a charcoal utility jacket before dark LCD monitors asks in Chinese, “是谁关了电闸？”. Shot 2 (4-7s): Cut to Dr. Lin in silver-rimmed glasses in the same control room saying in English, “Hold the line.”. No text.\n"
        )
        cuts_r4 = (
            "# EP001 Danh sách dựng\n\n"
            "- **Thời lượng phim mục tiêu**：7.00 giây\n"
            "- **Độ lớn âm thanh bàn giao**：-14 LUFS\n"
            "- **Tỷ lệ khung và tốc độ khung**：1080×1920 30fps\n\n"
            "## CUT-EP001-001 · 监控室问答连拍\n\n"
            "- **Nguồn**：GROUP-EP001-01 · Tập phim/EP001/Kết quả sản xuất/group-01.mp4\n"
            "- **Điểm vào**：0.00\n"
            "- **Điểm ra**：7.00\n"
            "- **Thời lượng**：7.00\n"
            "- **Phụ đề 1**：0.20-3.50 是谁关了电闸？\n"
            "- **Phụ đề 2**：4.10-6.80 Hold the line.\n"
        )

        (self.episode / "Kịch bản.md").write_bytes(to_bom_crlf(screenplay_r4))
        (self.episode / "Thiết kế hình ảnh.md").write_bytes(to_bom_crlf(settings_r4))
        (self.episode / "Prompt ảnh.md").write_bytes(to_bom_crlf(IMAGE_PROMPTS_MD))
        (self.episode / "Phân cảnh.md").write_bytes(to_bom_crlf(storyboard_r4))
        (self.episode / "Prompt video.md").write_bytes(to_bom_crlf(video_r4))
        (self.episode / "Danh sách dựng.md").write_bytes(to_bom_crlf(cuts_r4))

        self.assertEqual(creator_check.validate_episode(self.episode, self.project), [])

        docs_map = {
            name: (self.episode / name).read_text(encoding="utf-8")
            for name in (
                "Kịch bản.md",
                "Thiết kế hình ảnh.md",
                "Phân cảnh.md",
                "Prompt ảnh.md",
                "Prompt video.md",
                "Danh sách dựng.md",
            )
        }
        ep_view = creator_views.read_episode("EP001", docs_map, None)
        self.assertEqual(ep_view["problems"], [])
        self.assertEqual(
            [b["who"] for b in ep_view["script"]["scenes"][0]["blocks"] if b["k"] == "line"],
            ["许棠", "Dr. Lin"],
        )
        self.assertEqual([g["id"] for g in ep_view["videoGroups"]], ["GROUP-EP001-01"])
        self.assertEqual(ep_view["cutlist"]["cuts"][0]["motion"], "GROUP-EP001-01")
        self.assertEqual(ep_view["cutlist"]["cuts"][0]["shot"], "SHOT-EP001-001")
        self.assertEqual(
            ep_view["cutlist"]["cuts"][0]["group_shots"],
            ["SHOT-EP001-001", "SHOT-EP001-002"],
        )

        de_blocks, de_meta = duration_estimate.parse_script_blocks(
            (self.episode / "Kịch bản.md").read_bytes()
        )
        self.assertEqual(de_meta["review_status"], "clean")
        self.assertEqual(
            [b["speaker"] for b in de_blocks if b.get("speaker")],
            ["许棠", "Dr. Lin"],
        )

        grp_prompt, grp_bindings = production_tool._extract_markdown_source_defaults(
            self.project,
            source="Tập phim/EP001/Prompt video.md",
            source_entry="GROUP-EP001-01",
        )
        self.assertIn("Hold the line.", grp_prompt)
        self.assertEqual(len(grp_bindings), 1)
        self.assertEqual(grp_bindings[0]["role"], production_tool.AUDIO_REFERENCE_ROLE)
        self.assertTrue(grp_bindings[0]["path"].endswith("xutang.opus"))

        delivery, cuts, unused = edit_tool.parse_cut_list(self.episode / "Danh sách dựng.md")
        self.assertEqual(
            edit_tool.check_cuts(
                self.episode,
                cuts,
                self.project,
                probe=False,
                unused=unused,
                delivery=delivery,
            ),
            [],
        )

    def test_post_blockquote_comments_do_not_revive_sections_and_unused_splits_respect_parens(
        self,
    ) -> None:
        doc = (
            "## SHOT-EP001-001 · 开场\n"
            "- Thời lượng：4s\n\n"
            "### Prompt khung đầu\n"
            "> 屏幕上保留字面量 <!-- keep --> 代码片段。\n\n"
            "<!--\n"
            "## SHOT-EP001-999 · 已注释废镜\n"
            "- Thời lượng：99s\n"
            "-->\n\n"
            "## SHOT-EP001-002 · 收尾\n"
            "- Thời lượng：3s\n\n"
            "### Prompt khung đầu\n"
            "> 走廊尽头定格。\n"
            "<!-- Tập này完 -->\n"
        )
        for strip_fn in (
            lambda s: creator_check._strip_html_comments(s, preserve_copyable=True),
            lambda s: production_tool._strip_html_comments(s, preserve_copyable=True),
            lambda s: edit_tool._strip_html_comments(s, preserve_copyable=True),
        ):
            stripped = strip_fn(doc)
            self.assertIn("<!-- keep -->", stripped)
            self.assertNotIn("SHOT-EP001-999", stripped)
            self.assertNotIn("Tập này完", stripped)

        _, unclosed = creator_check._scan_html_comments(
            doc + "<!-- 未闭合尾注\n", preserve_copyable=True
        )
        self.assertTrue(unclosed)

        cut_md = (
            "# EP001 Danh sách dựng\n\n"
            "- Cú máy không dùng：MOTION-EP001-002（Cỡ cảnh过近；改用反应镜）；"
            "MOTION-EP001-003(Thời lượng不足;留作备选)\n\n"
            "## CUT-001 · 主镜\n"
            "- Nguồn：MOTION-EP001-001 · Tập phim/EP001/Kết quả sản xuất/video/group01.mp4\n"
            "- Điểm vào：0.00\n"
            "- Điểm ra：4.00\n"
            "- Thời lượng：4.00\n"
            "- Lý do lựa chọn：保留开门Hành động。\n"
        )
        view_cuts = creator_views.parse_cut_list(cut_md)
        self.assertEqual(
            view_cuts["unused"],
            [
                "MOTION-EP001-002（Cỡ cảnh过近；改用反应镜）",
                "MOTION-EP001-003(Thời lượng不足;留作备选)",
            ],
        )

    def test_bold_colon_inside_emphasis_parity_across_all_four_parsers(self) -> None:
        """All four Markdown parsers treat `- **字段：** 值` identically to `- **字段**：值`."""
        img_dir = self.project / "Đầu vào/Ảnh tham chiếu"
        img_dir.mkdir(parents=True, exist_ok=True)
        (img_dir / "xutang.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16)
        voice_dir = self.project / "Đầu vào/Âm thanh"
        voice_dir.mkdir(parents=True, exist_ok=True)
        (voice_dir / "xutang.wav").write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt ")

        settings_bold = (
            "# EP001 Thiết kế hình ảnh\n\n"
            "- **Hình thức sản xuất：** 写实Khung dọcPhim ngắn，9:16。\n"
            "- **Bối cảnh thời đại：** 当下（2020 年代）；设备：液晶监视器。\n\n"
            "## Nhân vật · 许棠\n\n"
            "- **Đặc điểm ngoại hình：** 齐耳短黑发、深灰工装夹克。\n"
            "- **Tên dùng trong prompt：** Xutang\n"
            "- **Chất giọng nhân vật：** 冷清女中音；不允许娇嗔气声\n"
            "- **Giọng tham chiếu：** Đầu vào/Âm thanh/xutang.wav（Vai trò：Âm sắc；Chi phối：Âm sắc、音区；Không được chi phối：Cảm xúc、混响；状态：创作者已Ghi chú）\n\n"
            "## Nhân vật · Dr. Lin\n\n"
            "- **Đặc điểm ngoại hình：** 银边眼镜、白大褂。\n"
            "- **Tên dùng trong prompt：** Không\n"
            "* *Chất giọng nhân vật:* 沉稳低男中音\n\n"
            "## Bối cảnh · 监控室\n\n"
            "- **Đặc điểm ngoại hình：** 黑色操作台、液晶监视器阵列。\n\n"
            "## Bối cảnh · 走廊\n\n"
            "- **Đặc điểm ngoại hình：** 水泥墙面、冷白应急灯。\n"
        )
        storyboard_bold = (
            "# EP001 Phân cảnh\n\n"
            "- **Cảnh không quay：** EP001-SC003（Lý do：顺延至下集）\n\n"
            "## SHOT-EP001-001 · 电闸熄灭\n\n"
            "- **Nguồn：** EP001-SC001「许棠：是谁关了电闸？」\n"
            "- **Thời lượng：** 4s\n"
            "- **Cỡ cảnh：** Cận cảnh\n"
            "- **Chuyển động máy：** Cố định\n"
            "- **Thiết kế xuất hiện：** 《Thiết kế hình ảnh.md》·Nhân vật「许棠」（Chi phối：Ngoại hình）；《Thiết kế hình ảnh.md》·Bối cảnh「监控室」（Chi phối：Bố trí không gian）\n"
            "- **Ảnh tham chiếu đầu vào：** REF-XUTANG（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/xutang.png《许棠定妆》（Vai trò：Ngoại hình；Chi phối：脸型、Trang phục；Không được chi phối：Hành động、Bố cục）\n"
            "- **Hình ảnh与Hành động：** 许棠抬头追问。\n\n"
            "### Prompt khung đầu\n"
            "> 9:16 close-up of Xutang before dark monitors, no text.\n\n"
            "## SHOT-EP001-002 · 走廊读数\n\n"
            "- **Nguồn：** EP001-SC002「[VO] Dr. Lin：记录第二次读数。」\n"
            "- **Thời lượng：** 3s\n"
            "- **Cỡ cảnh：** Trung cảnh\n"
            "- **Chuyển động máy：** 缓慢前推\n"
            "- **Thiết kế xuất hiện：** 《Thiết kế hình ảnh.md》·Bối cảnh「走廊」（Chi phối：Bố trí không gian）\n"
            "* *Ảnh tham chiếu đầu vào:* Không（文生Khung đầu）。\n"
            "- **Hình ảnh与Hành động：** 空镜走廊前推。\n\n"
            "### Prompt khung đầu\n"
            "> 9:16 medium shot down a concrete corridor, no people, no text.\n"
        )
        video_bold = (
            "# EP001 Prompt video\n\n"
            "## MOTION-EP001-001 · 电闸熄灭\n\n"
            "- **Phân cảnh：** SHOT-EP001-001\n"
            "- ***Thời lượng：*** 4s\n"
            "- **Cách tạo：** Ảnh thành video\n"
            "- **Ảnh tham chiếu đầu vào： ** REF-XUTANG（Thứ tự：1）· Đầu vào/Ảnh tham chiếu/xutang.png《许棠定妆》（Vai trò：Ngoại hình；Chi phối：脸型、Trang phục；Không được chi phối：Hành động、Bố cục）\n"
            "- **Âm thanh tham chiếu：** REF-VOICE-XT（Thứ tự：1）· Đầu vào/Âm thanh/xutang.wav《许棠Âm sắc》（Vai trò：Âm sắc；Vai diễn：许棠；Chi phối：Âm sắc、音区；Không được chi phối：Cảm xúc、混响）\n"
            "- **Khung hình đầu：** 许棠扶住操作台。\n"
            "- **Diễn biến hành động：** 抬头追问\n"
            "- **Điểm cuối：** 目光停在门口。\n\n"
            "### Prompt có thể sao chép\n"
            "> Xutang looks up sharply and asks in Chinese, “是谁关了电闸？”. Static camera, no text.\n\n"
            "## MOTION-EP001-002 · 走廊读数\n\n"
            "- **Phân cảnh：** SHOT-EP001-002\n"
            "- **Thời lượng：** 3s\n"
            "- **Cách tạo：** Văn bản thành video\n"
            "* *Ảnh tham chiếu đầu vào:* Không（Văn bản thành video）。\n"
            "- **Hình ảnh mở đầu：** Empty concrete corridor lit by cold emergency light.\n"
            "- **Khung hình đầu：** 走廊空无一人。\n"
            "- **Diễn biến hành động：** 缓慢前推\n"
            "- **Điểm cuối：** 靠近防火门。\n\n"
            "### Prompt có thể sao chép\n"
            "> Slow push-in down empty corridor while voice-over says in Chinese, “记录第二次读数。”. No text.\n"
        )
        cuts_bold = (
            "# EP001 Danh sách dựng\n\n"
            "- **Thời lượng phim mục tiêu：** 7.00 giây\n"
            "- **Độ lớn âm thanh bàn giao：** -14 LUFS\n"
            "- **Tỷ lệ khung và tốc độ khung：** 1080×1920 30fps\n"
            "- ***Cú máy không dùng：*** MOTION-EP001-002（测试备选）\n\n"
            "## CUT-EP001-001 · 电闸熄灭\n\n"
            "- **Nguồn：** MOTION-EP001-001 · Tập phim/EP001/Kết quả sản xuất/shot-001.mp4\n"
            "- **Điểm vào：** 0.00\n"
            "- **Điểm ra：** 4.00\n"
            "- ***Thời lượng：*** 4.00\n"
            "- **Phụ đề：** 是谁关了电闸？\n"
            "- **Chữ trên hình：** 0.50-2.50 Thẻ chữ 00:00 断电\n"
        )

        (self.episode / "Thiết kế hình ảnh.md").write_text(settings_bold, encoding="utf-8")
        (self.episode / "Phân cảnh.md").write_text(storyboard_bold, encoding="utf-8")
        (self.episode / "Prompt video.md").write_text(video_bold, encoding="utf-8")
        (self.episode / "Danh sách dựng.md").write_text(cuts_bold, encoding="utf-8")

        # 1. creator_markdown_check
        self.assertEqual(creator_check.validate_episode(self.episode, self.project), [])

        # 2. creator_views
        view_settings = creator_views.parse_settings(settings_bold)
        self.assertEqual(view_settings["form"], "写实Khung dọcPhim ngắn，9:16")
        self.assertEqual(view_settings["items"][0]["designators"], ["Xutang"])
        view_vids = creator_views.parse_video_prompts(video_bold)
        self.assertEqual(view_vids[0]["shot"], "SHOT-EP001-001")
        self.assertEqual(view_vids[0]["mode"], "Ảnh thành video")
        self.assertEqual(view_vids[0]["chain"], "抬头追问")
        self.assertEqual(view_vids[0]["sec"], 4.0)
        view_cuts = creator_views.parse_cut_list(cuts_bold)
        self.assertEqual(view_cuts["target"], 7.0)
        self.assertEqual(view_cuts["unused"], ["MOTION-EP001-002（测试备选）"])
        self.assertEqual(len(view_cuts["cuts"]), 1)
        self.assertEqual(view_cuts["cuts"][0]["subs"][0]["text"], "是谁关了电闸？")

        # 3. production_tool (must NOT drop REF-XUTANG or REF-VOICE-XT!)
        prompt_text, bindings = production_tool._extract_markdown_source_defaults(
            self.project,
            source="Tập phim/EP001/Prompt video.md",
            source_entry="MOTION-EP001-001",
        )
        self.assertIn("是谁关了电闸", prompt_text)
        self.assertEqual(len(bindings), 2)
        self.assertEqual(
            {b["path"] for b in bindings},
            {"Đầu vào/Ảnh tham chiếu/xutang.png", "Đầu vào/Âm thanh/xutang.wav"},
        )

        # 4. edit_tool
        delivery, cuts, unused = edit_tool.parse_cut_list(self.episode / "Danh sách dựng.md")
        self.assertAlmostEqual(delivery.target_seconds or 0.0, 7.0)
        self.assertEqual(unused, view_cuts["unused"])
        self.assertEqual(len(cuts), 1)
        self.assertEqual(cuts[0].cut_id, "CUT-EP001-001")
        self.assertEqual(cuts[0].subtitles[0][2], "是谁关了电闸？")
        self.assertEqual(cuts[0].screen_texts[0].style, "Thẻ chữ")

    def test_vendored_shared_helpers_stay_in_sync(self) -> None:
        """Build-time vendored helpers in skills/*/scripts match src/_shared/ verbatim."""
        sync_shared = _load_script("parity_sync_shared", "tools/sync_shared.py")
        self.assertEqual(sync_shared.check_sync(SUITE), [])

        canonical = _load_script("parity_shared_cn_num", "src/_shared/cn_num.py")
        novel_index = _load_script(
            "parity_novel_index",
            "skills/short-drama-novel-analyze/scripts/novel_index.py",
        )
        episode_intake = _load_script(
            "parity_episode_intake",
            "skills/short-drama-develop/scripts/episode_intake.py",
        )
        cases = (
            ("\u4e00", 1),
            ("十五", 15),
            ("两百零三", 203),
            ("两零八", 208),
            ("一千零十五", 1015),
            ("二十零三", None),
            ("一百零二十", None),
            ("一两三", None),
        )
        for token, expected in cases:
            self.assertEqual(canonical.chinese_to_int(token), expected)
            self.assertEqual(novel_index.chinese_to_int(token), expected)
            self.assertEqual(episode_intake.chinese_to_int(token), expected)


class CrossSkillRuleTierParityTests(unittest.TestCase):
    TIERS = {
        "structural_invariant",
        "reviewed_invariant",
        "craft_default",
        "taste_option",
    }
    RULE_ROW_RE = re.compile(
        r"^\|\s*`?([A-Z]{3}-\d{2})`?\s*\|\s*`?([a-z_]+)`?\s*\|",
        re.MULTILINE,
    )
    RULE_DETAIL_ROW_RE = re.compile(
        r"^\|\s*`?([A-Z]{3}-\d{2})`?\s*\|\s*`?([a-z_]+)`?\s*\|\s*(.+?)\s*\|$",
        re.MULTILINE,
    )
    INLINE_TIER_RE = re.compile(
        r"\b([A-Z]{3}-\d{2})\b(?:\s*[·:：]\s*|\s*[（(]\s*)"
        r"`?(structural_invariant|reviewed_invariant|craft_default|taste_option)`?"
    )
    VERBATIM_SHARED_CON_RULES = frozenset({"CON-01", "CON-02", "CON-07"})

    def _stage_contract_registry(self) -> dict[str, tuple[str, list[str]]]:
        registry: dict[str, tuple[str, list[str]]] = {}
        for path in sorted((SUITE / "skills").glob("*/references/trach-nhiem-va-quy-tac.md")):
            rel = str(path.relative_to(SUITE))
            for rule_id, tier in self.RULE_ROW_RE.findall(
                path.read_text(encoding="utf-8")
            ):
                self.assertIn(
                    tier,
                    self.TIERS,
                    f"{rel}: {rule_id} uses unknown rule tier {tier!r}",
                )
                if rule_id in registry:
                    existing_tier, owners = registry[rule_id]
                    self.assertTrue(
                        rule_id.startswith("CON-"),
                        f"{rule_id} declared in multiple stage contracts: {owners + [rel]}",
                    )
                    self.assertEqual(
                        tier,
                        existing_tier,
                        f"{rule_id} tier conflict between {owners} ({existing_tier}) and {rel} ({tier})",
                    )
                    owners.append(rel)
                else:
                    registry[rule_id] = (tier, [rel])
        return registry

    def _stage_contract_descriptions(
        self,
    ) -> dict[str, dict[str, tuple[str, str]]]:
        contracts: dict[str, dict[str, tuple[str, str]]] = {}
        for path in sorted((SUITE / "skills").glob("*/references/trach-nhiem-va-quy-tac.md")):
            skill = path.relative_to(SUITE / "skills").parts[0]
            rows: dict[str, tuple[str, str]] = {}
            for rule_id, tier, desc in self.RULE_DETAIL_ROW_RE.findall(
                path.read_text(encoding="utf-8")
            ):
                rows[rule_id] = (tier, " ".join(desc.split()))
            contracts[skill] = rows
        return contracts

    def test_shared_continuity_rules_keep_canonical_text_across_stage_contracts(
        self,
    ) -> None:
        contracts = self._stage_contract_descriptions()
        shared_skills = (
            "short-drama-assets",
            "short-drama-storyboard",
            "short-drama-video-prompts",
        )
        for skill in shared_skills:
            self.assertIn(skill, contracts)

        con_sets = {
            skill: {rid for rid in contracts[skill] if rid.startswith("CON-")}
            for skill in shared_skills
        }
        canonical_ids = con_sets[shared_skills[0]]
        self.assertTrue(canonical_ids)
        for skill in shared_skills[1:]:
            self.assertEqual(
                con_sets[skill],
                canonical_ids,
                f"{skill} CON-* rule ID set differs from {shared_skills[0]}",
            )

        for rule_id in sorted(canonical_ids):
            tier_map = {skill: contracts[skill][rule_id][0] for skill in shared_skills}
            self.assertEqual(
                len(set(tier_map.values())),
                1,
                f"{rule_id} tier mismatch across shared contracts: {tier_map}",
            )
            tier = next(iter(tier_map.values()))
            if rule_id in self.VERBATIM_SHARED_CON_RULES or tier == "structural_invariant":
                desc_map = {
                    skill: contracts[skill][rule_id][1] for skill in shared_skills
                }
                self.assertEqual(
                    len(set(desc_map.values())),
                    1,
                    f"{rule_id} description text drifted across stage contracts: {desc_map}",
                )

    def test_every_referenced_rule_id_and_tier_matches_stage_contracts(self) -> None:
        registry = self._stage_contract_registry()
        self.assertGreaterEqual(len(registry), 100)
        blocking_tiers = {"structural_invariant", "reviewed_invariant"}
        non_blocking = [
            f"{rule_id} ({tier} in {owners})"
            for rule_id, (tier, owners) in sorted(registry.items())
            if tier not in blocking_tiers
        ]
        self.assertEqual(
            non_blocking,
            [],
            "trach-nhiem-va-quy-tac.md tables may declare only blocking invariants",
        )
        prefixes = sorted({rule_id.split("-")[0] for rule_id in registry})
        rule_token_re = re.compile(
            r"(?<![A-Z0-9-])((?:" + "|".join(prefixes) + r")-\d{2})(?![A-Z0-9-])"
        )
        skill_owned_rules: dict[str, set[str]] = {}
        for rule_id, (_, owners) in registry.items():
            for owner in owners:
                skill_name = Path(owner).parts[1]
                skill_owned_rules.setdefault(skill_name, set()).add(rule_id)

        undefined_mentions: list[str] = []
        foreign_mentions: list[str] = []
        tier_mismatches: list[str] = []

        for path in sorted((SUITE / "skills").rglob("*.md")):
            rel = str(path.relative_to(SUITE))
            skill_name = path.relative_to(SUITE / "skills").parts[0]
            text = path.read_text(encoding="utf-8")

            for match in rule_token_re.finditer(text):
                rule_id = match.group(1)
                if rule_id not in registry:
                    undefined_mentions.append(f"{rel}: {rule_id}")
                elif (
                    skill_name != "short-drama-review"
                    and rule_id not in skill_owned_rules.get(skill_name, set())
                ):
                    foreign_mentions.append(f"{rel}: {rule_id}")

            for rule_id, tier in self.RULE_ROW_RE.findall(text):
                if tier in self.TIERS and rule_id in registry:
                    expected_tier = registry[rule_id][0]
                    if tier != expected_tier:
                        tier_mismatches.append(
                            f"{rel}: table row {rule_id} has {tier}, expected {expected_tier}"
                        )

            for match in self.INLINE_TIER_RE.finditer(text):
                rule_id, tier = match.group(1), match.group(2)
                if rule_id in registry:
                    expected_tier = registry[rule_id][0]
                    if tier != expected_tier:
                        tier_mismatches.append(
                            f"{rel}: inline {match.group(0)!r} has {tier}, expected {expected_tier}"
                        )

        self.assertEqual(undefined_mentions, [])
        self.assertEqual(foreign_mentions, [])
        self.assertEqual(tier_mismatches, [])

    def test_review_references_cover_all_upstream_blocking_rules_with_matching_tiers(
        self,
    ) -> None:
        """short-drama-review/references/ covers 100% of upstream blocking rules with matching tiers."""
        registry = self._stage_contract_registry()
        upstream = {
            rule_id: tier
            for rule_id, (tier, owners) in registry.items()
            if any(Path(owner).parts[1] != "short-drama-review" for owner in owners)
        }
        self.assertEqual(len(upstream), 100)

        rule_token_re = re.compile(r"(?<![A-Z0-9-])([A-Z]{3}-\d{2})(?![A-Z0-9-])")
        tier_re = re.compile(
            r"`?(structural_invariant|reviewed_invariant|craft_default|taste_option)`?"
        )
        grouped_re = re.compile(
            r"((?:`?[A-Z]{3}-\d{2}`?(?:\s*[、,/]\s*|\s+))*`?[A-Z]{3}-\d{2}`?)"
            r"\s*(?:·|[:：]|，均为|均为)\s*"
            r"`?(structural_invariant|reviewed_invariant|craft_default|taste_option)`?"
        )

        covered_tiers: dict[str, set[str]] = {}
        tier_mismatches: list[str] = []

        review_refs = sorted(
            path
            for path in (SUITE / "skills/short-drama-review/references").glob("*.md")
            if path.name != "trach-nhiem-va-quy-tac.md"
        )
        self.assertTrue(review_refs)

        for path in review_refs:
            rel = str(path.relative_to(SUITE))
            current_group_tier: str | None = None
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("- "):
                    heading = re.match(r"^- \*\*([^*]+)\*\*", line)
                    tiers = tier_re.findall(heading.group(1)) if heading else []
                    unique_tiers = set(tiers)
                    if len(unique_tiers) == 1 and next(iter(unique_tiers)) in {
                        "structural_invariant",
                        "reviewed_invariant",
                    }:
                        current_group_tier = next(iter(unique_tiers))
                    else:
                        current_group_tier = None
                elif not line.startswith("  "):
                    current_group_tier = None

                for rules_blob, tier in grouped_re.findall(line):
                    for rule_id in rule_token_re.findall(rules_blob):
                        if rule_id in upstream:
                            covered_tiers.setdefault(rule_id, set()).add(tier)
                            if tier != upstream[rule_id]:
                                tier_mismatches.append(
                                    f"{rel}: {rule_id} declares {tier}, expected {upstream[rule_id]}"
                                )

                if current_group_tier and line.startswith("  - "):
                    for rule_id in rule_token_re.findall(line):
                        if rule_id in upstream:
                            covered_tiers.setdefault(rule_id, set()).add(
                                current_group_tier
                            )
                            if current_group_tier != upstream[rule_id]:
                                tier_mismatches.append(
                                    f"{rel}: {rule_id} under {current_group_tier}, expected {upstream[rule_id]}"
                                )

        missing = sorted(set(upstream) - set(covered_tiers))
        self.assertEqual(
            missing,
            [],
            f"Upstream blocking rules missing from short-drama-review/references/: {missing}",
        )
        self.assertEqual(tier_mismatches, [])


if __name__ == "__main__":
    unittest.main()
