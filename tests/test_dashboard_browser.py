"""Real-browser regressions for creator-facing Dashboard behaviour."""

import json
import os
import re
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import quote

try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:  # pragma: no cover - exercised by dependency-free local runs
    if os.environ.get("DASHBOARD_BROWSER_REQUIRED") == "1":
        raise
    expect = sync_playwright = None

from tests.test_dashboard_server import (
    EXAMPLE,
    PIXEL,
    STILL_CUT_LIST,
    create_server,
    make_creator_project,
    make_project,
)

NO_OVERFLOW = """() => {
  const width = document.documentElement.clientWidth;
  const escaped = [...document.querySelectorAll('body *')].filter((node) => {
    const box = node.getBoundingClientRect();
    if (!box.width || box.right <= width + 1) return false;
    for (let parent = node.parentElement; parent; parent = parent.parentElement) {
      if (['auto', 'hidden', 'scroll'].includes(getComputedStyle(parent).overflowX)) return false;
    }
    return true;
  });
  return [document.documentElement.scrollWidth - width, escaped.slice(0, 5).map((node) => node.tagName + '.' + node.className)];
}"""


class Browser:
    """One server over a temporary workspace and one Chromium, shared by a test class."""

    @classmethod
    def start(cls, workspace: Path) -> None:
        cls.server = create_server(workspace, port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        host, port = cls.server.server_address[:2]
        cls.origin = f"http://{host}:{port}"
        cls.url = f"{cls.origin}/#{cls.server.access_token}"
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)

    @classmethod
    def stop(cls) -> None:
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def open(self, width: int = 1440, height: int = 900, route: str = "#/", **options):
        context = self.browser.new_context(
            viewport={"width": width, "height": height}, reduced_motion="reduce", **options
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.goto(self.url)
        expect(page.locator("#view")).to_have_attribute("data-state", "ready")
        if route != "#/":
            self.go(page, route)
        return page

    @staticmethod
    def go(page, route: str) -> None:
        page.evaluate("(hash) => { location.hash = hash; }", route)
        page.wait_for_function(
            "(hash) => { const v = document.querySelector('#view'); return v.dataset.route === hash && v.dataset.state === 'ready'; }",
            arg=route,
        )

    def assertNoHorizontalOverflow(self, page) -> None:
        extra, escaped = page.evaluate(NO_OVERFLOW)
        self.assertEqual((extra, escaped), (0, []))


@unittest.skipUnless(sync_playwright, "Playwright is unavailable")
class CreatorDeskBrowserTests(Browser, unittest.TestCase):
    """The stage views over a creator-first project with a cut list, media and a review."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory()
        workspace = Path(cls.temporary.name)
        cls.project = workspace / "creator"
        make_creator_project(cls.project)
        for number in range(3, 9):
            (cls.project / f"Tập phim/EP{number:03d}").mkdir()
        cls.start(workspace)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.stop()
        cls.temporary.cleanup()

    def test_overview_lists_every_episode_and_leads_with_what_must_change(self) -> None:
        page = self.open()
        rows = page.locator(".matrix tbody tr")
        self.assertEqual(
            rows.evaluate_all("nodes => nodes.map((node) => node.dataset.episode)"),
            [f"EP{number:03d}" for number in range(1, 9)],
        )
        first = rows.first
        self.assertEqual(
            first.locator(".pip[data-on='1']").evaluate_all("nodes => nodes.map((node) => node.dataset.stage)"),
            ["script", "settings", "board", "imgp", "vidp", "cut", "film", "review"],
        )
        todos = page.locator("#nextSteps .todo")
        self.assertEqual(
            todos.evaluate_all("nodes => nodes.map((node) => node.dataset.ep)"), ["EP001", "EP002", "EP003"]
        )
        expect(todos.first).to_contain_text("bắt buộc sửa")
        # Series status badge derives from actual episode progress instead of staying stuck on Đang thực hiện.
        expect(page.locator(".hero-t .eyebrow")).to_have_text("Toàn phim · Cần chỉnh sửa")
        rows.nth(1).click()
        page.wait_for_function("() => location.hash === '#/EP002'")

    def test_creator_first_overview_avoids_redundant_status_fetch_and_shows_cut_only_duration(self) -> None:
        episode = self.project / "Tập phim/EP004"
        (episode / "Danh sách dựng.md").write_text(STILL_CUT_LIST, encoding="utf-8")
        self.addCleanup(lambda: (episode / "Danh sách dựng.md").unlink())
        status_requests: list[str] = []
        context = self.browser.new_context(
            viewport={"width": 1440, "height": 900}, reduced_motion="reduce"
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.on(
            "request",
            lambda req: status_requests.append(req.url) if "/api/status" in req.url else None,
        )
        page.goto(self.url)
        expect(page.locator("#view")).to_have_attribute("data-state", "ready")
        self.assertEqual(status_requests, [])
        ep004_row = page.locator('.matrix tbody tr[data-episode="EP004"]')
        expect(ep004_row).to_contain_text("0:07")

    def test_copy_to_assistant_puts_a_request_on_the_clipboard_instead_of_producing(self) -> None:
        page = self.open()
        page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)
        page.locator("#nextSteps .todo").first.get_by_role("button", name="Sao chép cho trợ lý").click()
        expect(page.locator("#toast")).to_contain_text("Đã sao chép")
        self.assertEqual(
            page.evaluate("() => navigator.clipboard.readText()"),
            "Hãy sửa trước 1 mục bắt buộc của EP001 (REV-001) theo nhận xét thẩm định.",
        )

    def test_the_stage_bar_is_the_episodes_progress(self) -> None:
        page = self.open(route="#/EP001")
        tabs = page.locator("#stagebar .tab")
        self.assertEqual(
            tabs.evaluate_all("nodes => nodes.map((node) => node.querySelector('.lbl').textContent)"),
            ["Tổng quan", "Kịch bản", "Thiết kế", "Phân cảnh", "Prompt", "Phim hoàn chỉnh", "Thẩm định"],
        )
        expect(page.locator('#stagebar [data-stage="board"] .meta')).to_have_text("22 cú máy")
        expect(page.locator('#stagebar [data-stage="review"] .dot')).to_have_class("dot warn")
        page.locator('#stagebar [data-stage="script"]').click()
        page.wait_for_function("() => location.hash === '#/EP001/script'")
        expect(page.locator('#stagebar [aria-current="page"]')).to_have_attribute("data-stage", "script")
        self.go(page, "#/EP002")
        expect(page.locator('#stagebar [data-stage="board"] .meta')).to_have_text("Chưa viết")

    def test_rhythm_strip_is_proportional_and_metrics_follow_the_profile(self) -> None:
        page = self.open(route="#/EP001/board")
        bars = page.locator(".strip-bars .sb")
        expect(bars).to_have_count(22)
        widths = bars.evaluate_all("nodes => nodes.map((node) => node.getBoundingClientRect().width)")
        # SHOT-002 is 4 s and SHOT-003 is 2 s: twice the width, less the gap.
        self.assertAlmostEqual(widths[1] / widths[2], 2, delta=0.15)
        expect(page.locator('.sb[data-shot="SHOT-EP001-006"]')).to_have_class(re.compile(r"\bunsized\b"))
        expect(page.locator(".sb .cl")).to_have_count(11)
        cards = page.locator("#boardMetrics .gauge")
        # A target without a tolerance is reported as a distance, not judged.
        expect(cards.nth(0)).to_contain_text(re.compile(r"Mục tiêu 60 giây · (dài hơn|ngắn hơn) [\d.]+ giây"))
        expect(cards.nth(0).locator(".status")).to_have_count(0)
        expect(cards.nth(2)).to_contain_text("50%")
        expect(cards.nth(3)).to_contain_text("Lưu ý")
        # The one bound start frame is shown; the others are shot-size diagrams.
        expect(page.locator(".shot .thumb img")).to_have_count(1)

    def test_the_shot_drawer_follows_the_strip_and_the_keyboard(self) -> None:
        page = self.open(route="#/EP001/board")
        page.locator('.sb[data-shot="SHOT-EP001-004"]').click()
        page.wait_for_function("() => location.hash === '#/EP001/board/SHOT-EP001-004'")
        drawer = page.locator("#inspector")
        expect(drawer).to_be_visible()
        expect(drawer.locator(".ins-head .t")).to_have_text("Bàn tay không dấu kim")
        expect(page.locator(".sb.sel")).to_have_attribute("data-shot", "SHOT-EP001-004")
        page.keyboard.press("ArrowRight")
        page.wait_for_function("() => location.hash === '#/EP001/board/SHOT-EP001-005'")
        expect(drawer.locator(".ins-head .id")).to_have_text("SHOT-EP001-005")
        page.keyboard.press("Escape")
        page.wait_for_function("() => location.hash === '#/EP001/board'")
        expect(drawer).to_be_hidden()

    def test_script_reads_as_a_screenplay_with_links_from_the_cut_list(self) -> None:
        page = self.open(route="#/EP001/script")
        expect(page.locator(".slug")).to_have_count(2)
        expect(page.locator(".dlg")).to_have_count(12)
        expect(page.locator(".dlg.vo").first).to_contain_text("Kiếp trước, tôi chết trên giường bệnh.")
        expect(page.locator(".onscreen")).to_have_count(5)
        # A line links to a shot only where the cut list quotes it as a subtitle.
        quoted = page.locator('.dlg[data-line="Cậu nghe hết rồi đấy. Mảng truyền thông mới của ta vẫn trắng tay."] .shotref')
        expect(quoted).to_have_attribute("href", "#/EP001/board/SHOT-EP001-002")
        expect(page.locator('.dlg[data-line="Trắng tay càng hay."] .shotref')).to_have_count(0)
        expect(page.locator('.dlg .shotref[href$="SHOT-EP001-001"]')).to_have_count(1)
        page.locator(".slug .go").first.click()
        page.wait_for_function("() => location.hash === '#/EP001/board?scene=EP001-SC001'")
        expect(page.locator(".shot")).to_have_count(13)
        expect(page.locator(".blocking-card")).to_have_count(1)
        expect(page.locator('.blocking-card[data-scene="EP001-SC001"] dd').first).to_contain_text("Bàn làm việc")
        page.locator(".shot").first.click()
        expect(page.locator("#insBlocking")).to_contain_text("Phía đặt máy")

    def test_settings_cards_show_locks_and_filter_the_storyboard(self) -> None:
        page = self.open(route="#/EP001/settings")
        card = page.locator('.asset[data-entry="Giang Thần"]')
        expect(card.locator(".lock .surface")).to_have_text("pine-green lapel service jacket")
        expect(card.locator(".pstrip i")).to_have_count(22)
        expect(card.locator(".pstrip i.lk")).to_have_count(11)
        expect(page.locator(".era .p")).to_have_text("Hiện tại (thập niên 2020)")
        card.get_by_role("link", name="Lọc trong phân cảnh").click()
        page.wait_for_function("() => location.hash.startsWith('#/EP001/board?entity=')")
        expect(page.locator(".filter-note")).to_contain_text("Giang Thần")
        expect(page.locator(".shot")).to_have_count(13)

    def test_prompts_copy_verbatim_and_count_what_was_copied(self) -> None:
        page = self.open(route="#/EP001/prompts/video")
        page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)
        source = (EXAMPLE / "Prompt video.md").read_text(encoding="utf-8").split("\n")
        first = source[source.index("### Prompt có thể sao chép") + 1][2:]
        expect(page.locator("#copyProgress")).to_have_text("0 / 22")
        page.locator(".copybar").get_by_role("button", name="Sao chép mục kế tiếp").click()
        expect(page.locator("#copyProgress")).to_have_text("1 / 22")
        self.assertEqual(page.evaluate("() => navigator.clipboard.readText()"), first)
        expect(page.locator('.pcard[data-key="MOTION-EP001-001"]')).to_have_class(re.compile(r"\bcopied\b"))
        page.get_by_role("button", name="Xóa đánh dấu").click()
        expect(page.locator("#copyProgress")).to_have_text("0 / 22")

    def test_film_view_lays_the_cut_list_on_a_timeline(self) -> None:
        page = self.open(route="#/EP001/film")
        expect(page.locator(".tl-cut")).to_have_count(3)
        expect(page.locator(".tl-sub")).to_have_count(3)
        expect(page.locator(".tl-txt")).to_have_count(4)
        expect(page.locator(".tl-sfx")).to_have_count(2)
        expect(page.locator("#film")).to_have_count(1)
        widths = page.locator(".tl-cut").evaluate_all("nodes => nodes.map((node) => node.getBoundingClientRect().width)")
        self.assertAlmostEqual(widths[1] / widths[2], 2, delta=0.1)
        page.locator("#r-CUT-EP001-002").click()
        expect(page.locator("#r-CUT-EP001-002")).to_have_class(re.compile(r"\bon\b"))
        expect(page.locator("#nowCut")).to_contain_text("Bốn tài khoản, bốn người theo dõi")
        # Clips come only from Nguồn: SHOT-002 has a file named after it, and still waits.
        self.go(page, "#/EP001/film/clips")
        tiles = page.locator("[data-shot-tile]")
        self.assertEqual(tiles.evaluate_all("nodes => nodes.filter((node) => node.dataset.hasClip === '1').map((node) => node.dataset.shotTile)"), ["SHOT-EP001-001"])

    def test_film_view_marks_still_cuts_and_lays_voice_lines_on_their_own_track(self) -> None:
        episode = self.project / "Tập phim/EP003"
        (episode / "Danh sách dựng.md").write_text(STILL_CUT_LIST, encoding="utf-8")
        (episode / "Kết quả sản xuất/images").mkdir(parents=True)
        (episode / "Kết quả sản xuất/images/002.png").write_bytes(PIXEL)
        self.addCleanup(lambda: (episode / "Danh sách dựng.md").unlink())
        page = self.open(route="#/EP003/film")
        expect(page.locator(".tl-cut")).to_have_count(3)
        self.assertEqual(
            page.locator(".tl-cut").evaluate_all("nodes => nodes.map((node) => node.classList.contains('still'))"),
            [False, True, True],
        )
        expect(page.locator(".tl-voice")).to_have_count(4)
        expect(page.locator(".tl-sfx:not(.tl-voice)")).to_have_count(1)
        lefts = page.locator(".tl-voice").evaluate_all("nodes => nodes.map((node) => node.getBoundingClientRect().left)")
        self.assertEqual(lefts, sorted(lefts))
        # The last cut's line is a J-cut: it is heard before its picture starts.
        cut_left = page.locator(".tl-cut").nth(2).evaluate("node => node.getBoundingClientRect().left")
        self.assertLess(lefts[-1], cut_left)
        expect(page.locator("#r-CUT-EP001-002")).to_contain_text("Ảnh tĩnh · Tiến máy 2.5%/giây")
        expect(page.locator("#r-CUT-EP001-002")).to_contain_text("S_room.mp3")
        expect(page.locator("#r-CUT-EP001-003")).to_contain_text("Ảnh tĩnh · Cố định")
        expect(page.locator("#r-CUT-EP001-002")).to_contain_text("L02.mp3")

    def test_review_findings_link_to_where_they_are(self) -> None:
        page = self.open(route="#/EP001/review")
        finding = page.locator("#f-REV-001")
        expect(finding).to_contain_text("Cho Chu Bạc Sâm ngừng nửa nhịp trước")
        self.assertNotIn("STY-14", page.locator("#view").inner_text())
        finding.get_by_role("link", name="cú máy 011").click()
        page.wait_for_function("() => location.hash === '#/EP001/board/SHOT-EP001-011'")
        expect(page.locator("#inspector .refstate.must")).to_contain_text("Trắng tay càng hay")
        self.go(page, "#/EP001/review")
        page.locator('[data-rf="could"]').click()
        expect(page.locator(".finding")).to_have_count(1)

    def test_search_jumps_to_the_line_it_found(self) -> None:
        page = self.open(route="#/EP001/board")
        page.keyboard.press("Control+k")
        expect(page.locator("#palette")).to_be_visible()
        page.fill("#palq", "Trắng tay càng hay")
        expect(page.locator(".pal-item").first).to_be_visible()
        expect(page.locator(".pal-item mark").first).to_have_text("Trắng tay càng hay")
        page.locator(".pal-item", has_text="Giang Thần").first.click()
        page.wait_for_function("() => location.hash === '#/EP001/script/EP001-SC001'")
        expect(page.locator(".dlg.hl")).to_contain_text("Trắng tay càng hay")
        page.keyboard.press("/")
        page.locator('[data-scope="series"]').click()
        page.fill("#palq", "Trắng tay càng hay")
        expect(page.locator(".pal-item .w", has_text="EP002").first).to_be_visible()

    def test_editing_saves_markdown_and_refuses_to_overwrite_a_newer_file(self) -> None:
        page = self.open(route="#/EP001/board/SHOT-EP001-011")
        page.get_by_role("link", name="Sửa cú máy trong Phân cảnh.md").click()
        expect(page.locator("#editState")).to_have_text("Đã tải")
        editor = page.locator("#editor")
        caret = editor.evaluate("node => node.value.slice(node.selectionStart, node.selectionStart + 18)")
        self.assertEqual(caret, "## SHOT-EP001-011 ")
        path = self.project / "Tập phim/EP001/Phân cảnh.md"
        original = path.read_text(encoding="utf-8")
        self.addCleanup(path.write_text, original, encoding="utf-8")
        editor.evaluate("node => { node.value = node.value.replace('## SHOT-EP001-011 · Trà lạnh', '## SHOT-EP001-011 · Trà nguội'); node.dispatchEvent(new Event('input')); }")
        path.write_text(original + "\n<!-- thay đổi bên ngoài -->\n", encoding="utf-8")
        page.keyboard.press("Control+s")
        expect(page.locator("#saveError")).to_have_attribute("data-conflict", "1")
        self.assertIn("thay đổi bên ngoài", path.read_text(encoding="utf-8"))
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Tải phiên bản mới nhất").click()
        expect(page.locator("#editState")).to_have_text("Đã tải")
        editor.evaluate("node => { node.value = node.value.replace('## SHOT-EP001-011 · Trà lạnh', '## SHOT-EP001-011 · Trà nguội'); node.dispatchEvent(new Event('input')); }")
        page.get_by_role("button", name="Lưu").click()
        expect(page.locator("#editState")).to_contain_text("Đã lưu")
        saved = path.read_text(encoding="utf-8")
        self.assertIn("## SHOT-EP001-011 · Trà nguội", saved)
        self.assertIn("thay đổi bên ngoài", saved)
        # The structured view reads the saved Markdown.
        self.go(page, "#/EP001/board/SHOT-EP001-011")
        expect(page.locator("#inspector .ins-head .t")).to_have_text("Trà nguội")

    def test_phone_width_keeps_every_view_inside_the_screen(self) -> None:
        page = self.open(390, 844)
        for route in (
            "#/", "#/EP001", "#/EP001/script", "#/EP001/settings", "#/EP001/board",
            "#/EP001/board/SHOT-EP001-004", "#/EP001/prompts/video", "#/EP001/film",
            "#/EP001/review", "#/files",
        ):
            with self.subTest(route=route):
                self.go(page, route)
                self.assertNoHorizontalOverflow(page)
        self.go(page, "#/EP001/board/SHOT-EP001-004")
        box = page.locator("#inspector").bounding_box()
        self.assertEqual((box["x"], box["width"]), (0, 390))
        self.go(page, "#/EP001/review")
        current = page.locator('#stagebar [aria-current="page"]').bounding_box()
        self.assertLessEqual(current["x"] + current["width"], 390)
        self.go(page, "#/")
        expect(page.locator(".ep-cards")).to_be_visible()
        expect(page.locator(".matrix-wrap")).to_be_hidden()


@unittest.skipUnless(sync_playwright, "Playwright is unavailable")
class DeliveryGroupBrowserTests(Browser, unittest.TestCase):
    """A multi-shot group is copied once, in sequence, instead of its members."""

    GROUP_BODY = "Cú máy 1: bàn tay siết chặt tách trà. Cú máy 2: người mặc pine-green lapel service jacket."

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory()
        workspace = Path(cls.temporary.name)
        project = workspace / "grouped"
        make_creator_project(project)
        video = project / "Tập phim/EP001/Prompt video.md"
        video.write_text(
            video.read_text(encoding="utf-8")
            + "\n## GROUP-EP001-01 · Từ cúi đầu đến bàn tay\n- Thành viên: MOTION-EP001-003, MOTION-EP001-004\n"
            + f"- Thời lượng: 5s\n\n### Prompt có thể sao chép\n> {cls.GROUP_BODY}\n",
            encoding="utf-8",
        )
        cls.start(workspace)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.stop()
        cls.temporary.cleanup()

    def test_the_group_replaces_its_members_in_the_copy_queue(self) -> None:
        page = self.open(route="#/EP001/prompts/video")
        page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)
        expect(page.locator("#copyProgress")).to_have_text("0 / 21")
        keys = page.locator(".pcard").evaluate_all("nodes => nodes.map((node) => node.dataset.key)")
        self.assertEqual(keys[:4], ["MOTION-EP001-001", "MOTION-EP001-002", "GROUP-EP001-01", "MOTION-EP001-005"])
        self.assertNotIn("MOTION-EP001-004", keys)
        page.locator('.pcard[data-key="GROUP-EP001-01"] .pact button').click()
        self.assertEqual(page.evaluate("() => navigator.clipboard.readText()"), self.GROUP_BODY)


@unittest.skipUnless(sync_playwright, "Playwright is unavailable")
class MusicPromptsBrowserTests(Browser, unittest.TestCase):
    """MUSIC-* entries render in Video Prompts, escape raw HTML, and work with Cmd+K jumps."""

    MUSIC_PROMPT_BODY = (
        "Dark minimalist suspense underscore, low pulsing analog synth bass and pizzicato cello, "
        "<script>window.__musicXss = true;</script> clean tail."
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory()
        workspace = Path(cls.temporary.name)
        project = workspace / "with-music"
        make_creator_project(project)
        video = project / "Tập phim/EP001/Prompt video.md"
        video.write_text(
            video.read_text(encoding="utf-8")
            + '\n## MUSIC-EP001-01 · Nhạc hồi hộp trong phòng giám sát<img id="pwn" src="x">\n'
            + '- Khoảng: SHOT-EP001-001 đến SHOT-EP001-006<img id="pwn2" src="x">\n'
            + "- Vai trò trong truyện: Giữ nhịp phòng trực căng thẳng trước khi mất điện\n"
            + "- Cảm xúc và nhạc cụ: Lạnh và tiết chế, synth trầm, cello gảy nhẹ\n"
            + "- Phong cách: Hồi hộp, tối giản\n"
            + "- Loại trừ: Tiếng ngân nga, trống vui nhộn\n"
            + "- Thời lượng: 22s\n\n"
            + "### Prompt có thể sao chép\n"
            + f"> {cls.MUSIC_PROMPT_BODY}\n",
            encoding="utf-8",
        )
        cls.start(workspace)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.stop()
        cls.temporary.cleanup()

    def test_music_prompt_renders_safely_copies_and_responds_to_search_jump(self) -> None:
        page = self.open(route="#/EP001/prompts/video")
        page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.origin)

        # Tab counter, dedicated section, copybar progress, and anchor card.
        expect(page.locator('.seg a[aria-current="page"]')).to_contain_text("Video 22 · Nhạc nền 1")
        expect(page.locator("#musicPromptsSection h3")).to_have_text("Nhạc nền phim")
        expect(page.locator("#copyProgress")).to_have_text("0 / 23")

        card = page.locator("#p-MUSIC-EP001-01")
        expect(card).to_be_visible()
        expect(card).to_contain_text("Nhạc hồi hộp trong phòng giám sát")
        expect(card).to_contain_text("Cảm xúc và nhạc cụ: Lạnh và tiết chế, synth trầm, cello gảy nhẹ")
        expect(card).to_contain_text("Phong cách: Hồi hộp, tối giản")
        expect(card).to_contain_text("Loại trừ: Tiếng ngân nga, trống vui nhộn")
        expect(card).to_contain_text("22 giây")

        # XSS guard: raw HTML/script payloads stay text, never elements or executed scripts.
        self.assertEqual(page.locator("#pwn, #pwn2").count(), 0)
        self.assertFalse(page.evaluate("() => Boolean(window.__musicXss)"))
        expect(card).to_contain_text('<img id="pwn"')
        expect(card).to_contain_text("<script>window.__musicXss = true;</script>")

        # Copy button on music card copies verbatim text and updates progress.
        card.locator(".pact button").click()
        expect(page.locator("#copyProgress")).to_have_text("1 / 23")
        self.assertEqual(page.evaluate("() => navigator.clipboard.readText()"), self.MUSIC_PROMPT_BODY)
        expect(card).to_have_class(re.compile(r"\bcopied\b"))
        page.get_by_role("button", name="Xóa đánh dấu").click()
        expect(page.locator("#copyProgress")).to_have_text("0 / 23")

        # Navigate away and jump back via Cmd/Ctrl+K search matching - Cảm xúc và nhạc cụ: .
        self.go(page, "#/EP001/board")
        page.keyboard.press("Control+k")
        expect(page.locator("#palette")).to_be_visible()
        page.fill("#palq", "cello gảy nhẹ")
        hit = page.locator(".pal-item", has_text="MUSIC-EP001-01").first
        expect(hit).to_be_visible()
        hit.click()
        page.wait_for_function("() => location.hash === '#/EP001/prompts/video?id=MUSIC-EP001-01'")
        expect(page.locator("#view")).to_have_attribute("data-state", "ready")
        target = page.locator("#p-MUSIC-EP001-01")
        expect(target).to_be_visible()
        # Target card is expanded (not clamped) and scrolled into the viewport.
        self.assertFalse(
            target.locator(".ptext").evaluate("node => node.classList.contains('clamp')")
        )
        page.wait_for_function(
            """() => {
              const el = document.getElementById('p-MUSIC-EP001-01');
              if (!el) return false;
              const box = el.getBoundingClientRect();
              return box.top >= 0 && box.top < window.innerHeight;
            }"""
        )
        self.assertEqual(page.locator("#pwn, #pwn2").count(), 0)

        # Narrow phone layout stays free of horizontal overflow.
        page.set_viewport_size({"width": 390, "height": 844})
        self.assertNoHorizontalOverflow(page)


@unittest.skipUnless(sync_playwright, "Playwright is unavailable")
class PlainProjectBrowserTests(Browser, unittest.TestCase):
    """Projects outside the five documents still open, and raw text stays text."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory()
        workspace = Path(cls.temporary.name)
        project = workspace / "alpha"
        make_project(project, "ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMN")
        (project / "Bản có ghi chú.md").write_text(
            "# Bản có ghi chú\n\n"
            "<!-- Lựa chọn chuyển thể: \n     Các phiên hiệu đều hư cấu. -->\n\n"
            "Đoạn văn đầu.\n\n"
            "Đoạn văn thứ hai <!-- ghi chú giữa dòng --> phần cuối câu.\n\n"
            "```md\n<!-- Giữ chú thích trong khối mã -->\n```\n\n"
            "Lồng nhau <!<!-- phần trong -->-- phần ngoài --> đoạn sau.\n\n"
            "<!-- ghi chú nhiều dòng\n     dòng thứ hai --> văn bản sau dấu kết thúc.\n\n"
            "<!-- rào mã trong chú thích\n```md\nnội dung ẩn trong rào mã\n```\n-->\n\n"
            "văn bản sau rào mã.\n\n"
            "<!-- chú thích chưa đóng\ncòn một dòng\n",
            encoding="utf-8",
        )
        make_project(workspace / "empty", "Dự án trống")
        cls.start(workspace)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.stop()
        cls.temporary.cleanup()

    def test_creator_notes_in_markdown_comments_stay_out_of_the_reading_view(self) -> None:
        page = self.open(route=f"#/file?path={quote('Bản có ghi chú.md')}")
        body = page.locator("[data-raw] .doc")
        expect(body).to_contain_text("Đoạn văn đầu.")
        text = body.inner_text()
        for kept in ("Đoạn văn đầu.", "Đoạn văn thứ hai", "phần cuối câu", "Lồng nhau", "đoạn sau.", "Giữ chú thích trong khối mã",
                     "văn bản sau dấu kết thúc.", "văn bản sau rào mã.", "chú thích chưa đóng", "còn một dòng"):
            self.assertIn(kept, text)
        for dropped in ("Lựa chọn chuyển thể", "Các phiên hiệu đều hư cấu", "ghi chú giữa dòng", "phần ngoài", "ghi chú nhiều dòng", "dòng thứ hai",
                        "nội dung ẩn trong rào mã", "rào mã trong chú thích"):
            self.assertNotIn(dropped, text)
        self.assertEqual(text.count("Lồng nhau"), 1)

    def test_long_project_title_never_creates_horizontal_page_scroll(self) -> None:
        page = self.open()
        for width in (1440, 861, 760, 620, 390, 360):
            with self.subTest(width=width):
                page.set_viewport_size({"width": width, "height": 700})
                self.assertNoHorizontalOverflow(page)

    def test_projects_switch_and_an_empty_one_says_what_to_do(self) -> None:
        page = self.open()
        value = page.locator("#projectSelect option", has_text="Dự án trống").get_attribute("value")
        page.select_option("#projectSelect", value)
        expect(page.locator(".matrix-wrap, .empty").first).to_contain_text("Chưa có tập")
        expect(page.locator("#view")).to_have_attribute("data-state", "ready")

    def test_invalid_projects_payload_shows_creator_safe_vietnamese_error(self) -> None:
        context = self.browser.new_context(viewport={"width": 861, "height": 650})
        self.addCleanup(context.close)
        page = context.new_page()
        page.route(
            "**/api/projects",
            lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({"projects": None})),
        )
        page.goto(self.url)
        expect(page.locator("#notices")).to_contain_text("không hợp lệ")
        self.assertNotIn("Cannot read properties", page.locator("#notices").inner_text())


@unittest.skipUnless(sync_playwright, "Playwright is unavailable")
class PlantedMarkupBrowserTests(Browser, unittest.TestCase):
    """Project text is shown as text in every view, never parsed as markup."""

    MARK = '<img id="pwn" src="x">'

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory()
        workspace = Path(cls.temporary.name)
        project = workspace / "creator"
        make_creator_project(project)
        episode = project / "Tập phim/EP001"
        # Free-text fields only: IDs, durations and sources stay parseable, so each view renders its structure.
        free = "Chuyển động máy|Điểm đầu|Điểm cuối|Mục đích|Cỡ cảnh/Vị trí máy|Âm thanh|Hành động|Chữ trên hình|Vai trò|Đặc điểm ngoại hình|Tên dùng trong prompt|Tạo hình trong tập|Khóa liên tục|Bối cảnh thời đại|Cách tạo|Diễn biến hành động"
        for path in [*episode.glob("*.md"), *project.glob("Thẩm định/*.md")]:
            text = path.read_text(encoding="utf-8")
            text = re.sub(rf"^(## .+ · .+|- (?:{free})[:：]\s*.+|[^#\-\n\[].+)$", lambda m: m.group(1) + cls.MARK, text, flags=re.M)
            path.write_text(text, encoding="utf-8")
        cls.start(workspace)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.stop()
        cls.temporary.cleanup()

    def test_no_view_turns_project_text_into_elements(self) -> None:
        page = self.open()
        for route in (
            "#/", "#/EP001", "#/EP001/script", "#/EP001/settings", "#/EP001/board", "#/EP001/board/SHOT-EP001-004",
            "#/EP001/prompts/video", "#/EP001/prompts/image", "#/EP001/prompts/keyframe", "#/EP001/film",
            "#/EP001/review",
        ):
            with self.subTest(route=route):
                self.go(page, route)
                self.assertEqual(page.locator("#pwn").count(), 0)
        self.go(page, "#/EP001/board")
        expect(page.locator(".shot")).to_have_count(22)
        expect(page.locator("#view")).to_contain_text('<img id="pwn"')
        self.go(page, "#/EP001/prompts/video")
        expect(page.locator("#view")).to_contain_text('Văn bản thành video<img id="pwn"')
        page.keyboard.press("/")
        page.fill("#palq", "không dấu kim")
        expect(page.locator(".pal-item").first).to_be_visible()
        self.assertEqual(page.locator("#pwn").count(), 0)


if __name__ == "__main__":
    unittest.main()
