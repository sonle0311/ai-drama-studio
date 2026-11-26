"use strict";
/*
 * Short-drama creator desk.
 *
 * The server parses every document (GET /api/series, /api/episode,
 * /api/search); this file only lays the structures out. Markdown is the one
 * source of truth: structured views are read-only, Sửa bản gốc opens the raw
 * Markdown, and a save goes through PUT /api/file with the version it was
 * opened at. Nothing here generates, renders or submits production; actions
 * become a sentence copied for the assistant.
 *
 * Every piece of project text is escaped before it reaches innerHTML, and
 * geometry is applied through the CSSOM (data-css), so the page runs under a
 * Content-Security-Policy without inline styles.
 */

const hasDocument = typeof document !== "undefined";
const $ = (selector, root) => (typeof document !== "undefined" ? (root || document).querySelector(selector) : null);
const $$ = (selector, root) => (typeof document !== "undefined" ? Array.from((root || document).querySelectorAll(selector)) : []);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const local = {
  get(key, fallback) { try { const value = localStorage.getItem(`desk.${key}`); return value == null ? fallback : JSON.parse(value); } catch (_error) { return fallback; } },
  set(key, value) { try { localStorage.setItem(`desk.${key}`, JSON.stringify(value)); } catch (_error) { /* private window */ } },
};

/* ================================================================ vocabulary */

const ROOT_ROLES = {
  inputs: "sources", "Đầu vào": "sources",
  development: "project", "Phát triển dự án": "project",
  bible: "bible", "Hồ sơ thiết kế": "bible",
  episodes: "episodes", "Tập phim": "episodes",
};

const HIDDEN_ROOTS = new Set([
  ".short-drama", "creator-decisions", "Quyết định sáng tác", "reviews", "Thẩm định",
  "delivery", "Bàn giao", "transactions", "Giao dịch",
]);

const HIDDEN_FILES = new Set([
  "short-drama.json", "manifest.json", "coverage.json", "delivery-containers.jsonl",
  "screenplay-index.jsonl",
]);

// Reading order inside one group of files: what the creator wrote, then what was built from it.
const SECTION_ORDER = ["story", "project", "sources", "analysis", "cast", "visual", "storyboard", "prompts", "production", "review", "other"];

const CONTENT_META = {
  sources: { label: "Tư liệu nguồn" },
  analysis: { label: "Phân tích nguyên tác" },
  project: { label: "Thiết lập dự án" },
  cast: { label: "Nhân vật và bối cảnh" },
  story: { label: "Câu chuyện và kịch bản" },
  prompts: { label: "Prompt tạo nội dung" },
  visual: { label: "Thiết kế hình ảnh" },
  storyboard: { label: "Khung hình phân cảnh" },
  production: { label: "Kết quả sản xuất" },
  review: { label: "Nhận xét thẩm định" },
  other: { label: "Nội dung khác" },
};

// Which stage owns a file travels with /api/status. Path rules stay in charge;
// this map only places what they do not recognise.
const OWNER_SECTIONS = {
  "short-drama": "project",
  "short-drama-novel-analyze": "analysis",
  "short-drama-develop": "project",
  "short-drama-write": "story",
  "short-drama-assets": "cast",
  "short-drama-image-prompts": "prompts",
  "short-drama-storyboard": "storyboard",
  "short-drama-video-prompts": "prompts",
  "short-drama-produce": "production",
  "short-drama-edit": "production",
  "short-drama-breakdown": "project",
};

// Mirrors project_tool.py's EPISODE_ID_RE.
const EPISODE_ID = /^EP(?:[0-9]{3}|[1-9][0-9]{3,})$/;

// The eight things an episode can have, in the order the work runs.
const STAGES = [
  { key: "script", label: "Kịch bản", doc: "Kịch bản.md", name: "Kịch bản" },
  { key: "settings", label: "Thiết kế", doc: "Thiết kế hình ảnh.md", name: "Thiết kế hình ảnh" },
  { key: "board", label: "Phân cảnh", doc: "Phân cảnh.md", name: "Phân cảnh" },
  { key: "imgp", label: "Prompt ảnh", doc: "Prompt ảnh.md", name: "Prompt ảnh" },
  { key: "vidp", label: "Prompt video", doc: "Prompt video.md", name: "Prompt video" },
  { key: "cut", label: "Dựng phim", doc: "Danh sách dựng.md", name: "Danh sách dựng" },
  { key: "film", label: "Phim hoàn chỉnh", doc: "", name: "Phim hoàn chỉnh" },
  { key: "review", label: "Thẩm định", doc: "", name: "Nhận xét thẩm định" },
];
const DOCUMENT_STAGES = STAGES.slice(0, 5);

// The episode workspace's views, in the stage bar's order.
const VIEWS = [
  { key: "", label: "Tổng quan" }, { key: "script", label: "Kịch bản" }, { key: "settings", label: "Thiết kế" },
  { key: "board", label: "Phân cảnh" }, { key: "prompts", label: "Prompt" }, { key: "film", label: "Phim hoàn chỉnh" },
  { key: "review", label: "Thẩm định" },
];
const VIEW_DOCS = { script: "Kịch bản.md", settings: "Thiết kế hình ảnh.md", board: "Phân cảnh.md", film: "Danh sách dựng.md", review: "review" };

// Ordered far to close. Trung cận is its own rung; the rhythm profile's Nhóm cận cảnh
// is Cận cảnh, đặc tả, đại đặc tả và chi tiết (the server marks each shot's `close`).
const SCALE_RUNG = { "Viễn cảnh": 1, "Toàn cảnh": 1, "Trung cảnh": 2, "Trung cận": 3, "Cận cảnh": 4, "Cận đặc tả": 5, "Chi tiết": 5, "Đặc tả": 6 };

const SEVERITY_LABEL = { must: "Bắt buộc sửa", should: "Nên sửa", could: "Có thể cải thiện" };

const COPYABLE_PROMPT_HEADINGS = new Set(["Prompt có thể sao chép", "Prompt khung đầu", "Prompt khung cuối"]);
const IMAGE_SUFFIXES = new Set(["png", "jpg", "jpeg", "webp", "gif"]);
const VIDEO_SUFFIXES = new Set(["mp4", "webm", "mov"]);
const AUDIO_SUFFIXES = new Set(["wav", "mp3", "m4a", "aac", "flac", "opus"]);

const INTERNAL_KEY_PARTS = [
  "hash", "sha", "path", "ref", "src", "sources", "owner", "schema", "artifact",
  "authority", "lifecycle", "manifest", "checksum", "evidence", "transaction",
  "snapshot", "candidate", "reviewer", "verdict",
];
const INTERNAL_INLINE_VALUE_PATTERNS = [
  /\b[a-f0-9]{20,128}\b/gi,
  /\bshort-drama-[a-z0-9-]+\b/gi,
  /\b(?:[a-z][a-z0-9+.-]*:\/\/|file:)[^\s，。；、）》\]]*/gi,
  /(?:\.short-drama|Tập phim|Hồ sơ thiết kế|Phát triển dự án|Đầu vào|Quyết định sáng tác|Thẩm định|Bàn giao|Giao dịch|episodes|bible|development|inputs|creator-decisions|reviews|delivery|transactions)[\\/][^\s，。；、）》\]]*/gi,
  /(?:^|[\s(（])(?:[/\\~]|\.\.?[/\\]|[a-z]:[/\\])[^\s，。；、）》\]]*/gi,
];
const INTERNAL_WHOLE_VALUE_PATTERNS = [
  /^(?:[^\\/]+[\\/])+(?:[^\\/]+\.(?:md|txt|jsonl?|ya?ml|mp4|mov|webm|png|jpe?g|webp))$/i,
  /^(?:[^\s\\/]+\\){2,}[^\s\\/]+$/,
];
const INTERNAL_VALUE_TOKENS = new Set([
  "absent", "in_progress", "materialized", "not_run", "pass_with_warnings",
  "not_requested", "provisional", "approve_with_notes", "not_evaluated",
  "delivered", "blocked", "candidate", "artifact", "snapshot", "transaction",
  "accepted", "rejected", "reject", "approve", "ready", "pending", "revise", "stale",
  "failed", "fail", "pass",
]);
const INTERNAL_EXACT_KEYS = new Set([
  "build_state", "validation_state", "creator_acceptance", "independent_review",
  "delivery_gate", "active_transaction", "last_action", "project_root", "project_id",
]);

const FILE_LABELS = {
  "readme.md": "Giới thiệu dự án", "creative-brief.md": "Đề bài sáng tác", "đề cương sáng tác.md": "Đề bài sáng tác", "story-engine.md": "Thiết lập cốt lõi", "cấu trúc truyện.md": "Thiết lập cốt lõi",
  "director-brief.md": "Ý đồ đạo diễn", "adaptation-map.jsonl": "Điểm chính khi chuyển thể", "bản đồ chuyển thể.jsonl": "Điểm chính khi chuyển thể", "series-arc.json": "Mạch truyện toàn phim",
  "episode-map.jsonl": "Kế hoạch từng tập", "dàn ý từng tập.jsonl": "Kế hoạch từng tập", "characters.jsonl": "Hồ sơ nhân vật", "looks.jsonl": "Tạo hình",
  "locations.jsonl": "Hồ sơ bối cảnh", "location-views.jsonl": "Góc nhìn bối cảnh", "props.jsonl": "Đạo cụ chính",
  "prop-states.jsonl": "Diễn biến đạo cụ", "episode-card.json": "Tóm tắt tập", "beats.jsonl": "Nhịp truyện",
  "screenplay.md": "Kịch bản", "Kịch bản.md": "Kịch bản", "Thiết kế hình ảnh.md": "Thiết kế hình ảnh", "Phân cảnh.md": "Phân cảnh",
  "Prompt ảnh.md": "Prompt ảnh", "Prompt video.md": "Prompt video", "Danh sách dựng.md": "Danh sách dựng",
  "screenplay-index.jsonl": "Mục lục cảnh", "voice-record-sheet.jsonl": "Lời lồng tiếng",
  "occurrences.jsonl": "Lịch xuất hiện", "decisions.jsonl": "Phương án hình ảnh", "continuity.jsonl": "Tính liên tục",
  "image-prompt-specs.jsonl": "Kế hoạch tạo ảnh", "image-prompts.md": "Prompt tạo ảnh",
  "shots.jsonl": "Danh sách cú máy", "keyframes.jsonl": "Khung hình chính", "keyframe-prompts.md": "Prompt khung hình chính",
  "motion-specs.jsonl": "Chuyển động máy", "video-prompts.md": "Prompt tạo video",
};

// The server speaks a fixed English protocol; each known message becomes a
// sentence that also says what to do next.
const FAILURE_COPY = {
  "file changed since it was opened": "Tệp đã được sửa ở nơi khác. Hãy mở lại trước khi chỉnh sửa.",
  "text file cannot be opened safely": "Chưa thể mở tệp. Hãy tải lại trang và thử lại.",
  "text file cannot be replaced safely": "Chưa thể lưu tệp. Hãy tải lại trang và thử lại.",
  "file is locked or not writable": "Tệp đang được chương trình khác sử dụng hoặc bạn thiếu quyền ghi. Hãy đóng chương trình đó hoặc kiểm tra quyền truy cập.",
  "file is protected and read-only": "Tệp được bảo vệ và chỉ cho phép đọc.",
  "media file cannot be opened safely": "Chưa thể mở tư liệu này. Hãy tải lại trang và thử lại.",
  "file type is not editable text": "Loại tệp này không hỗ trợ chỉnh sửa trực tiếp.",
  "content exceeds file limit": "Nội dung quá dài để lưu.",
  "file exceeds preview limit": "Nội dung quá dài để hiển thị ở đây.",
  "media exceeds preview limit": "Tệp quá lớn để xem trước.",
  "path is not a file": "Không tìm thấy tệp. Có thể tệp đã được di chuyển.",
  "media path is not a file": "Không tìm thấy tư liệu. Có thể tệp đã được di chuyển.",
  "project not found": "Không tìm thấy dự án.",
  "episode not found": "Không tìm thấy tập phim. Có thể tập đã được di chuyển hoặc đổi tên.",
  "unknown episode": "Mã tập phải có dạng EP001.",
  "search query is too long": "Từ khóa quá dài. Hãy nhập cụm từ ngắn hơn.",
  "project path changed during the save": "Thư mục dự án đã thay đổi trong khi lưu. Hãy mở lại dự án.",
  "unsupported preview media": "Định dạng này không hỗ trợ xem trước.",
  "request body is too large": "Nội dung quá dài để gửi.",
  "internal dashboard error": "Bàn làm phim gặp lỗi. Hãy tải lại trang và thử lại.",
  "invalid dashboard response": "Dữ liệu trả về không hợp lệ. Hãy tải lại trang và thử lại.",
};

/* ================================================================ pure helpers */

function friendlyFailure(message) {
  return FAILURE_COPY[String(message || "").trim()] || String(message || "");
}

function creatorTitle(title) {
  return typeof title === "string" && title.trim() ? title.trim() : "Phim ngắn chưa có tên";
}

function pathSegments(path) {
  return String(path || "").split("/").filter(Boolean);
}

function ownerSection(path, ownership) {
  const owner = ownership?.[path];
  return owner ? OWNER_SECTIONS[owner] || null : null;
}

function creatorSection(path, ownership = null) {
  const parts = pathSegments(path);
  const first = parts[0] || "";
  const lowerFirst = first.toLowerCase();
  const filename = parts.at(-1) || "";
  const lowerName = filename.toLowerCase();
  if (["reviews", "thẩm định"].includes(lowerFirst) && lowerName.endsWith("-thẩm định.md")) return "review";
  if (!parts.length || HIDDEN_ROOTS.has(first) || HIDDEN_ROOTS.has(lowerFirst)) return null;
  if (HIDDEN_FILES.has(lowerName)) return null;
  if (parts.length === 1) {
    if (lowerName === "readme.md") return "project";
    return ownerSection(path, ownership) || "other";
  }
  const root = ROOT_ROLES[first] || ROOT_ROLES[lowerFirst];
  if (parts[1] === "source-analysis") return "analysis";
  if (root === "sources" || root === "project") return root;
  if (root === "bible") return "cast";
  if (root !== "episodes") return ownerSection(path, ownership) || "other";
  const area = parts[2] || "";
  if (["production", "Kết quả sản xuất"].includes(area)) return "production";
  if (filename === "Thiết kế hình ảnh.md") return "cast";
  if (filename === "Phân cảnh.md") return "storyboard";
  if (["Prompt ảnh.md", "Prompt video.md"].includes(filename)) return "prompts";
  if (filename === "Kịch bản.md") return "story";
  if (filename === "Danh sách dựng.md") return "production";
  if (/prompts?\.(?:md|jsonl?)$/i.test(filename) || lowerName.includes("prompt")) return "prompts";
  if (["assets", "Tài sản"].includes(area)) return "visual";
  if (["storyboard", "Phân cảnh"].includes(area)) return "storyboard";
  return "story";
}

function creatorProjection(value) {
  if (typeof value === "string") {
    const normalized = value.trim().toLowerCase();
    if (INTERNAL_VALUE_TOKENS.has(normalized) || INTERNAL_WHOLE_VALUE_PATTERNS.some((pattern) => pattern.test(value.trim()))) return undefined;
    let cleaned = value;
    for (const pattern of INTERNAL_INLINE_VALUE_PATTERNS) cleaned = cleaned.replace(pattern, "");
    cleaned = cleaned.replace(/\s{2,}/g, " ").replace(/\s+([，。；、])/g, "$1").trim();
    return cleaned || undefined;
  }
  if (value === null || typeof value !== "object") return value;
  if (Array.isArray(value)) return value.map(creatorProjection).filter((item) => item !== undefined);
  const projected = {};
  for (const [key, raw] of Object.entries(value)) {
    const normalized = String(key)
      .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
      .toLowerCase()
      .replace(/[^a-z0-9\u4e00-\u9fff]+/g, "_")
      .replace(/^_+|_+$/g, "");
    const keyParts = normalized.split("_").filter(Boolean);
    if (INTERNAL_EXACT_KEYS.has(normalized) || INTERNAL_KEY_PARTS.some((part) => keyParts.includes(part))) continue;
    const child = creatorProjection(raw);
    if (child !== undefined) projected[key] = child;
  }
  return projected;
}

function valueIs(axis, wanted) {
  if (typeof axis === "string") return axis === wanted;
  return Boolean(axis && typeof axis === "object" && Number(axis[wanted]) > 0);
}

function axisOnly(axis, allowed) {
  if (typeof axis === "string") return allowed.includes(axis);
  if (!axis || typeof axis !== "object") return false;
  const active = Object.entries(axis).filter(([, count]) => Number(count) > 0).map(([value]) => value);
  return active.length > 0 && active.every((value) => allowed.includes(value));
}

function hasTrackedArtifactState(axis) {
  if (typeof axis === "string") return Boolean(axis.trim());
  return Boolean(axis && typeof axis === "object" && Object.values(axis).some((count) => Number(count) > 0));
}

function episodeSeriesStatus(rows) {
  const active = (Array.isArray(rows) ? rows : []).filter((row) => row && !row.legacy);
  if (!active.length) return ["Đang thực hiện", "neutral"];
  const steps = active.map((row) => ({ row, next: nextFor(row) }));
  if (steps.some((item) => item.next.kind === "fix")) return ["Cần chỉnh sửa", "danger"];
  if (steps.every((item) => item.next.kind === "done")) return ["Sẵn sàng xuất", "success"];
  if (
    steps.some((item) => item.row.has?.review && reviewNeedsAttention(item.row))
    || steps.every((item) => item.next.kind === "review")
  ) return ["Chờ bạn xác nhận", "warning"];
  return ["Đang thực hiện", "neutral"];
}

function creatorStatus(lifecycle, recovery = null, rows = null) {
  if (lifecycle && typeof lifecycle === "object") {
    const simple = lifecycle.artifact_state;
    if (hasTrackedArtifactState(simple)) {
      if (valueIs(simple, "revise")) return ["Cần chỉnh sửa", "danger"];
      if (valueIs(simple, "update_needed")) return ["Cần cập nhật", "warning"];
      if (valueIs(simple, "needs_confirmation")) return ["Chờ bạn xác nhận", "warning"];
      if (axisOnly(simple, ["approved"])) return ["Sẵn sàng xuất", "success"];
      if (valueIs(simple, "accepted") || valueIs(simple, "approved")) return ["Đã chấp nhận", "success"];
      return ["Đang thực hiện", "neutral"];
    }
    const hasLegacyAxes = [
      "build_state", "validation_state", "creator_acceptance", "independent_review", "delivery_gate",
    ].some((key) => lifecycle[key] !== undefined);
    if (hasLegacyAxes || recovery?.needed) {
      if (
        valueIs(lifecycle.build_state, "failed") || valueIs(lifecycle.build_state, "fail") ||
        valueIs(lifecycle.validation_state, "failed") || valueIs(lifecycle.validation_state, "fail") ||
        valueIs(lifecycle.creator_acceptance, "rejected") || valueIs(lifecycle.independent_review, "rejected") ||
        valueIs(lifecycle.independent_review, "reject") || valueIs(lifecycle.independent_review, "revise")
      ) return ["Cần chỉnh sửa", "danger"];
      if (recovery?.needed) return ["Cần cập nhật", "warning"];
      if (valueIs(lifecycle.build_state, "stale")) return ["Cần cập nhật", "warning"];
      if (valueIs(lifecycle.creator_acceptance, "pending")) return ["Chờ bạn xác nhận", "warning"];
      const accepted = axisOnly(lifecycle.creator_acceptance, ["accepted"]);
      const reviewed = axisOnly(lifecycle.independent_review, ["approve", "approve_with_notes", "pass"]);
      const ready = axisOnly(lifecycle.delivery_gate, ["ready", "delivered"]);
      const built = lifecycle.build_state === undefined || axisOnly(lifecycle.build_state, ["materialized"]);
      const valid = lifecycle.validation_state === undefined || axisOnly(lifecycle.validation_state, ["pass", "pass_with_warnings"]);
      if (accepted && reviewed && ready && built && valid) return ["Sẵn sàng xuất", "success"];
      const unfinished =
        valueIs(lifecycle.build_state, "absent") || valueIs(lifecycle.build_state, "in_progress") ||
        valueIs(lifecycle.validation_state, "not_run") || valueIs(lifecycle.independent_review, "not_requested") ||
        valueIs(lifecycle.independent_review, "provisional") || valueIs(lifecycle.delivery_gate, "not_evaluated") ||
        valueIs(lifecycle.delivery_gate, "blocked");
      if (accepted && unfinished) return ["Đã chấp nhận", "neutral"];
      if (accepted) return ["Đã chấp nhận", "success"];
      return ["Đang thực hiện", "neutral"];
    }
  }
  return episodeSeriesStatus(rows);
}

function mediaKind(fileOrPath) {
  const path = typeof fileOrPath === "string" ? fileOrPath : fileOrPath?.path;
  const suffix = String(path || "").split(".").at(-1).toLowerCase();
  if (IMAGE_SUFFIXES.has(suffix)) return "image";
  if (VIDEO_SUFFIXES.has(suffix)) return "video";
  if (AUDIO_SUFFIXES.has(suffix)) return "audio";
  return "media";
}

function formatBytes(value) {
  const bytes = Number(value) || 0;
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(bytes < 10 * 1024 ? 1 : 0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(bytes < 10 * 1024 * 1024 ? 1 : 0)} MB`;
}

function savedContentIsCurrent(submitted, current) {
  return submitted === current;
}

// IDs such as SHOT-EP001-001 are how the documents cite one another, so an
// unmapped name is shown as written: same case, same hyphens.
function fileLabel(path) {
  const name = pathSegments(path).at(-1) || "Nội dung";
  return FILE_LABELS[name] || FILE_LABELS[name.toLowerCase()] || name.replace(/\.(md|jsonl?|txt)$/i, "");
}

function episodeName(path) {
  const parts = pathSegments(path);
  const root = ROOT_ROLES[parts[0]] || ROOT_ROLES[(parts[0] || "").toLowerCase()];
  if (root === "episodes") return parts[1] || "";
  if (creatorSection(path) !== "review") return "";
  const subject = /^(.+)-Thẩm định\.md$/i.exec(parts.at(-1))?.[1] || "";
  return EPISODE_ID.test(subject) ? subject : "";
}

function creatorEditable(file) {
  // Mirrors the server's TEXT_EXTENSIONS; the server rejects invalid JSON on save.
  return Boolean(file?.writable && /\.(md|txt|srt|ass|json|jsonl)$/i.test(file.path));
}

const fmt = (seconds) => {
  const total = Math.round(Number(seconds) || 0);
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, "0")}`;
};
const pct = (share) => `${Math.round((Number(share) || 0) * 100)}%`;
const num = (value) => String(+Number(value || 0).toFixed(2));
const sceneShort = (id) => String(id || "").replace(/^.*-/, "");

/** Parse `#/EP001/board/SHOT-EP001-011?scene=…` into what to show. */
function parseRoute(hash) {
  const raw = String(hash || "").replace(/^#\/?/, "");
  const [path, query] = raw.split("?");
  const parts = path.split("/").filter(Boolean).map((part) => { try { return decodeURIComponent(part); } catch (_error) { return part; } });
  const q = new URLSearchParams(query || "");
  if (parts[0] && EPISODE_ID.test(parts[0])) return { page: "episode", ep: parts[0], view: parts[1] || "", arg: parts[2] || null, q };
  if (["files", "file", "edit"].includes(parts[0])) return { page: parts[0], ep: null, view: "", arg: null, q };
  return { page: "overview", ep: null, view: "", arg: null, q };
}

/** Where a structured view of a document lives, for Quay lại from its editor. */
function viewForPath(path) {
  const parts = pathSegments(path);
  const name = parts.at(-1) || "";
  const episode = episodeName(path);
  if (!episode) return "#/";
  if (/-Thẩm định\.md$/.test(name)) return `#/${episode}/review`;
  const view = { "Kịch bản.md": "script", "Thiết kế hình ảnh.md": "settings", "Phân cảnh.md": "board", "Prompt ảnh.md": "prompts/image", "Prompt video.md": "prompts/video", "Danh sách dựng.md": "film" }[name];
  return view ? `#/${episode}/${view}` : `#/${episode}`;
}

function reviewPassed(row, review = null) {
  if (!row?.has?.review) return false;
  if (Number(row?.review?.must) > 0) return false;
  if (review && Array.isArray(review.findings) && review.findings.some((item) => item.sev === "must")) return false;
  const tone = review?.verdictTone ?? row?.reviewTone;
  if (tone !== undefined && tone !== null) return tone === "ok";
  return true;
}

function reviewNeedsAttention(row, review = null) {
  return Boolean(row?.has?.review) && !reviewPassed(row, review);
}

/** The next thing an episode needs, as a sentence to hand to the assistant. */
function nextFor(row) {
  const id = row.id;
  if (row.legacy) return { kind: "legacy", rank: 6, text: "Định dạng cũ, xem bản gốc", detail: "Tập này dùng định dạng cũ. Bạn có thể đọc các tệp gốc", ask: "", href: `#/${id}` };
  const must = row.must || [];
  if (must.length) {
    const ids = must.map((item) => item.id).join(", ");
    return {
      kind: "fix", rank: 0, text: `Xử lý ${must.length} nhận xét bắt buộc sửa`, detail: must[0].title,
      ask: `Hãy sửa trước ${must.length} mục bắt buộc của ${id} (${ids}) theo nhận xét thẩm định.`, href: `#/${id}/review`,
    };
  }
  if (row.has.review && row.reviewTone === "bad") {
    const redo = /làm lại/i.test(row.reviewLabel || "");
    return {
      kind: "fix", rank: 0,
      text: redo ? "Làm lại tập theo kết quả thẩm định" : "Chỉnh sửa tập theo nhận xét",
      detail: row.reviewLabel || (redo ? "Cần làm lại" : "Cần chỉnh sửa"),
      ask: redo ? `Hãy làm lại tập ${id} theo kết quả thẩm định.` : `Hãy chỉnh sửa tập ${id} theo nhận xét thẩm định.`,
      href: `#/${id}/review`,
    };
  }
  const skipImgp = Boolean(row.has.vidp || row.has.cut || row.has.film);
  const started = DOCUMENT_STAGES.some((stage) => row.has[stage.key]) || skipImgp;
  const missing = DOCUMENT_STAGES.find((stage) => !row.has[stage.key] && !(stage.key === "imgp" && skipImgp));
  if (missing) {
    return {
      kind: started ? "write" : "start", rank: started ? 1 : 5, text: `Viết ${missing.name.toLocaleLowerCase("vi")}`,
      ask: `Hãy viết ${missing.doc} cho tập ${id}.`, href: `#/${id}`,
    };
  }
  if (!row.has.cut) return { kind: "cut", rank: 2, text: "Lập danh sách dựng sau khi có tư liệu", ask: `Hãy viết Danh sách dựng.md cho tập ${id}.`, href: `#/${id}/film` };
  if (!row.has.film) return { kind: "render", rank: 3, text: "Kết xuất phim theo danh sách dựng", ask: `Hãy kết xuất tập ${id} theo Danh sách dựng.md.`, href: `#/${id}/film` };
  if (!row.has.review) return { kind: "review", rank: 4, text: "Thẩm định tập phim", ask: `Hãy thẩm định ${id}.`, href: `#/${id}` };
  if (!reviewPassed(row)) {
    const provisional = /Cần bổ sung/i.test(row.reviewLabel || "");
    return {
      kind: "review", rank: 4,
      text: provisional ? "Bổ sung tư liệu rồi thẩm định lại" : "Xác nhận kết quả thẩm định",
      detail: row.reviewLabel || "Kết quả thẩm định đang chờ xác nhận",
      ask: provisional ? `Hãy bổ sung tư liệu cần đối chiếu cho ${id} rồi thẩm định lại.` : `Hãy kiểm tra kết quả thẩm định của ${id}.`,
      href: `#/${id}/review`,
    };
  }
  return { kind: "done", rank: 8, text: "Sẵn sàng xuất", ask: `Hãy xuất trọn bộ tư liệu sản xuất của tập ${id}.`, href: `#/${id}` };
}

/** Up to three next steps across the series: must-fix, then the first missing document, then editing. */
function seriesTodos(rows, limit = 3) {
  return rows
    .map((row, order) => ({ row, order, next: nextFor(row) }))
    .filter((item) => item.next.kind !== "done")
    .sort((a, b) => a.next.rank - b.next.rank || a.order - b.order)
    .slice(0, limit);
}

/** A gauge: is the measured value inside what the accepted profile allows? */
function rhythmChecks(metrics, profile, target) {
  const checks = [];
  if (target != null && metrics?.shots) {
    checks.push({ key: "seconds", label: "Thời lượng tập", value: metrics.seconds, unit: " giây", rule: "Mục tiêu", goal: target, ok: null });
  }
  if (profile?.target_avg_shot_seconds != null && metrics?.avg != null) {
    checks.push({ key: "avg", label: "Thời lượng trung bình mỗi cú máy", value: metrics.avg, unit: " giây", rule: "Mục tiêu", goal: profile.target_avg_shot_seconds, ok: null });
  }
  if (profile?.close_shot_share_min != null && metrics?.close != null) {
    checks.push({ key: "close", label: "Tỷ lệ cận cảnh", value: metrics.close, share: true, rule: "tối thiểu", goal: profile.close_shot_share_min, ok: metrics.close >= profile.close_shot_share_min });
  }
  if (profile?.vo_share_max != null && metrics?.vo != null) {
    checks.push({ key: "vo", label: "Tỷ lệ lời dẫn", value: metrics.vo, share: true, rule: "tối đa", goal: profile.vo_share_max, ok: metrics.vo <= profile.vo_share_max });
  }
  return checks;
}

function rhythmProfileRows(profile) {
  if (!profile) return [];
  const rows = [];
  if (profile.form != null && profile.form !== "") rows.push(["Hình thức sản xuất", String(profile.form)]);
  if (profile.first_hook_seconds != null) rows.push(["Mốc muộn nhất cho điểm thu hút đầu tiên", `${num(profile.first_hook_seconds)} giây`]);
  if (profile.target_avg_shot_seconds != null) rows.push(["Thời lượng trung bình mục tiêu", `${num(profile.target_avg_shot_seconds)} giây`]);
  if (profile.close_shot_share_min != null) rows.push(["Tỷ lệ cận cảnh tối thiểu", pct(profile.close_shot_share_min)]);
  if (profile.vo_share_max != null) rows.push(["Tỷ lệ lời dẫn tối đa", pct(profile.vo_share_max)]);
  if (profile.beat_interval_seconds_max != null) rows.push(["Khoảng cách tối đa giữa hai nhịp cảm xúc", `${num(profile.beat_interval_seconds_max)} giây`]);
  if (profile.opposed_reversals_per_episode_min != null) rows.push(["Số lần đảo chiều tối thiểu mỗi tập", `${profile.opposed_reversals_per_episode_min} lần`]);
  if (profile.end_on_peak != null) rows.push(["Kết tập ở cao trào", profile.end_on_peak ? "Có" : "Không"]);
  if (profile.reprise_previous_last_beat != null) rows.push(["Nối tiếp nút thắt cuối tập trước", profile.reprise_previous_last_beat ? "Có" : "Không"]);
  if (profile.first_major_payoff_by_episode != null) rows.push(["Mốc muộn nhất cho cao trào đầu tiên", `Tập ${profile.first_major_payoff_by_episode}`]);
  return rows;
}

/** Subtitles the cut list quotes verbatim: the only line-to-shot link trusted. */
function lineShots(cuts) {
  const map = new Map();
  for (const cut of (cuts || []).filter((item) => item.shot)) {
    for (const sub of cut.subs) if (!map.has(squash(sub.text))) map.set(squash(sub.text), cut.shot);
    for (const text of cut.texts) for (const item of text.items) if (!map.has(squash(item))) map.set(squash(item), cut.shot);
  }
  return map;
}
const squash = (text) => String(text || "").replace(/\s/g, "");
function lineShot(map, text) {
  const key = squash(text);
  if (map.has(key)) return map.get(key);
  for (const [line, shot] of map) if (line && key.includes(line)) return shot;
  return null;
}

/* ================================================================ Markdown */

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function button(text, className, action) {
  const node = element("button", className, text);
  node.onclick = action;
  return node;
}

function appendInlineText(node, text) {
  const tokens = text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g).filter(Boolean);
  for (const token of tokens) {
    if (token.startsWith("`") && token.endsWith("`")) node.append(element("code", "", token.slice(1, -1)));
    else if (token.startsWith("**") && token.endsWith("**")) node.append(element("strong", "", token.slice(2, -2)));
    else node.append(document.createTextNode(token));
  }
}

// What a copy button copies is the block's source text -- quote markers
// removed, lines joined by newlines -- not the rendering.
function copyablePrompt(block) {
  const wrapper = element("div", "copy-block");
  const control = button("Sao chép", "copy-button", () => copyPrompt(control, block));
  control.type = "button";
  control.dataset.copyText = "";
  wrapper.append(block, control);
  return { wrapper, control };
}

async function writeClipboard(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (_error) {
    const scratch = element("textarea", "clipboard-scratch");
    scratch.value = text;
    scratch.setAttribute("readonly", "");
    document.body.append(scratch);
    scratch.select();
    let copied = false;
    try { copied = document.execCommand("copy"); } catch (_ignored) { copied = false; }
    scratch.remove();
    return copied;
  }
}

async function copyPrompt(control, block) {
  const copied = await writeClipboard(control.dataset.copyText);
  control.focus({ preventScroll: true });
  if (copied) {
    control.textContent = "Đã sao chép";
    control.dataset.state = "copied";
    setTimeout(() => { control.textContent = "Sao chép"; delete control.dataset.state; }, 1600);
    return;
  }
  const range = document.createRange();
  range.selectNodeContents(block);
  getSelection().removeAllRanges();
  getSelection().addRange(range);
  toast("Đã chọn prompt. Nhấn ⌘/Ctrl + C để sao chép.");
}

function renderMarkdown(content) {
  const normalized = String(content || "").replace(/^\ufeff/, "").replace(/\r\n?/g, "\n");
  const fragment = document.createDocumentFragment();
  let list = null;
  let listKind = null;
  let fence = null;
  // Consecutive `>` lines are one blockquote: a copyable prompt is written that way on purpose.
  let quoteNode = null;
  let copyable = false;
  let quoteCopy = null;
  // Markdown comments hold creator notes; closed ones are dropped, an
  // unterminated one is rendered verbatim rather than eating the document.
  let comment = null;
  const closeList = () => { list = null; listKind = null; };
  const closeQuote = () => { quoteNode = null; quoteCopy = null; };
  const paragraph = (text) => {
    const node = element("p");
    appendInlineText(node, text);
    fragment.append(node);
  };
  const appendQuoteLine = (text) => {
    if (quoteNode) quoteNode.append(element("br"));
    else {
      quoteNode = element("blockquote");
      if (copyable) {
        const { wrapper, control } = copyablePrompt(quoteNode);
        quoteCopy = { control, lines: [] };
        fragment.append(wrapper);
      } else {
        fragment.append(quoteNode);
      }
    }
    appendInlineText(quoteNode, text);
    if (quoteCopy) {
      quoteCopy.lines.push(text);
      quoteCopy.control.dataset.copyText = quoteCopy.lines.join("\n");
    }
  };
  const codeBlock = (lines) => {
    const pre = element("pre", "code-block");
    pre.append(element("code", "", lines.join("\n")));
    if (!copyable) { fragment.append(pre); return; }
    const { wrapper, control } = copyablePrompt(pre);
    control.dataset.copyText = lines.join("\n");
    fragment.append(wrapper);
  };
  for (let line of normalized.split("\n")) {
    if (fence !== null) {
      if (fence.closeRe.test(line)) { codeBlock(fence.lines); fence = null; } else fence.lines.push(line);
      continue;
    }
    if (comment !== null) {
      const closeAt = line.indexOf("-->");
      if (closeAt === -1) { comment.push(line); continue; }
      comment = null;
      line = line.slice(closeAt + 3);
      if (!line.trim()) { closeQuote(); continue; }
    }
    const fenceOpen = /^\s*(`{3,}|~{3,})/.exec(line);
    if (fenceOpen) {
      closeList();
      closeQuote();
      const ch = fenceOpen[1][0];
      fence = { closeRe: new RegExp(`^\\s*${ch}{${fenceOpen[1].length},}\\s*$`), lines: [] };
      continue;
    }
    if (copyable) {
      const copyQuote = /^>\s?(.*)$/.exec(line);
      if (copyQuote) {
        closeList();
        appendQuoteLine(copyQuote[1]);
        continue;
      }
    }
    let stripped = line;
    for (let previous = null; previous !== stripped;) {
      previous = stripped;
      stripped = stripped.replace(/<!--[\s\S]*?-->/g, "");
    }
    const openAt = stripped.indexOf("<!--");
    if (openAt !== -1) {
      closeList();
      closeQuote();
      const before = stripped.slice(0, openAt);
      if (before.trim()) paragraph(before);
      comment = [stripped.slice(openAt)];
      continue;
    }
    if (stripped !== line) {
      if (!stripped.trim()) { if (!quoteCopy) closeQuote(); continue; }
      line = stripped;
    }
    const heading = /^(#{1,6})\s+(.+)$/.exec(line);
    if (heading) {
      closeList();
      closeQuote();
      const node = element(`h${heading[1].length}`);
      appendInlineText(node, heading[2]);
      fragment.append(node);
      copyable = COPYABLE_PROMPT_HEADINGS.has(heading[2].trim());
      continue;
    }
    const bullet = /^[-*]\s+(.+)$/.exec(line);
    const ordered = /^\d+[.)]\s+(.+)$/.exec(line);
    if (bullet || ordered) {
      closeQuote();
      const kind = bullet ? "ul" : "ol";
      if (!list || listKind !== kind) { list = element(kind); listKind = kind; fragment.append(list); }
      const node = element("li");
      appendInlineText(node, (bullet || ordered)[1]);
      list.append(node);
      continue;
    }
    closeList();
    if (!line.trim()) { if (!quoteCopy) closeQuote(); continue; }
    const quote = /^>\s?(.*)$/.exec(line);
    if (quote) {
      appendQuoteLine(quote[1]);
      continue;
    }
    closeQuote();
    paragraph(line);
  }
  if (comment !== null) for (const line of comment) paragraph(line);
  if (fence !== null && fence.lines.length) codeBlock(fence.lines);
  return fragment;
}

// A half-written file must still preview: one truncated record from an
// interrupted agent run should not hide every valid record around it.
function readJsonLines(content) {
  return String(content || "").replace(/^\ufeff/, "").replace(/\r\n?/g, "\n").split("\n").map((line, index) => ({ line: index + 1, text: line.trim() })).filter((row) => row.text).map((row) => {
    try { return { line: row.line, record: JSON.parse(row.text) }; }
    catch (error) { return { line: row.line, error: error.message, text: row.text }; }
  });
}

function friendlyKey(key) {
  const labels = {
    id: "Mã số", name: "Tên", title: "Tiêu đề", description: "Ghi chú", summary: "Tóm tắt",
    character: "Nhân vật", character_id: "Mã nhân vật", location: "Không gian cảnh", location_id: "Mã bối cảnh",
    dialogue: "Lời thoại", action: "Hành động", prompt: "Prompt tạo nội dung", role: "Vai trò", type: "Loại",
    episode_id: "Tập phim", scene_id: "Cảnh", shot_id: "Cú máy", beat_id: "Nhịp truyện",
    objective: "Mục tiêu", conflict: "Xung đột", turn: "Bước ngoặt", emotion: "Cảm xúc", relationship: "Quan hệ",
    costume: "Trang phục", prop: "Đạo cụ", props: "Đạo cụ", lighting: "Ánh sáng", camera: "Quay phim",
    composition: "Bố cục", duration: "Thời lượng", start_boundary: "Khung đầu", end_boundary: "Khung cuối",
    boundary_role: "Vị trí trong khung", continuity_state: "Tính liên tục", notes: "Ghi chú thêm", value: "Nội dung",
  };
  const normalized = String(key).toLowerCase().replace(/-/g, "_");
  if (labels[normalized]) return labels[normalized];
  if (/[\u4e00-\u9fff]/.test(String(key))) return String(key).replace(/[_-]/g, " ");
  return String(key).replace(/([a-z0-9])([A-Z])/g, "$1 $2").replace(/[_-]+/g, " ").trim() || "Thông tin bổ sung";
}

function appendStructuredValue(node, value) {
  if (Array.isArray(value)) {
    if (!value.length) { node.textContent = "—"; return; }
    const list = element("ul");
    for (const item of value) { const row = element("li"); appendStructuredValue(row, item); list.append(row); }
    node.append(list);
    return;
  }
  if (value && typeof value === "object") {
    const entries = Object.entries(value);
    if (!entries.length) { node.textContent = "—"; return; }
    const list = element("dl");
    for (const [key, child] of entries) {
      const detail = element("dd");
      appendStructuredValue(detail, child);
      list.append(element("dt", "", friendlyKey(key)), detail);
    }
    node.append(list);
    return;
  }
  node.textContent = value === null || value === "" ? "—" : String(value);
}

function structuredCard(value, index) {
  const card = element("article", "structured-card");
  const projected = creatorProjection(value);
  if (projected === undefined || projected === null || typeof projected !== "object") {
    card.append(element("p", "", projected === undefined ? "Chưa có nội dung để hiển thị" : String(projected)));
    return card;
  }
  if (index !== null) card.append(element("span", "record-number", `Mục ${index + 1}`));
  const list = element("dl");
  for (const [key, raw] of Object.entries(projected)) {
    const detail = element("dd");
    appendStructuredValue(detail, raw);
    list.append(element("dt", "", friendlyKey(key)), detail);
  }
  if (!list.childNodes.length) list.append(element("dt", "", "Nội dung"), element("dd", "", "Chưa có nội dung để hiển thị"));
  card.append(list);
  return card;
}

function renderDocument(path, content) {
  const host = element("div", "doc");
  try {
    if (/\.md$/i.test(path)) host.append(renderMarkdown(content));
    else if (/\.json$/i.test(path)) host.append(structuredCard(JSON.parse(content), null));
    else if (/\.jsonl$/i.test(path)) {
      readJsonLines(content)
        .filter((row) => !(row.record && typeof row.record === "object" && row.record.record_type === "sources"))
        .forEach((row, index) => host.append(row.error
          ? element("p", "preview-warning", `Mục ${row.line} chưa đủ dữ liệu để hiển thị.`)
          : structuredCard(row.record, index)));
    } else host.append(element("pre", "", content));
  } catch (_error) {
    host.replaceChildren(element("p", "preview-warning", "Nội dung chưa đủ để hiển thị."));
  }
  return host;
}

/* ================================================================ icons */

const IC = {
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
  left: '<path d="m14.5 6-6 6 6 6"/>', right: '<path d="m9.5 6 6 6-6 6"/>', down: '<path d="m6 9.5 6 6 6-6"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>', check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  copy: '<rect x="8.5" y="8.5" width="11" height="11" rx="2"/><path d="M15.5 8.5V6a1.5 1.5 0 0 0-1.5-1.5H6A1.5 1.5 0 0 0 4.5 6v8A1.5 1.5 0 0 0 6 15.5h2.5"/>',
  edit: '<path d="M4.5 19.5h4l10-10a2.1 2.1 0 0 0-4-4l-10 10v4Z"/><path d="m13.5 6.5 4 4"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M2.5 12h2M19.5 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4"/>',
  moon: '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10Z"/>',
  play: '<path d="M8 5.5v13l10.5-6.5L8 5.5Z"/>',
  voice: '<path d="M12 4.5a3 3 0 0 0-3 3v4a3 3 0 0 0 6 0v-4a3 3 0 0 0-3-3Z"/><path d="M6 11.5a6 6 0 0 0 12 0M12 17.5v2.5"/>',
  sfx: '<path d="M5 13v-2M9 16V8M13 19V5M17 16V8M21 13v-2"/>',
  text: '<rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="M8 10h8M8 14h5"/>',
  lock: '<rect x="5.5" y="10.5" width="13" height="9" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
  alert: '<path d="M12 4 2.8 19.5h18.4L12 4Z"/><path d="M12 10v4.5M12 17.2v.3"/>',
  film: '<rect x="4.5" y="3.5" width="15" height="17" rx="2"/><path d="M4.5 8h15M4.5 16h15M9 3.5v4.5M15 3.5v4.5M9 16v4.5M15 16v4.5"/>',
  place: '<path d="M12 20.5s-6-5.2-6-10a6 6 0 0 1 12 0c0 4.8-6 10-6 10Z"/><circle cx="12" cy="10.5" r="2.2"/>',
  prop: '<path d="M7 7.5h10l-1 12H8l-1-12Z"/><path d="M9.5 7.5V5.5h5v2"/>',
  person: '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 19.5c1.2-3.4 3.9-5 7-5s5.8 1.6 7 5"/>',
  list: '<path d="M9 6.5h11M9 12h11M9 17.5h11M4.5 6.5h.01M4.5 12h.01M4.5 17.5h.01"/>',
  grid: '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
  doc: '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4M9.5 12h6M9.5 15.5h6"/>',
  media: '<rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="m10 9.5 4.5 2.5-4.5 2.5z"/>',
};
const icon = (name, cls = "i") => `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true">${IC[name] || ""}</svg>`;
const fillIcon = (name) => icon(name, "i fill");

/* ================================================================ state */

const S = {
  apiBase: "",
  projects: [],
  project: null,
  series: null,
  tree: null,
  status: null,
  episodes: new Map(),
  theme: local.get("theme", "auto"),
  layout: local.get("layout", "cards"),
  reviewFilter: "all",
  copied: new Set(),
  edit: null,
  lastHash: "",
  projectSequence: 0,
  renderSequence: 0,
  pendingLine: null,
  palette: { sel: 0, items: [], scope: "ep", timer: null, sequence: 0 },
};

async function api(path, options) {
  const requestPath = S.apiBase && path.startsWith("/api/") ? `${S.apiBase}${path}` : path;
  const response = await fetch(requestPath, options);
  let data;
  try { data = await response.json(); } catch (_error) { throw new Error("invalid dashboard response"); }
  if (!response.ok) {
    const error = new Error((data && data.error) || `HTTP ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return data;
}

async function establishSession() {
  const raw = location.hash.startsWith("#") ? location.hash.slice(1) : "";
  const token = raw && !raw.startsWith("/") ? raw : "";
  const storageKey = "shortDramaApiBase";
  if (!token) {
    try { S.apiBase = sessionStorage.getItem(storageKey) || ""; } catch (_error) { S.apiBase = ""; }
    return;
  }
  const response = await fetch("/api/session", { method: "POST", headers: { "X-Short-Drama-Token": token } });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  if (typeof data.apiBase !== "string" || !data.apiBase.startsWith("/_short_drama/")) throw new Error("Phản hồi từ phiên cục bộ không hợp lệ");
  S.apiBase = data.apiBase;
  try { sessionStorage.setItem(storageKey, S.apiBase); } catch (_error) { /* private window */ }
  history.replaceState(null, "", `${location.pathname}${location.search}#/`);
}

const query = (params) => new URLSearchParams(params).toString();
const mediaUrl = (path) => `${S.apiBase}/api/media/content?${query({ project: S.project, path })}`;

function flatten(nodes, out = []) {
  for (const node of nodes || []) {
    if (node.type === "directory") flatten(node.children, out);
    else out.push(node);
  }
  return out;
}

async function loadProject(id) {
  const sequence = ++S.projectSequence;
  const [series, tree] = await Promise.all([
    api(`/api/series?${query({ project: id })}`),
    api(`/api/tree?${query({ project: id })}`),
  ]);
  if (sequence !== S.projectSequence) return false;
  S.project = id;
  S.series = series;
  S.tree = tree;
  S.files = flatten(tree.tree);
  S.episodes = new Map();
  S.status = null;
  S.copied = new Set(local.get(`copied.${id}`, []));
  local.set("project", id);
  if (hasTrackedArtifactState(series?.lifecycle?.artifact_state)) {
    const status = await api(`/api/status?${query({ project: id })}`).catch(() => null);
    if (sequence !== S.projectSequence || S.project !== id) return false;
    S.status = status;
  }
  return true;
}

async function loadEpisode(ep) {
  if (S.episodes.has(ep)) return S.episodes.get(ep);
  const projectId = S.project;
  const episodesMap = S.episodes;
  // A save or project switch may swap S.episodes / S.project while this request is in flight;
  // never populate a newer cache with stale data.
  const data = await api(`/api/episode?${query({ project: projectId, ep })}`);
  if (S.project === projectId && S.episodes === episodesMap) {
    episodesMap.set(ep, data);
  }
  return data;
}

async function refreshProject() {
  const projectId = S.project;
  const sequence = S.projectSequence;
  if (!projectId) return false;
  const [series, tree] = await Promise.all([
    api(`/api/series?${query({ project: projectId })}`),
    api(`/api/tree?${query({ project: projectId })}`),
  ]);
  if (S.project !== projectId || sequence !== S.projectSequence) return false;
  S.series = series;
  S.tree = tree;
  S.files = flatten(tree.tree);
  S.episodes = new Map();
  return true;
}

/* ================================================================ chrome */

const rowById = (id) => S.series?.episodes.find((row) => row.id === id) || null;
const target = () => S.series?.format?.target_seconds_per_episode || null;
const isDark = () => S.theme === "dark" || (S.theme === "auto" && typeof matchMedia === "function" && matchMedia("(prefers-color-scheme: dark)").matches);

function applyTheme() {
  if (S.theme === "auto") document.documentElement.removeAttribute("data-theme");
  else document.documentElement.dataset.theme = S.theme;
}

function renderTop(route) {
  const rows = S.series?.episodes || [];
  // A raw document or its editor still sits inside its episode.
  const crumbEp = route.ep || episodeName(route.q.get("path") || "");
  const row = crumbEp ? rowById(crumbEp) : null;
  const index = row ? rows.indexOf(row) : -1;
  const title = creatorTitle(S.series?.title);
  const project = S.projects.length > 1
    ? `<select id="projectSelect" aria-label="Chọn dự án phim">${S.projects.map((item) => `<option value="${esc(item.id)}" ${item.id === S.project ? "selected" : ""}>“${esc(creatorTitle(item.title))}”</option>`).join("")}</select>`
    : `<span class="t">“${esc(title)}”</span>`;
  const viewKey = route.page === "episode" ? route.view : "";
  $("#topbar").innerHTML = `
    <a class="zs-mark" href="#/" aria-label="Về tổng quan toàn phim">DS</a>
    <nav class="crumbs" aria-label="Vị trí">
      ${S.projects.length > 1 ? `<span class="crumb proj">${project}</span>` : `<a class="crumb proj" href="#/">${project}${row ? "" : '<span class="s">Toàn phim</span>'}</a>`}
      ${row ? `<span class="crumb-sep hide-s">/</span>
        <button class="crumb" id="epMenuBtn" type="button" aria-haspopup="true"><span class="t mono">${esc(row.id)}</span><span class="s">${esc(row.title || "Chưa đặt tên")}</span>${icon("down")}</button>
        <button class="step-btn" type="button" data-go="#/${esc(rows[index - 1]?.id || "")}/${esc(viewKey)}" ${index > 0 ? "" : "disabled"} aria-label="Tập trước">${icon("left")}</button>
        <button class="step-btn" type="button" data-go="#/${esc(rows[index + 1]?.id || "")}/${esc(viewKey)}" ${index >= 0 && index < rows.length - 1 ? "" : "disabled"} aria-label="Tập sau">${icon("right")}</button>` : ""}
    </nav>
    <span class="spacer"></span>
    <button class="search-trigger" type="button" data-act="search" aria-label="Tìm kiếm">${icon("search")}<span>Tìm lời thoại, cú máy, thiết kế…</span><kbd>⌘K</kbd></button>
    <button class="icon-btn theme-btn" type="button" data-act="theme" aria-label="${isDark() ? "Chuyển sang giao diện sáng" : "Chuyển sang giao diện tối"}">${icon(isDark() ? "sun" : "moon")}</button>`;
  const bar = $("#stagebar");
  bar.hidden = !(route.page === "episode" && row) || Boolean(row?.legacy);
  if (bar.hidden) { bar.innerHTML = ""; return; }
  const E = S.episodes.get(row.id);
  const meta = stageMeta(row, E);
  const dot = (key) => {
    if (!key) return "";
    const state = stageState(row, key);
    return `<i class="dot ${state}" aria-hidden="true"></i>`;
  };
  bar.innerHTML = VIEWS.map((view, i) => `${i > 1 ? '<span class="tab-sep"></span>' : ""}<a class="tab" data-stage="${view.key || "home"}" href="#/${esc(row.id)}${view.key ? `/${view.key}` : ""}" ${route.view === view.key ? 'aria-current="page"' : ""}>${dot(view.key)}<span class="lbl">${view.label}</span>${meta[view.key] ? `<span class="meta">${esc(meta[view.key])}</span>` : ""}</a>`).join("");
  const current = $(".tab[aria-current]", bar);
  if (current) bar.scrollLeft = Math.max(0, current.offsetLeft - bar.clientWidth / 2 + current.clientWidth / 2);
}

function stageState(row, key) {
  if (key === "review") return !row.has.review ? "" : reviewPassed(row) ? "on" : "warn";
  if (key === "prompts") return row.has.imgp && row.has.vidp ? "on" : "";
  if (key === "film") return row.has.film ? "on" : "";
  return row.has[key] ? "on" : "";
}

function stageMeta(row, E) {
  const findings = row.review.must + row.review.should + row.review.could;
  const prompts = E ? (E.imagePrompts?.length || 0) + (E.videoPrompts?.length || 0) + (E.musicPrompts?.length || 0) : null;
  return {
    "": "",
    script: row.has.script ? (E?.script ? `${E.script.scenes.length} cảnh` : "Đã viết") : "Chưa viết",
    settings: row.has.settings ? (E?.settings ? `${E.settings.items.length} mục` : "Đã viết") : "Chưa viết",
    board: row.has.board ? `${row.shots || "—"} cú máy` : "Chưa viết",
    prompts: row.has.imgp || row.has.vidp ? (prompts != null ? `${prompts} mục` : "Đã viết") : "Chưa viết",
    film: row.has.film ? fmt(row.cutSeconds || row.seconds) : row.has.cut ? "Chưa kết xuất" : "Chưa dựng",
    review: row.has.review ? (findings ? `${findings} mục` : "Đã thẩm định") : "Không",
  };
}

function episodeMenu(anchor) {
  closeMenus();
  const route = parseRoute(location.hash);
  const menu = document.createElement("div");
  menu.className = "menu";
  menu.id = "epMenu";
  menu.innerHTML = (S.series?.episodes || []).map((row) => `<a href="#/${esc(row.id)}/${esc(route.view)}" ${row.id === route.ep ? 'aria-current="true"' : ""}><span class="menu-id">${esc(row.id)}</span><span class="menu-t">${esc(row.title || "Chưa bắt đầu")}</span>${pips(row)}</a>`).join("");
  const box = anchor.getBoundingClientRect();
  menu.dataset.css = `left:${Math.max(8, Math.min(box.left, innerWidth - 300))}px;top:${box.bottom + 6}px`;
  document.body.append(menu);
  applyCss(menu.parentNode);
}
const closeMenus = () => $$(".menu").forEach((menu) => menu.remove());

function pips(row) {
  return `<span class="pips" aria-hidden="true">${STAGES.map((stage) => `<i class="${stage.key === "review" ? (!row.has.review ? "" : reviewPassed(row) ? "on" : "warn") : row.has[stage.key] ? "on" : ""}"></i>`).join("")}</span>`;
}

/* ================================================================ shared bits */

function copyButton(text, key, label = "Sao chép") {
  const done = key && S.copied.has(key);
  return `<button class="btn sm ${done ? "done" : ""}" type="button" data-copy="${esc(text)}" ${key ? `data-key="${esc(key)}"` : ""}>${icon(done ? "check" : "copy")}${done ? "Đã sao chép" : label}</button>`;
}
function askButton(ask, primary = true, label = "Sao chép cho trợ lý") {
  if (!ask) return "";
  return `<button class="btn sm ${primary ? "primary" : ""}" type="button" data-copy="${esc(ask)}" data-copy-label="Đã sao chép. Dán vào cuộc trò chuyện với trợ lý">${icon("copy")}${label}</button>`;
}
/** Distance from a target value, stated without judging it: the profile gives the target, not a tolerance. */
function gapText(value, goal) {
  const d = Math.round((value - goal) * 10) / 10;
  return d === 0 ? "Đạt đúng mục tiêu" : `${d > 0 ? "dài hơn" : "ngắn hơn"} ${num(Math.abs(d))} giây`;
}
const gap = (value, goal) => `<span class="status">${esc(gapText(value, goal))}</span>`;
function statusMark(ok, words = ["Đạt", "Lệch mục tiêu"]) {
  return `<span class="status ${ok ? "ok" : "warn"}">${icon(ok ? "check" : "alert")}${ok ? words[0] : words[1]}</span>`;
}
function problemNotices(E) {
  return (E.problems || []).map((problem) => `<div class="notice" role="note">${icon("alert")}<span>${esc(problem)}</span></div>`).join("");
}
function editButton(path, at = "", label = "Sửa bản gốc", cls = "btn") {
  if (!path) return "";
  const back = (typeof location !== "undefined" && location.hash) || "#/";
  return `<a class="${cls}" href="#/edit?${esc(query({ path, ...(at ? { at } : {}), back }))}">${icon("edit")}${label}</a>`;
}
function missingView(row, what) {
  const stage = { script: "Kịch bản", settings: "Thiết kế hình ảnh", board: "Phân cảnh", prompts: "Prompt", film: "Danh sách dựng", review: "Nhận xét thẩm định" }[what];
  const ask = what === "film" ? `Hãy viết Danh sách dựng.md cho tập ${row.id}.` : what === "review" ? `Hãy thẩm định ${row.id}.` : what === "prompts" ? `Hãy viết Prompt ảnh.md và Prompt video.md cho tập ${row.id}.` : `Hãy viết ${stage}.md cho tập ${row.id}.`;
  return `<div class="wrap"><div class="empty"><h3>${esc(row.id)} chưa có ${stage.toLocaleLowerCase("vi")}</h3><p>Bắt đầu bước này trong cuộc trò chuyện với trợ lý. Mở lại trang khi bản thảo đã sẵn sàng.</p><button class="btn primary" type="button" data-copy="${esc(ask)}" data-copy-label="Đã sao chép. Dán vào cuộc trò chuyện với trợ lý">${icon("copy")}Sao chép cho trợ lý: ${esc(ask)}</button></div></div>`;
}
function rawFallback(E, path, heading) {
  return `<div class="wrap"><div class="head"><div><h2>${esc(heading)}</h2><div class="sub">Hiển thị bản gốc</div></div><div class="actions">${editButton(path)}</div></div>${problemNotices(E)}<div data-raw="${esc(path)}"><div class="loading">Đang đọc bản gốc…</div></div></div>`;
}

function placeholderSVG(shot) {
  // A framing diagram: how much of a person this shot size shows.
  const sizes = { "Viễn cảnh": [0.22, 0.62], "Toàn cảnh": [0.42, 0.52], "Trung cảnh": [0.9, 0.62], "Trung cận": [1.35, 0.72], "Cận cảnh": [1.9, 0.82], "Cận đặc tả": [3.2, 1.02], "Đặc tả": [5.4, 1.35] };
  const size = sizes[shot.scale];
  let figure;
  if (!size) {
    figure = shot.scale === "Chi tiết"
      ? '<rect class="ph-fig" x="27" y="62" width="36" height="36" rx="6" stroke-width="1.5"/><circle class="ph-dot" cx="45" cy="80" r="6"/>'
      : '<text x="45" y="84" text-anchor="middle" font-size="22">?</text>';
  } else {
    const [zoom, y] = size;
    figure = `<g class="ph-fig" transform="translate(45 ${(160 * y * 0.5 + 18).toFixed(1)}) scale(${zoom})" stroke-width="${(1.4 / zoom).toFixed(3)}"><circle cx="0" cy="-26" r="11"/><path d="M-24 22c0-17 10-30 24-30s24 13 24 30v60h-48z"/></g>`;
  }
  return `<svg class="ph" viewBox="0 0 90 160" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect class="ph-bg" width="90" height="160"/><path class="ph-edge" d="M0 0h90v160H0z"/>${figure}<text x="45" y="150" text-anchor="middle" font-size="9">${esc(shot.scale || "Chưa ghi cỡ cảnh")}</text></svg>`;
}

/* ================================================================ episode context */

/** A still's “Chuyển động máy” as the cut list writes it: Cố định, or Tiến máy 6%. */
const moveLabel = (cut) => (!cut.move || cut.move.kind === "Cố định" ? "Cố định" : cut.move.rate != null ? `${cut.move.kind} ${cut.move.rate}%/giây` : `${cut.move.kind} ${cut.move.amount}%`);

function context(E) {
  const shots = E.board?.shots || [];
  const cuts = E.cutlist?.cuts || [];
  const clipByShot = {};
  for (const cut of cuts) {
    if (!E.media.clips[cut.id]) continue;
    const targets = Array.isArray(cut.group_shots) && cut.group_shots.length ? cut.group_shots : cut.shot ? [cut.shot] : [];
    for (const shotId of targets) if (!clipByShot[shotId]) clipByShot[shotId] = { path: E.media.clips[cut.id], cut };
  }
  const promptByShot = Object.fromEntries((E.videoPrompts || []).map((prompt) => [prompt.shot, prompt]));
  return {
    E,
    shots,
    shot: Object.fromEntries(shots.map((shot) => [shot.id, shot])),
    total: shots.reduce((sum, shot) => sum + shot.sec, 0),
    cuts,
    cutTotal: E.cutlist?.seconds || 0,
    scenes: E.script?.scenes || [],
    findings: E.review?.findings || [],
    profile: S.series?.rhythm || null,
    target: target(),
    clipByShot,
    promptByShot,
    lines: lineShots(cuts),
    frame: (shot) => E.media.frames[shot.id] || null,
  };
}
const findingsFor = (C, id) => C.findings.filter((finding) => finding.targets.includes(id));
const placeOf = (C, sceneId) => C.scenes.find((scene) => scene.id === sceneId)?.place || "";

function thumb(C, shot, withSeconds = true) {
  const frame = C.frame(shot);
  const clip = C.clipByShot[shot.id];
  return `<div class="thumb">${frame ? `<img src="${esc(mediaUrl(frame))}" alt="Khung hình đầu của ${esc(shot.title)}" loading="lazy">` : placeholderSVG(shot)}${clip ? `<span class="clip" title="Đã có tư liệu">${fillIcon("play")}</span>` : ""}${withSeconds ? `<span class="sec">${esc(num(shot.sec))}s</span>` : ""}</div>`;
}

/* ================================================================ overview */

function aspectLabel(ratio) {
  const r = String(ratio || "").trim();
  if (!r) return "";
  const match = /^(\d+(?:\.\d+)?)\s*[:: /]\s*(\d+(?:\.\d+)?)$/.exec(r);
  if (!match) return `Tỷ lệ khung ${r}`;
  const w = Number(match[1]);
  const h = Number(match[2]);
  if (!(w > 0 && h > 0)) return `Tỷ lệ khung ${r}`;
  if (w < h) return `Khung dọc ${r}`;
  if (w > h) return `Khung ngang ${r}`;
  return `Khung vuông ${r}`;
}

function viewOverview() {
  const series = S.series;
  const rows = series.episodes;
  const count = series.format.episode_count || rows.length;
  const perEpisode = target();
  const [statusLabel] = creatorStatus(series.lifecycle, null, rows);
  const withStage = (key) => rows.filter((row) => row.has[key]).length;
  const cut = rows.filter((row) => row.has.film || row.has.cut).reduce((sum, row) => sum + (row.cutSeconds || 0), 0);
  const whole = perEpisode ? count * perEpisode : 0;
  const todos = seriesTodos(rows);
  const meta = [aspectLabel(series.format.aspect_ratio), `${count} tập`, perEpisode ? `Mục tiêu mỗi tập ${perEpisode} giây` : ""].filter(Boolean);
  const kpi = (label, value, of, unit) => `<div class="card kpi"><div class="k">${label}</div><div class="v">${value}<small>/ ${of} ${unit}</small></div><div class="bar"><i data-css="width:${of ? Math.min(100, (value / of) * 100) : 0}%"></i></div></div>`;
  const profile = series.rhythm;
  const projectFiles = (S.files || []).filter((file) => !episodeName(file.path) && creatorSection(file.path, S.status?.ownership));
  return `<div class="wrap" data-view="overview">
  <section class="hero">
    <div class="hero-t">
      <div class="eyebrow">Toàn phim · ${esc(statusLabel)}</div>
      <h1>“${esc(creatorTitle(series.title))}”</h1>
      <div class="meta">${meta.map((item) => `<span>${esc(item)}</span>`).join("")}</div>
      <div class="kpis">
        ${kpi("Kịch bản", withStage("script"), count, "tập")}
        ${kpi("Phân cảnh", withStage("board"), count, "tập")}
        ${kpi("Phim hoàn chỉnh", withStage("film"), count, "tập")}
        <div class="card kpi"><div class="k">${whole ? "Thời lượng đã dựng / Mục tiêu toàn phim" : "Thời lượng đã dựng"}</div><div class="v">${fmt(cut)}${whole ? `<small>/ ${fmt(whole)}</small>` : ""}</div><div class="bar"><i data-css="width:${whole ? Math.min(100, (cut / whole) * 100) : 0}%"></i></div></div>
      </div>
    </div>
    <div class="card next" id="nextSteps">
      <div class="eyebrow">Việc tiếp theo</div>
      ${todos.length ? todos.map((item, i) => `<div class="todo" data-ep="${esc(item.row.id)}"><span class="num ${i ? "soft" : ""}">${i + 1}</span><div><div class="t"><span class="mono">${esc(item.row.id)}</span> · ${esc(item.next.text)}</div><div class="d">${esc(todoDetail(item.row, item.next))}</div></div>
        <div class="acts">${askButton(item.next.ask, i === 0)}<a class="btn sm ghost" href="${esc(item.next.href)}">Mở</a></div></div>`).join("") : `<div class="todo"><span class="num">✓</span><div><div class="t">${rows.length ? "Tất cả các tập đã hoàn tất" : "Chưa có tập"}</div><div class="d">${rows.length ? "Có thể yêu cầu trợ lý xuất dự án." : "Hãy yêu cầu trợ lý tạo tập đầu tiên."}</div></div></div>`}
      <p class="foot">Bàn làm phim đọc và lưu Markdown. Xác nhận việc viết, tạo tư liệu và kết xuất trong cuộc trò chuyện với trợ lý.</p>
    </div>
  </section>

  <div class="section-t"><h3>Tiến độ từng tập</h3><span class="n">${rows.length} tập · Chọn một hàng để mở tập</span></div>
  ${rows.length ? `<div class="card matrix-wrap"><table class="matrix">
    <thead>
      <tr><th colspan="2"></th><th class="group" colspan="5">Tài liệu sáng tác</th><th class="group" colspan="2">Hậu kỳ</th><th colspan="3"></th></tr>
      <tr><th>Tập</th><th>Tên tập</th>${STAGES.map((stage) => `<th class="c">${stage.label}</th>`).join("")}<th>Thời lượng / Mục tiêu</th><th>Việc tiếp theo</th></tr>
    </thead>
    <tbody>${rows.map((row) => {
      const next = nextFor(row);
      const dur = row.cutSeconds || row.seconds;
      const dim = !DOCUMENT_STAGES.some((stage) => row.has[stage.key]) && !row.legacy;
      return `<tr data-go="#/${esc(row.id)}" data-episode="${esc(row.id)}" class="${dim ? "dim" : ""}"><td class="ep"><a href="#/${esc(row.id)}">${esc(row.id)}</a></td><td class="ttl">${esc(row.title || (row.legacy ? "Định dạng cũ" : "Chưa bắt đầu"))}</td>
      ${STAGES.map((stage) => { const warn = stage.key === "review" && reviewNeedsAttention(row); const on = row.has[stage.key]; const warnNote = row.review.must ? ": Có mục bắt buộc sửa" : `: ${row.reviewLabel || "Chưa đạt thẩm định"}`;
        return `<td><div class="cell"><span class="pip ${warn ? "warn" : on ? "on" : ""}" title="${stage.label}${warn ? esc(warnNote) : on ? ": Đã có" : ": chưa có"}" data-stage="${stage.key}" data-on="${on ? 1 : 0}">${warn ? icon("alert") : on ? icon("check") : ""}<span class="sr-only">${stage.label}${warn ? esc(warnNote) : on ? ": Đã có" : ": chưa có"}</span></span></div></td>`; }).join("")}
      <td>${dur ? `<div class="dur"><span class="mono">${fmt(dur)}</span>${perEpisode ? `<span class="bar"><i data-css="width:${Math.min(100, (dur / (perEpisode * 1.25)) * 100)}%"></i><span class="tgt" data-css="left:80%"></span></span>` : ""}</div>` : '<span class="muted">—</span>'}</td>
      <td class="nextcell">${dim ? '<span class="muted">Chưa bắt đầu</span>' : next.kind === "fix" ? `<b>${esc(next.text)}</b>` : esc(next.text)}</td></tr>`; }).join("")}</tbody>
  </table></div>
  <div class="ep-cards">${rows.map((row) => { const next = nextFor(row); const dur = row.cutSeconds || row.seconds;
    return `<a class="card ep-card" href="#/${esc(row.id)}" data-episode="${esc(row.id)}"><div class="r1"><span class="ep">${esc(row.id)}</span><span class="ttl">${esc(row.title || "Chưa bắt đầu")}</span>${row.review.must ? `<span class="revdot">${icon("alert")}${row.review.must} Bắt buộc sửa</span>` : reviewNeedsAttention(row) ? `<span class="revdot">${icon("alert")}${esc(row.reviewLabel || "Chờ kiểm tra lại")}</span>` : ""}</div>
    <div class="segs" aria-hidden="true">${STAGES.map((stage) => `<i class="${stage.key === "review" ? (!row.has.review ? "" : reviewPassed(row) ? "on" : "warn") : row.has[stage.key] ? "on" : ""}"></i>`).join("")}</div>
    <div class="r3"><span>${STAGES.filter((stage) => row.has[stage.key]).length}/8 · ${dur ? fmt(dur) : "—"}</span><span>${esc(next.kind === "done" ? "Sẵn sàng xuất" : next.text)}</span></div></a>`; }).join("")}</div>` : `<div class="empty"><h3>Chưa có tập</h3><p>Mỗi tập nằm trong một thư mục riêng, ví dụ Tập phim/EP001.</p></div>`}

  <div class="twocol">
    <div><div class="section-t"><h3>Mục tiêu nhịp phim</h3><span class="n">${profile ? "Đã xác nhận · Dùng để đối chiếu khi phân cảnh và thẩm định" : "Chưa thiết lập"}</span></div>
      ${(() => { const pRows = rhythmProfileRows(profile); return pRows.length ? `<div class="card profile">${pRows.map(([key, value]) => `<div class="row"><span class="k">${key}</span><span class="v">${esc(value)}</span></div>`).join("")}</div>`
      : `<div class="empty"><p>Khi có mục tiêu, bạn sẽ thấy thời lượng cú máy, tỷ lệ cận cảnh và tỷ lệ lời dẫn so với mục tiêu.</p>${askButton("Hãy đề xuất mục tiêu nhịp phim cho dự án này và lưu lại khi tôi xác nhận.", false, "Sao chép cho trợ lý")}</div>`; })()}</div>
    <div><div class="section-t"><h3>Nhân vật</h3><span class="n">Từ thiết kế hình ảnh của các tập</span></div>
      ${series.cast.length ? `<div class="card cast">${series.cast.map((person) => `<a class="person" href="#/${esc(person.ep)}/settings/${encodeURIComponent(settingKey("Nhân vật", person.name))}"><span class="tile">${esc(person.name[0] || "?")}</span><div><div class="pn">${esc(person.name)}</div><div class="pd">${esc(person.desc)}</div><div class="pd">${esc(person.ep)} · ${person.shots} cú máy</div></div></a>`).join("")}</div>` : '<div class="empty"><p>Nhân vật sẽ xuất hiện ở đây khi có thiết kế hình ảnh.</p></div>'}</div>
  </div>

  <div class="section-t"><h3>Tệp dự án</h3><span class="n">${projectFiles.length} tệp</span><a class="more" href="#/files">Tất cả tệp →</a></div>
  ${projectFiles.length ? `<div class="card files-list">${projectFiles.slice(0, 8).map(fileRow).join("")}</div>` : '<p class="muted small">Chưa có tệp nào khác ở cấp dự án.</p>'}
</div>`;
}

function todoDetail(row, next) {
  if (next.kind === "fix" || next.kind === "legacy" || (next.kind === "review" && next.detail)) return next.detail || "";
  const done = DOCUMENT_STAGES.filter((stage) => row.has[stage.key]).map((stage) => stage.label);
  return done.length ? `Đã có: ${done.join(", ")}` : "Chưa có tài liệu";
}

function fileRow(file) {
  const kind = file.type === "media" ? "media" : "doc";
  const section = CONTENT_META[creatorSection(file.path, S.status?.ownership)]?.label || "";
  return `<a class="file-row" href="#/file?${esc(query({ path: file.path }))}">${icon(kind)}<span><div class="fn">${esc(fileLabel(file.path))}</div><div class="fk">${esc([episodeName(file.path), section].filter(Boolean).join(" · "))}</div></span><span class="muted small">${file.type === "media" ? esc(formatBytes(file.size)) : ""}</span></a>`;
}

/* ================================================================ episode home */

function viewEpisode(row, E) {
  const C = context(E);
  const next = nextFor(row);
  const counts = { must: 0, should: 0, could: 0 };
  C.findings.forEach((finding) => counts[finding.sev]++);
  const spoken = C.scenes.flatMap((scene) => scene.blocks).filter((block) => block.k === "line").length;
  const facts = {
    script: E.script ? `${C.scenes.length} cảnh · ${spoken} câu thoại${E.metrics.vo != null ? ` · Lời dẫn ${pct(E.metrics.vo)}` : ""}` : "Xem bản gốc",
    settings: E.settings ? `${E.settings.items.length} mục${E.settings.era.period ? ` · Thời đại: ${E.settings.era.period}` : ""}` : "Xem bản gốc",
    board: E.board ? `${C.shots.length} cú máy · ${num(C.total)} giây${E.metrics.avg != null ? ` · trung bình ${num(E.metrics.avg)} giây` : ""}` : "Xem bản gốc",
    prompts: `Hình ảnh tĩnh ${E.imagePrompts?.length ?? "—"} mục · Video ${E.videoPrompts?.length ?? "—"} mục${E.musicPrompts?.length ? ` · Nhạc nền ${E.musicPrompts.length} mục` : ""}`,
    film: E.cutlist ? `${C.cuts.length} đoạn · ${fmt(C.cutTotal)}${E.media.film ? " · Đã kết xuất" : " · Chưa kết xuất"}` : E.media.film ? "Đã có bản phim" : "Xem bản gốc",
    review: E.review ? `${E.review.verdict || "Đã viết"} · Bắt buộc sửa ${counts.must} · Nên sửa ${counts.should}` : "Xem bản gốc",
  };
  const docRows = [
    ["script", "Kịch bản", row.has.script, "Kịch bản.md"],
    ["settings", "Thiết kế hình ảnh", row.has.settings, "Thiết kế hình ảnh.md"],
    ["board", "Phân cảnh", row.has.board, "Phân cảnh.md"],
    ["prompts", "Prompt", row.has.imgp || row.has.vidp, row.has.imgp && row.has.vidp ? "Prompt ảnh.md · Prompt video.md" : row.has.imgp ? "Prompt ảnh.md" : "Prompt video.md"],
    ["film", "Dựng và xuất phim", row.has.cut || row.has.film, "Danh sách dựng.md"],
    ["review", "Thẩm định", row.has.review, "Nhận xét thẩm định"],
  ];
  const checks = rhythmChecks(E.metrics, C.profile, C.target);
  const others = (S.files || []).filter((file) => episodeName(file.path) === row.id && !isStageDocument(file.path));
  const still = C.shots.map((shot) => C.frame(shot)).find(Boolean);
  const poster = E.media.film
    ? `<div class="poster"><video src="${esc(mediaUrl(E.media.film))}#t=0.5" ${still ? `poster="${esc(mediaUrl(still))}"` : ""} preload="metadata" muted playsinline aria-label="Hình ảnh phim hoàn chỉnh"></video><a class="btn primary play" href="#/${esc(row.id)}/film">${fillIcon("play")}Phát phim ${fmt(C.cutTotal || 0)}</a></div>`
    : C.shots.find((shot) => C.frame(shot))
      ? `<div class="poster"><img src="${esc(mediaUrl(C.frame(C.shots.find((shot) => C.frame(shot)))))}" alt="Khung hình đầu"><a class="btn play" href="#/${esc(row.id)}/film">Chưa có phim hoàn chỉnh</a></div>`
      : `<div class="poster empty-poster"><span class="ph-note">Chưa có phim hoàn chỉnh. Lập danh sách dựng và kết xuất để phát phim tại đây.</span></div>`;
  return `<div class="wrap" data-view="episode"><div class="ephome">
    <div>${poster}</div>
    <div>
      <div class="head"><div><div class="eyebrow">${esc(row.id)}</div><h2 class="serif">${esc(row.title || "Chưa đặt tên")}</h2><div class="sub">${[C.scenes.length ? `${C.scenes.length} cảnh` : "", C.shots.length ? `${C.shots.length} cú máy` : "", C.shots.length ? `${num(C.total)} giây${C.target != null ? ` (Mục tiêu ${C.target} giây)` : ""}` : ""].filter(Boolean).join(" · ") || "Chưa có nội dung"}</div></div></div>
      ${problemNotices(E)}
      ${next.kind !== "done" ? `<div class="card next"><div class="todo"><span class="num">!</span><div><div class="t">${esc(next.text)}</div><div class="d">${esc(todoDetail(row, next))}</div></div>
        <div class="acts">${askButton(next.ask)}${next.href !== `#/${row.id}` ? `<a class="btn sm" href="${esc(next.href)}">Xem</a>` : ""}</div></div></div>` : ""}
      ${checks.length ? `<div class="section-t"><h3>Đối chiếu với mục tiêu nhịp phim</h3><span class="n">Các chỉ số dùng để tham khảo khi sáng tác</span></div><div class="gauges">${checks.map((check) => gauge(check, C)).join("")}</div>` : ""}
      <div class="section-t"><h3>Tài liệu của tập</h3></div>
      <div class="card pipeline">${docRows.map(([key, name, present, doc]) => {
        const revWarn = key === "review" && (counts.must > 0 || !reviewPassed(row, E.review));
        return present
          ? `<a class="pl-row" href="#/${esc(row.id)}/${key}"><span class="pip ${revWarn ? "warn" : "on"}">${revWarn ? icon("alert") : icon("check")}</span><span><div class="nm">${name}</div><div class="muted small">${esc(doc)}</div></span><span class="fx">${esc(facts[key])}</span><span class="go">${icon("right")}</span></a>`
          : `<a class="pl-row" href="#/${esc(row.id)}/${key}"><span class="pip"></span><span><div class="nm">${name}</div><div class="muted small">${esc(doc)}</div></span><span class="fx muted">chưa có</span><span class="go">${icon("right")}</span></a>`;
      }).join("")}</div>
      ${others.length ? `<div class="section-t"><h3>Các tệp khác của tập</h3><span class="n">${others.length} tệp</span></div><div class="card files-list">${others.map(fileRow).join("")}</div>` : ""}
    </div></div></div>`;
}

function isStageDocument(path) {
  const parts = pathSegments(path);
  return parts.length === 3 && ["Kịch bản.md", "Thiết kế hình ảnh.md", "Phân cảnh.md", "Prompt ảnh.md", "Prompt video.md", "Danh sách dựng.md"].includes(parts[2]) || /-Thẩm định\.md$/.test(parts.at(-1) || "");
}

function viewLegacyEpisode(row) {
  const files = (S.files || []).filter((file) => episodeName(file.path) === row.id && creatorSection(file.path));
  return `<div class="wrap" data-view="episode"><div class="head"><div><div class="eyebrow">${esc(row.id)}</div><h2 class="serif">${esc(row.title || row.id)}</h2><div class="sub">Tập này dùng định dạng cũ. Mở tệp để đọc bản gốc</div></div></div>
    <div class="card files-list">${files.map(fileRow).join("") || '<p class="muted small">Chưa có tệp để đọc.</p>'}</div></div>`;
}

function gauge(check, C) {
  const share = Boolean(check.share);
  const value = share ? pct(check.value) : num(check.value);
  const goal = share ? pct(check.goal) : `${num(check.goal)} giây`;
  let max, fill, zone, tick, foot;
  if (check.key === "seconds") {
    max = check.goal * 1.3; fill = check.value / max; zone = [check.goal * 0.9 / max, check.goal * 1.1 / max]; tick = check.goal / max;
    const diff = check.value - check.goal;
    foot = `${diff >= 0 ? "Dài hơn mục tiêu" : "Ngắn hơn mục tiêu"} ${num(Math.abs(diff))} giây (vùng xanh là khoảng ±10% quanh mục tiêu)`;
  } else if (check.key === "avg") {
    max = Math.max(check.goal * 2, check.value * 1.2); fill = check.value / max; zone = [(check.goal - 0.5) / max, (check.goal + 0.5) / max]; tick = check.goal / max;
    foot = `Trung bình mỗi cú máy ${num(check.value)} giây (vùng xanh là khoảng ±0.5 giây quanh mục tiêu)`;
  } else if (check.key === "close") {
    fill = check.value; zone = [check.goal, 1]; tick = check.goal;
    foot = `${C.E.metrics.closeCount || 0} / ${C.shots.length} cú máy; ${C.E.metrics.unsized} cú máy chưa ghi cỡ cảnh`;
  } else {
    fill = check.value; zone = [0, check.goal]; tick = check.goal;
    foot = "Tính theo lượng lời được đọc thành tiếng; [OS] Lời thoại ngoài hình không tính vào lời dẫn";
  }
  const clamp = (x) => Math.max(0, Math.min(100, x * 100));
  return `<div class="card gauge" data-gauge="${check.key}" ${check.ok == null ? "" : ` data-ok="${check.ok ? 1 : 0}"`}><div class="k"><span>${check.label}</span>${check.ok == null ? gap(check.value, check.goal) : statusMark(check.ok)}</div>
    <div class="v">${value}<small>${share ? "" : "giây · "}${check.rule} ${goal}</small></div>
    <div class="bullet" role="img" aria-label="${esc(`${check.label} ${value}, ${check.rule} ${goal}`)}"><span class="zone" data-css="left:${clamp(zone[0])}%;width:${clamp(zone[1]) - clamp(zone[0])}%"></span><span class="fill" data-css="width:${clamp(fill)}%"></span><span class="tick" data-css="left:${clamp(tick)}%"></span></div>
    <div class="foot">${esc(foot)}</div></div>`;
}

/* ================================================================ script */

function viewScript(row, E, arg) {
  if (!row.has.script) return missingView(row, "script");
  if (!E.script) return rawFallback(E, E.docs["Kịch bản.md"], "Kịch bản");
  const C = context(E);
  const speakers = {};
  for (const block of C.scenes.flatMap((scene) => scene.blocks)) if (block.k === "line") speakers[block.who] = (speakers[block.who] || 0) + 1;
  const most = Math.max(1, ...Object.values(speakers));
  const shotsIn = (id) => C.shots.filter((shot) => shot.scene === id);
  const mark = (text) => {
    const shot = lineShot(C.lines, text);
    return shot ? `<a class="shotref" href="#/${esc(row.id)}/board/${esc(shot)}" title="Trong cú máy ${esc(sceneShort(shot))}">${icon("film")}${esc(sceneShort(shot))}</a>` : "";
  };
  const block = (b) => {
    if (b.k === "action") return `<p class="blk action">${esc(b.text)}</p>`;
    if (b.k === "line") return `<div class="dlg ${b.tag === "VO" ? "vo" : ""}" data-line="${esc(b.text)}"><div class="who">${esc(b.who)}${b.tag ? `<span class="tag ${b.tag.toLowerCase()}">${b.tag === "VO" ? "Lời dẫn (VO)" : "Ngoài hình (OS)"}</span>` : ""}${mark(b.text)}</div>${b.paren ? `<div class="paren"> (${esc(b.paren)})</div>` : ""}<div class="said">${esc(b.text)}</div></div>`;
    if (b.tag === "Chữ trên hình") return `<div class="onscreen" data-line="${esc(b.text)}"><span class="lab">Chữ trên hình · Chèn ở hậu kỳ</span>${esc(b.text)}${mark(b.text)}</div>`;
    return `<div class="sfx" data-line="${esc(b.text)}"><span class="tag">${esc(b.tag === "SFX" ? "Hiệu ứng âm thanh" : b.tag)}</span><span>${esc(b.text)}</span></div>`;
  };
  const sceneFindings = C.findings.filter((finding) => finding.targets.some((id) => /SC\d+$/.test(id)));
  return `<div class="wrap" data-view="script">${problemNotices(E)}<div class="script">
    <aside class="rail left"><div><h4>Cảnh</h4>${C.scenes.map((scene) => { const shots = shotsIn(scene.id);
      return `<a class="scene-link" href="#/${esc(row.id)}/script/${esc(scene.id)}" ${arg === scene.id ? 'aria-current="true"' : ""}><div class="id">${esc(sceneShort(scene.id))}</div><div class="pl">${esc(scene.place)}</div><div class="m">${esc(scene.space)} · ${esc(scene.time)}${shots.length ? ` · ${shots.length} cú máy · ${num(shots.reduce((sum, shot) => sum + shot.sec, 0))} giây` : ""}</div></a>`; }).join("")}</div>
      <div class="card legend-list"><div><span class="tag vo">Lời dẫn (VO)</span>Độc thoại nội tâm hoặc lời dẫn</div><div><span class="tag os">Ngoài hình (OS)</span>Lời thoại ngoài hình</div><div><span class="tag plain">Hiệu ứng âm thanh</span>[SFX]</div><div><span class="stxt">Chữ trên hình</span>Chữ chèn ở hậu kỳ</div><div><span class="shotref">${icon("film")}005</span>Cú máy chứa câu thoại (theo phụ đề trong danh sách dựng))</div></div>
    </aside>
    <article class="page" aria-label="Kịch bản">
      <div class="page-bar"><span class="mono">Kịch bản.md</span><span>· Trình bày theo định dạng kịch bản</span><span class="actions">${editButton(E.docs["Kịch bản.md"], "", "Sửa bản gốc", "btn sm")}</span></div>
      <h1>${esc(E.script.title || row.title || row.id)}</h1>
      ${C.scenes.map((scene) => `<div class="slug" id="${esc(scene.id)}"><span class="id">${esc(sceneShort(scene.id))}</span><span class="pl">${esc(scene.space)} · ${esc(scene.place)} · ${esc(scene.time)}</span>${shotsIn(scene.id).length ? `<a class="go btn sm ghost" href="#/${esc(row.id)}/board?scene=${esc(scene.id)}">${shotsIn(scene.id).length} cú máy ${icon("right")}</a>` : ""}</div>${scene.blocks.map(block).join("")}`).join("")}
    </article>
    <aside class="rail right">
      <div><h4>Lời thoại</h4><div class="card speakers">${Object.entries(speakers).sort((a, b) => b[1] - a[1]).map(([who, n]) => `<div class="spk"><span>${esc(who)}</span><span class="bar"><i data-css="width:${(n / most) * 100}%"></i></span><span class="c">${n}</span></div>`).join("") || '<span class="muted small">Chưa có lời thoại</span>'}</div></div>
      ${C.profile?.vo_share_max != null && E.metrics.vo != null ? `<div><h4>Tỷ lệ lời dẫn</h4>${gauge(rhythmChecks(E.metrics, C.profile, null).find((check) => check.key === "vo"), C)}</div>` : ""}
      ${sceneFindings.length ? `<div><h4>Nhận xét về kịch bản</h4>${sceneFindings.map((finding) => `<a class="card rail-card" href="#/${esc(row.id)}/review/${esc(finding.id)}"><span class="tag ${finding.sev}">${SEVERITY_LABEL[finding.sev]}</span><div class="t">${esc(finding.title)}</div></a>`).join("")}</div>` : ""}
    </aside></div></div>`;
}

/* ================================================================ storyboard */

function stripHTML(C, row, selected, keep) {
  let cursor = 0;
  const bars = C.shots.map((shot) => {
    const rung = SCALE_RUNG[shot.scale];
    const on = !keep || keep(shot);
    const tip = `${shot.title} · ${num(shot.sec)}s · ${shot.scale || "Chưa ghi cỡ cảnh"}`;
    cursor += shot.sec;
    return `<button class="sb ${rung ? `s${rung}` : "unsized"} ${selected === shot.id ? "sel" : ""} ${on ? "" : "dim"}" type="button" data-css="flex-grow:${Math.max(0.2, shot.sec)}" data-shot="${esc(shot.id)}" data-tip-b="${esc(shot.n)}" data-tip="${esc(tip)}" aria-label="${esc(`${shot.n} ${tip}`)}">${shot.close ? '<span class="cl"></span>' : ""}${esc(String(Number(shot.n) || shot.n))}</button>`;
  }).join("");
  const total = C.total || 1;
  const scenes = [];
  let acc = 0;
  let last = null;
  for (const shot of C.shots) { if (shot.scene !== last) { scenes.push([shot.scene, acc]); last = shot.scene; } acc += shot.sec; }
  const ticks = [];
  const step = total > 120 ? 20 : 10;
  for (let x = 0; x <= total + 0.001; x += step) ticks.push(`<span data-css="left:${(x / total) * 100}%">${x}s</span>`);
  const goal = C.target;
  return `<div class="strip"><div class="strip-scenes">${scenes.map(([id, x], i) => `<span data-css="left:${(x / total) * 100}%;width:${(((scenes[i + 1]?.[1] ?? total) - x) / total) * 100}%">${esc(sceneShort(id) || "Chưa viết cảnh")}<em> ${esc(placeOf(C, id))}</em></span>`).join("")}</div>
    <div class="strip-bars">${bars}</div>
    ${goal && goal <= total ? `<div class="strip-target" data-css="left:${(goal / total) * 100}%"><b>Mục tiêu ${goal}s</b></div>` : ""}
    <div class="strip-axis">${ticks.join("")}</div></div>
    <div class="legend">${[["Viễn cảnh/Toàn cảnh", 1], ["Trung cảnh", 2], ["Trung cận", 3], ["Cận cảnh", 4], ["Cận đặc tả/Chi tiết", 5], ["Đặc tả", 6]].map(([label, rung]) => `<span><i class="s${rung}"></i>${label}</span>`).join("")}<span><i class="hatch"></i>Chưa ghi cỡ cảnh</span><span><span class="cl-key"></span>Các vạch phía trên = Nhóm cận cảnh</span></div>`;
}

function soundFlags(C, shot) {
  const cut = C.cuts.find((item) => item.shot === shot.id || (Array.isArray(item.group_shots) && item.group_shots.includes(shot.id)));
  const flags = [];
  if (cut?.subs.length || /Lời thoại|Đối thoại|một câu|VO|OS/.test(shot.sound)) flags.push(`<span class="flag" title="Có lời thoại">${icon("voice")}Lời thoại</span>`);
  if ((shot.screenText && !/^Không/.test(shot.screenText)) || cut?.texts.length) flags.push(`<span class="flag" title="Có chữ trên hình">${icon("text")}Chữ trên hình</span>`);
  if (cut?.sfx.length) flags.push(`<span class="flag" title="Có hiệu ứng âm thanh">${icon("sfx")}Hiệu ứng âm thanh</span>`);
  return flags.join("");
}

/** Bố trí cảnh: the staging a scene's shots inherit, shown as written. */
function blockingRows(block) {
  return `<dl class="blocking-dl">${block.rows.map(([key, value]) => `<dt>${esc(key)}</dt><dd>${esc(value)}</dd>`).join("")}</dl>`;
}

function blockingHTML(blocks) {
  if (!blocks.length) return "";
  return `<div class="blocking" id="boardBlocking">${blocks.map((block) => `<section class="card blocking-card" data-scene="${esc(block.scene)}"><h3>Bố trí cảnh · ${esc(sceneShort(block.scene))}${block.place ? ` ${esc(block.place)}` : ""}</h3>${blockingRows(block)}</section>`).join("")}</div>`;
}

function viewBoard(row, E, arg, q) {
  if (!row.has.board) return missingView(row, "board");
  if (!E.board) return rawFallback(E, E.docs["Phân cảnh.md"], "Phân cảnh");
  const C = context(E);
  const sceneFilter = q.get("scene") || null;
  const entityFilter = q.get("entity") || null;
  const parsedEntity = parseSettingKey(entityFilter);
  const keep = (shot) => (!sceneFilter || shot.scene === sceneFilter) && (!entityFilter || shot.basis.some((entry) => entry.name === parsedEntity.name && (!parsedEntity.cat || entry.cat === parsedEntity.cat)));
  const list = C.shots.filter(keep);
  const note = sceneFilter ? `Cảnh ${sceneShort(sceneFilter)}` : entityFilter ? `Xuất hiện“${parsedEntity.cat ? `${parsedEntity.cat} · ${parsedEntity.name}` : parsedEntity.name}”` : "";
  const M = E.metrics;
  const P = C.profile;
  const metric = (label, value, rule, ok) => `<div class="card gauge"><div class="k"><span>${label}</span>${ok === null ? "" : statusMark(ok, ["Đạt", "Lưu ý"])}</div><div class="v">${value}</div><div class="rule">${esc(rule)}</div></div>`;
  const qs = location.hash.includes("?") ? `?${location.hash.split("?")[1]}` : "";
  const cards = list.map((shot) => { const found = findingsFor(C, shot.id);
    return `<article class="card shot ${arg === shot.id ? "sel" : ""}" data-shot="${esc(shot.id)}" id="c-${esc(shot.id)}" tabindex="0" aria-label="${esc(`${shot.n} ${shot.title}`)}">
      ${thumb(C, shot)}
      <div><div class="hd"><span class="no">${esc(shot.n)}</span><span class="tt">${esc(shot.title)}</span></div>
        <div class="pills"><span class="pill">${esc(shot.scale || "Chưa ghi cỡ cảnh")}</span>${shot.moveKind ? `<span class="pill">${esc(shot.moveKind)}</span>` : ""}<span class="pill">${esc(num(shot.sec))} giây</span></div>
        <div class="chain"><div><b>Bắt đầu</b><span>${esc(shot.start)}</span></div><div><b>Chuyển động</b><span>${esc(shot.action)}</span></div><div><b>Cuối</b><span>${esc(shot.end)}</span></div></div>
        <div class="sndrow">${soundFlags(C, shot)}</div></div>
      ${found.length ? `<span class="rev"><span class="revdot ${found[0].sev === "must" ? "" : found[0].sev}">${icon("alert")}${found.length}</span></span>` : ""}
    </article>`; }).join("");
  const rows = list.map((shot) => `<tr data-shot="${esc(shot.id)}" class="${arg === shot.id ? "sel" : ""}"><td><div class="mini">${C.frame(shot) ? `<img src="${esc(mediaUrl(C.frame(shot)))}" alt="">` : placeholderSVG(shot)}</div></td><td class="mono">${esc(shot.n)}</td><td><b>${esc(shot.title)}</b></td><td class="mono">${esc(num(shot.sec))}s</td><td>${esc(shot.scale || "—")}</td><td class="hide-m">${esc(shot.moveKind)}</td><td class="hide-m"><div class="clamp2">${esc(shot.start)} → ${esc(shot.end)}</div></td><td class="hide-m">${soundFlags(C, shot)}</td></tr>`).join("");
  return `<div class="wrap" data-view="board">
  <div class="head"><div><h2>Phân cảnh</h2><div class="sub">${C.shots.length} cú máy · ${num(C.total)} giây${C.scenes.length ? ` · ${C.scenes.length} cảnh` : ""}</div></div>
    <div class="actions"><div class="seg" role="group" aria-label="Bố cục"><button type="button" data-layout="cards" aria-pressed="${S.layout === "cards"}">${icon("grid")} Thẻ</button><button type="button" data-layout="list" aria-pressed="${S.layout === "list"}">${icon("list")} Danh sách</button></div>
    ${editButton(E.docs["Phân cảnh.md"])}</div></div>
  ${problemNotices(E)}
  ${E.board.note ? `<p class="muted small" id="boardNote">${esc(E.board.note)}</p>` : ""}
  ${blockingHTML((E.board.blocking || []).filter((block) => !sceneFilter || block.scene === sceneFilter))}
  <div class="metrics" id="boardMetrics">
    ${metric("Tổng thời lượng", `${num(C.total)}<small> giây</small>`, C.target != null ? `Mục tiêu ${C.target} giây · ${gapText(C.total, C.target)}` : "Chưa đặt mục tiêu thời lượng tập", null)}
    ${metric("Thời lượng trung bình mỗi cú máy", M.avg != null ? `${num(M.avg)}<small> giây</small>` : "—", P?.target_avg_shot_seconds != null && M.avg != null ? `Mục tiêu ${num(P.target_avg_shot_seconds)} giây · ${gapText(M.avg, P.target_avg_shot_seconds)}` : "Chưa đặt mục tiêu nhịp phim", null)}
    ${metric("Nhóm cận cảnh", M.close != null ? pct(M.close) : "—", P?.close_shot_share_min != null ? `tối thiểu ${pct(P.close_shot_share_min)}` : "Chưa đặt mục tiêu nhịp phim", P?.close_shot_share_min != null && M.close != null ? M.close >= P.close_shot_share_min : null)}
    ${metric("chưa ghi cỡ cảnh", `${M.unsized}<small> cú máy</small>`, "chưa tính vào tỷ lệ cận cảnh", M.unsized === 0)}
  </div>
  <section class="card strip-card"><div class="strip-head"><h3>Thanh nhịp</h3><span class="muted small">Độ rộng = thời lượng, màu sắc = cỡ cảnh. Chọn một ô để xem cú máy</span></div>${stripHTML(C, row, arg, sceneFilter || entityFilter ? keep : null)}</section>
  <div class="board-tools"><div class="pills">${[null, ...C.scenes.map((scene) => scene.id)].map((id) => `<a class="pill ${sceneFilter === id && !entityFilter ? "on" : ""}" href="#/${esc(row.id)}/board${id ? `?scene=${esc(id)}` : ""}">${id ? `${esc(sceneShort(id))} ${esc(placeOf(C, id))}` : "Tất cả"}</a>`).join("")}</div>
    ${note ? `<span class="filter-note">Lọc: ${esc(note)} · ${list.length} cú máy <a class="pill" href="#/${esc(row.id)}/board">${icon("close")}Xóa bộ lọc</a></span>` : ""}</div>
  ${list.length ? (S.layout === "cards" ? `<div class="shots">${cards}</div>` : `<div class="card table-card"><table class="shot-table"><thead><tr><th></th><th>#</th><th>Tiêu đề</th><th>Thời lượng</th><th>Cỡ cảnh</th><th class="hide-m">Chuyển động máy</th><th class="hide-m">Điểm đầu → Điểm cuối</th><th class="hide-m">Âm thanh</th></tr></thead><tbody>${rows}</tbody></table></div>`) : '<div class="empty"><p>Không có cú máy phù hợp.</p></div>'}
  <span hidden data-query="${esc(qs)}"></span>
  </div>`;
}

function renderInspector(row, E, id) {
  const host = $("#inspector");
  const C = E ? context(E) : null;
  const shot = C?.shot[id];
  if (!shot) {
    host.hidden = true;
    host.innerHTML = "";
    $("#scrim").hidden = true;
    document.body.classList.remove("with-inspector");
    return;
  }
  const index = C.shots.indexOf(shot);
  const prompt = C.promptByShot[shot.id];
  const found = findingsFor(C, shot.id);
  const clip = C.clipByShot[shot.id];
  const frame = C.frame(shot);
  const startAt = C.shots.slice(0, index).reduce((sum, item) => sum + item.sec, 0);
  const cut = C.cuts.find((item) => item.shot === shot.id || (Array.isArray(item.group_shots) && item.group_shots.includes(shot.id)));
  const qs = location.hash.includes("?") ? `?${location.hash.split("?")[1]}` : "";
  const startSlot = shot.refs.find((slot) => slot.kind === "REF" && slot.use === "Khung hình đầu");
  let refClass = shot.refState;
  let refLabel = shot.refLabel;
  if (startSlot && !frame) { refClass = "missing"; refLabel = "Có ghi khung đầu nhưng không tìm thấy ảnh trong dự án"; }
  else if (frame) { refClass = "bound"; refLabel = "Đã gắn khung đầu"; }
  host.hidden = false;
  document.body.classList.add("with-inspector");
  $("#scrim").hidden = !(typeof matchMedia === "function" && matchMedia("(max-width: 760px)").matches);
  host.innerHTML = `<div class="ins-head"><button class="icon-btn" type="button" data-act="close-ins" aria-label="Đóng">${icon("close")}</button><div><div class="id">${esc(shot.id)}</div><div class="t">${esc(shot.title)}</div></div>
    <div class="nav"><button class="icon-btn" type="button" data-shot-nav="${esc(C.shots[index - 1]?.id || "")}" ${index ? "" : "disabled"} aria-label="Cú máy trước">${icon("left")}</button><button class="icon-btn" type="button" data-shot-nav="${esc(C.shots[index + 1]?.id || "")}" ${index < C.shots.length - 1 ? "" : "disabled"} aria-label="Cú máy sau">${icon("right")}</button></div></div>
  <div class="ins-body">
    ${found.map((finding) => `<a class="refstate ${finding.sev === "must" ? "must" : "pending"}" href="#/${esc(row.id)}/review/${esc(finding.id)}"><span class="tag ${finding.sev}">${SEVERITY_LABEL[finding.sev]}</span><span><b>${esc(finding.title)}</b><br><span class="muted">${esc(finding.fix)}</span></span></a>`).join("")}
    <div class="ins-media">
      <div>${clip?.cut.still ? `<div class="thumb"><img src="${esc(mediaUrl(clip.path))}" alt="${esc(shot.title)} Khung hình chính"></div>` : clip ? `<div class="thumb"><video src="${esc(mediaUrl(clip.path))}#t=${num(clip.cut.in)},${num(clip.cut.out)}" ${frame ? `poster="${esc(mediaUrl(frame))}"` : ""} controls playsinline preload="metadata"></video></div>` : thumb(C, shot, false)}
        <div class="muted small">${clip ? `${clip.cut.still ? `Ảnh tĩnh · ${esc(moveLabel(clip.cut))}` : "Tư liệu"} · Danh sách dựng ${esc(clip.cut.id)}` : frame ? "Khung hình đầu · Chưa có tư liệu" : "Chưa gắn khung đầu · Chưa có tư liệu"}</div></div>
      <div class="facts">
        <div class="fact"><div class="k">Thời lượng</div><div class="v">${esc(num(shot.sec))} giây · Số ${fmt(startAt)} Bắt đầu</div></div>
        <div class="fact"><div class="k">Cảnh</div><div class="v">${shot.scene ? `<a href="#/${esc(row.id)}/script/${esc(shot.scene)}">${esc(sceneShort(shot.scene))} ${esc(placeOf(C, shot.scene))}</a>` : "—"}</div></div>
        <div class="fact"><div class="k">Cỡ cảnh / Vị trí máy</div><div class="v">${esc(shot.framing || "—")}</div></div>
        <div class="fact"><div class="k">Chuyển động máy</div><div class="v">${esc(shot.move || "—")}</div></div>
      </div>
    </div>
    ${shot.purpose ? `<div class="ins-sec"><h4>Mục đích</h4><p class="purpose">${esc(shot.purpose)}</p></div>` : ""}
    ${(() => { const block = (E.board?.blocking || []).find((item) => item.scene === shot.scene); return block ? `<div class="ins-sec" id="insBlocking"><h4>Bố trí cảnh</h4>${blockingRows(block)}</div>` : ""; })()}
    <div class="ins-sec"><h4>Hành động</h4><div class="timeline3"><div><b>Điểm đầu</b>${esc(shot.start || "—")}</div><div class="mid"><b>Hành động trong cú máy</b>${esc(shot.action || "—")}</div><div><b>Điểm cuối</b>${esc(shot.end || "—")}</div></div></div>
    <div class="ins-sec"><h4>Âm thanh</h4><p>${esc(shot.sound || "—")}</p>${cut?.subs.length ? `<div>${cut.subs.map((sub) => `<span class="subline">“${esc(sub.text)}”</span>`).join("")}</div>` : ""}</div>
    ${shot.screenText || cut?.texts.length ? `<div class="ins-sec"><h4>Chữ trên hình</h4>${shot.screenText ? `<p>${esc(shot.screenText)}</p>` : ""}${(cut?.texts || []).map((text) => `<div><span class="stxt">${esc(text.style)}｜${esc(text.items.join("｜"))}</span></div>`).join("")}</div>` : ""}
    <div class="ins-sec"><h4>Trong khung hình</h4><div class="pills">${shot.basis.map((entry) => `<a class="pill" href="#/${esc(row.id)}/settings/${encodeURIComponent(settingKey(entry.cat, entry.name))}" title="${esc(`Chi phối: ${entry.ctl}`)}">${icon(entry.cat === "Nhân vật" || entry.cat === "Tạo hình" ? "person" : entry.cat === "Bối cảnh" ? "place" : "prop")}${esc(entry.name)}</a>`).join("") || '<span class="muted">Không</span>'}</div></div>
    <div class="ins-sec"><h4>Ảnh tham chiếu</h4><div class="refstate ${refClass}">${icon(refClass === "bound" ? "check" : refClass === "pending" || refClass === "missing" ? "alert" : "text")}<div><b>${esc(refLabel)}</b>${shot.refs.map((slot) => `<div class="slot">${slot.order}. ${esc(slot.name)}${slot.use ? ` · ${esc(slot.use)}` : ""} · <span class="mono">${esc(slot.path || slot.target)}</span></div>`).join("")}</div></div>
      ${shot.imgs.length ? `<div class="pills">${shot.imgs.map((img) => `<a class="pill id" href="#/${esc(row.id)}/prompts/image?id=${esc(img.id)}" title="${esc(`${img.name} · Chi phối: ${img.ctl}`)}">${esc(img.id)}</a>`).join("")}</div>` : ""}</div>
    ${shot.keyframe ? `<div class="ins-sec"><h4>Prompt khung đầu<span class="act">${copyButton(shot.keyframe, `kf-${shot.id}`)}</span></h4><div class="prompt clamp" data-act="expand">${esc(shot.keyframe)}</div></div>` : ""}
    ${shot.closing_keyframe ? `<div class="ins-sec"><h4>Prompt khung cuối<span class="act">${copyButton(shot.closing_keyframe, `ckf-${shot.id}`)}</span></h4><div class="prompt clamp" data-act="expand">${esc(shot.closing_keyframe)}</div></div>` : ""}
    ${prompt?.prompt ? `<div class="ins-sec"><h4>Prompt video${prompt.mode ? ` · ${esc(prompt.mode)}` : ""}<span class="act">${copyButton(prompt.prompt, prompt.id)}</span></h4><div class="prompt clamp" data-act="expand">${esc(prompt.prompt)}</div></div>` : ""}
    <div>${editButton(E.docs["Phân cảnh.md"], shot.id, "Sửa cú máy trong Phân cảnh.md")}</div>
  </div>`;
  host.dataset.back = `#/${row.id}/board${qs}`;
}

/* ================================================================ settings */

const SETTING_CATEGORIES = new Set(["Nhân vật", "Tạo hình", "Bối cảnh", "Đạo cụ"]);

function settingKey(cat, name) {
  return cat ? `${cat}·${name}` : String(name ?? "");
}

function parseSettingKey(raw) {
  if (!raw) return { cat: null, name: "" };
  const sep = raw.indexOf("·");
  if (sep > 0) {
    const cat = raw.slice(0, sep);
    if (SETTING_CATEGORIES.has(cat)) return { cat, name: raw.slice(sep + 1) };
  }
  return { cat: null, name: raw };
}

function presence(C, item) {
  return C.shots
    .filter((shot) => shot.basis.some((entry) => entry.cat === item.cat && entry.name === item.name))
    .map((shot) => shot.id);
}

function entryLocks(item) {
  if (Array.isArray(item?.locks)) return item.locks.filter(Boolean);
  return item?.lock ? [item.lock] : [];
}

function viewSettings(row, E) {
  if (!row.has.settings) return missingView(row, "settings");
  if (!E.settings) return rawFallback(E, E.docs["Thiết kế hình ảnh.md"], "Thiết kế hình ảnh");
  const C = context(E);
  const settings = E.settings;
  const card = (item) => {
    const seen = new Set(presence(C, item));
    const itemLocks = entryLocks(item);
    const locked = new Set(itemLocks.flatMap((lock) => lock.shots || []));
    const anchor = item.fields["Đặc điểm ngoại hình"];
    const rest = Object.entries(item.fields).filter(([key]) => key !== "Đặc điểm ngoại hình");
    const key = settingKey(item.cat, item.name);
    return `<article class="card asset" id="a-${esc(key)}" data-entry="${esc(item.name)}" data-cat="${esc(item.cat)}">
      <div class="asset-h"><span class="tile">${item.cat === "Nhân vật" ? esc(item.name[0]) : icon(item.cat === "Bối cảnh" ? "place" : item.cat === "Tạo hình" ? "person" : "prop")}</span><div><div class="nm">${esc(item.name)}</div><div class="cat">${esc(item.cat)}${item.designators.length ? ` · Tên dùng trong prompt <span class="mono">${esc(item.designators.join(", "))}</span>` : ""}</div></div></div>
      ${item.overlay ? '<span class="overlay-note">Chỉ chèn ở hậu kỳ. Không đưa vào ảnh tạo sinh</span>' : ""}
      ${item.desc.map((line) => `<p class="desc">${esc(line)}</p>`).join("")}
      ${anchor ? `<div class="anchor"><b>Đặc điểm ngoại hình</b>${esc(anchor)}</div>` : ""}
      ${rest.map(([k, value]) => `<div class="field"><span class="muted">${esc(k)}: </span>${esc(value)}</div>`).join("")}
      ${itemLocks.map((lock) => `<div class="lock"><div class="ln">${icon("lock")}Khóa liên tục “${esc(lock.name)}”</div><span class="surface">${esc(lock.surface)}</span><div class="muted small">${lockReach(C, lock)} · Giữ nguyên cụm từ này trong prompt ảnh thiết kế, khung đầu và video khi ảnh tham chiếu chưa cố định ngoại hình</div></div>`).join("")}
      ${C.shots.length ? `<div class="presence"><div class="pk"><span>Xuất hiện trong ${seen.size} cú máy</span>${seen.size ? `<a href="#/${esc(row.id)}/board?entity=${encodeURIComponent(key)}">Lọc trong phân cảnh ${icon("right")}</a>` : ""}</div>
        <div class="pstrip" aria-hidden="true">${C.shots.map((shot) => `<i data-css="flex-grow:${Math.max(0.2, shot.sec)}" class="${seen.has(shot.id) ? (locked.has(shot.id) || locked.has("Toàn tập") ? "lk" : "on") : ""}" title="${esc(shot.n)}"></i>`).join("")}</div></div>` : ""}
    </article>`;
  };
  return `<div class="wrap" data-view="settings">
    <div class="head"><div><h2>Thiết kế hình ảnh</h2><div class="sub">${esc(settings.form)}</div></div><div class="actions">${editButton(E.docs["Thiết kế hình ảnh.md"])}</div></div>
    ${problemNotices(E)}
    ${settings.era.period || settings.era.facets.length ? `<section class="card era"><div class="era-l"><div class="eyebrow">Bối cảnh thời đại</div><div class="p">${esc(settings.era.period)}</div><div class="f">Quy ước thời kỳ cho trang phục, nội thất và ánh sáng xuyên suốt tập</div></div>
      <div class="era-r">${settings.era.facets.map((facet) => `<div><div class="k">${esc(facet.k)}</div><div class="v">${esc(facet.v)}</div></div>`).join("")}</div></section>` : ""}
    ${["Nhân vật", "Tạo hình", "Bối cảnh", "Đạo cụ"].map((category) => { const items = settings.items.filter((item) => item.cat === category); if (!items.length) return "";
      return `<div class="section-t"><h3>${category}</h3><span class="n">${items.length}</span>${category === "Nhân vật" && C.shots.length ? '<span class="more">Mỗi ô là một cú máy, rộng theo thời lượng. Màu đỏ gạch = khóa liên tục có hiệu lực</span>' : ""}</div><div class="assets">${items.map(card).join("")}</div>`; }).join("")}
  </div>`;
}

/** How far a continuity lock reaches, in the words its scope was written in. */
function lockReach(C, lock) {
  if (lock.shots.includes("Toàn tập")) return `Khóa toàn tập ${C.shots.length} cú máy`;
  if (lock.scope === "Trong hình") return C.shots.length ? `Trong hình · Khóa ${lock.shots.length} cú máy` : "Trong hình · Có hiệu lực ở các cú máy liên quan sau khi lập phân cảnh";
  return `Khóa ${lock.shots.length} cú máy`;
}

/* ================================================================ prompts */

/** One copy unit per generation: a delivery group stands in for its members, in sequence. */
function videoCopyUnits(row, E) {
  const groups = E.videoGroups || [];
  const groupOf = new Map(groups.flatMap((group) => group.members.map((member) => [member, group])));
  const shortId = (id) => id.replace(/^MOTION-(EP\d+-)?/, "");
  const units = [];
  const placed = new Set();
  for (const prompt of E.videoPrompts || []) {
    const group = groupOf.get(prompt.id);
    if (group && placed.has(group.id)) continue;
    if (group) {
      placed.add(group.id);
      units.push({ key: group.id, id: group.id, title: group.title, meta: [`${num(group.sec)} giây · Nhiều cú máy ${group.members.length} cú máy`, `Thành viên ${group.members.map((member) => esc(shortId(member))).join(", ")}`], text: group.prompt });
      continue;
    }
    units.push({ key: prompt.id, id: prompt.id, title: prompt.title, meta: [`${num(prompt.sec)} giây${prompt.mode ? ` · ${esc(prompt.mode)}` : ""}`, prompt.shot ? `Phân cảnh <a href="#/${esc(row.id)}/board/${esc(prompt.shot)}">${esc(sceneShort(prompt.shot))}</a>` : ""], text: prompt.prompt });
  }
  return units;
}

function keyframeCopyUnits(shots) {
  const units = [];
  for (const shot of shots || []) {
    if (shot.keyframe) {
      units.push({ key: `kf-${shot.id}`, id: shot.id, title: shot.title, meta: [`${esc(shot.scale || "Chưa ghi cỡ cảnh")} · ${num(shot.sec)} giây`, "Khung đầu"], text: shot.keyframe });
    }
    if (shot.closing_keyframe) {
      units.push({ key: `ckf-${shot.id}`, id: `${shot.id}-closing`, title: shot.title, meta: [`${esc(shot.scale || "Chưa ghi cỡ cảnh")} · ${num(shot.sec)} giây`, "Khung cuối"], text: shot.closing_keyframe });
    }
  }
  return units;
}

function musicCopyUnits(E) {
  return (E.musicPrompts || []).map((music) => {
    const meta = [
      music.sec ? `${esc(num(music.sec))} giây` : "",
      music.range ? `Khoảng: ${esc(music.range)}` : "",
      music.use ? `Vai trò: ${esc(music.use)}` : "",
      music.mood ? `${music.instruments ? "Cảm xúc" : "Cảm xúc và nhạc cụ"}: ${esc(music.mood)}` : "",
      music.style ? `Phong cách: ${esc(music.style)}` : "",
      music.instruments ? `Nhạc cụ: ${esc(music.instruments)}` : "",
      music.tempo ? `Nhịp điệu: ${esc(music.tempo)}` : "",
      music.avoid ? `Loại trừ: ${esc(music.avoid)}` : "",
      music.notes ? `Ghi chú thêm: ${esc(music.notes)}` : "",
    ].filter(Boolean);
    return { key: music.id, id: music.id, title: music.title, meta, text: music.prompt };
  });
}

function renderPromptCard(item, open) {
  const hasText = Boolean(item.text);
  return `<article class="card pcard ${S.copied.has(item.key) ? "copied" : ""}" id="p-${esc(item.id)}" data-key="${esc(item.key)}" data-prompt-id="${esc(item.id)}">
    <div><div class="pid">${esc(item.id)}</div><div class="pt">${esc(item.title)}</div><div class="pm">${item.meta.filter(Boolean).map((line) => `<span>${line}</span>`).join("")}</div></div>
    ${hasText ? `<div class="ptext ${open === item.id ? "" : "clamp"}" data-act="expand">${esc(item.text)}</div>` : '<div class="ptext muted">Chưa có prompt để sao chép</div>'}
    <div class="pact">${hasText ? `${copyButton(item.text, item.key)}<span class="cc">${item.text.length} ký tự</span>` : ""}</div></article>`;
}

function viewPrompts(row, E, arg, q) {
  if (!row.has.imgp && !row.has.vidp && !row.has.board) return missingView(row, "prompts");
  const C = context(E);
  const sets = {
    video: videoCopyUnits(row, E),
    keyframe: keyframeCopyUnits(C.shots),
    image: (E.imagePrompts || []).map((prompt) => ({ key: prompt.id, id: prompt.id, title: prompt.title, meta: [esc(prompt.use), `Được ${C.shots.filter((shot) => shot.imgs.some((img) => img.id === prompt.id)).length} cú máy tham chiếu`], text: prompt.prompt })),
  };
  const musicAll = musicCopyUnits(E);
  const tab = ["video", "keyframe", "image"].includes(arg) ? arg : (sets.video.length || musicAll.length) ? "video" : sets.keyframe.length ? "keyframe" : "image";
  const list = sets[tab].filter((item) => item.text);
  const musicUnits = tab === "video" ? musicAll : [];
  const copyable = [...list, ...musicUnits.filter((item) => item.text)];
  const done = copyable.filter((item) => S.copied.has(item.key)).length;
  const nextItem = copyable.find((item) => !S.copied.has(item.key));
  const nextLabel = nextItem ? nextItem.id.replace(/^(MOTION|SHOT|IMG|GROUP)-(EP\d+-)?/, "").replace(/^MUSIC-(EP\d+-)?/, "Nhạc nền ") : "";
  const open = q.get("id");
  const docFor = { video: E.docs["Prompt video.md"], keyframe: E.docs["Phân cảnh.md"], image: E.docs["Prompt ảnh.md"] }[tab];
  const unreadable = { video: row.has.vidp && !E.videoPrompts && !musicAll.length, image: row.has.imgp && !E.imagePrompts, keyframe: row.has.board && !E.board }[tab];
  const videoTabLabel = musicAll.length ? `Video ${sets.video.length} · Nhạc nền ${musicAll.length}` : `Video ${sets.video.length}`;
  const hasItems = list.length > 0 || musicUnits.length > 0;
  return `<div class="wrap" data-view="prompts">
    <div class="head"><div><h2>Prompt</h2><div class="sub">Sao chép cả đoạn vào công cụ tạo nội dung. Mỗi prompt dùng cho một lượt tạo</div></div>
      <div class="actions"><div class="seg" role="tablist">${[["video", videoTabLabel], ["keyframe", `Khung hình chính ${sets.keyframe.length}`], ["image", `Hình ảnh tĩnh ${sets.image.length}`]].map(([key, label]) => `<a role="tab" href="#/${esc(row.id)}/prompts/${key}" ${tab === key ? 'aria-current="page"' : ""}>${label}</a>`).join("")}</div>${editButton(docFor)}</div></div>
    ${problemNotices(E)}
    ${unreadable ? `<div data-raw="${esc(docFor)}"><div class="loading">Đang đọc bản gốc…</div></div>` : hasItems ? `${copyable.length ? `<div class="card copybar"><b>Sao chép lần lượt</b><span class="bar"><i data-css="width:${(done / copyable.length) * 100}%"></i></span><span class="muted" id="copyProgress">${done} / ${copyable.length}</span>
      ${nextItem ? `<button class="btn sm primary" type="button" data-copy="${esc(nextItem.text)}" data-key="${esc(nextItem.key)}" data-next="1">${icon("copy")}Sao chép mục kế tiếp · <span class="mono">${esc(nextLabel)}</span></button>` : `<span class="status ok">${icon("check")}Đã sao chép tất cả</span>`}
      <button class="btn sm ghost" type="button" data-act="clear-copied" data-tab="${tab}">Xóa đánh dấu</button><span class="muted lbl-long">Dấu đã sao chép chỉ được lưu trong trình duyệt trên máy này</span></div>` : ""}
    ${list.length ? `<div class="plist">${list.map((item) => renderPromptCard(item, open)).join("")}</div>` : ""}
    ${musicUnits.length ? `<div class="section-t" id="musicPromptsSection"><h3>Nhạc nền phim</h3><span class="n">${musicUnits.length} mục</span></div><div class="plist" data-prompt-group="music">${musicUnits.map((item) => renderPromptCard(item, open)).join("")}</div>` : ""}`
      : `<div class="empty"><h3>Chưa có prompt trong nhóm này</h3><p>${tab === "keyframe" ? "Cú máy có prompt khung đầu hoặc khung cuối trong phân cảnh sẽ xuất hiện ở đây." : "Các prompt sẽ xuất hiện ở đây sau khi viết."}</p></div>`}
  </div>`;
}

/* ================================================================ film */

function highlight(text, keys) {
  const raw = String(text ?? "");
  const clean = [...new Set((keys || []).map((key) => String(key ?? "")).filter(Boolean))]
    .sort((a, b) => b.length - a.length);
  if (!clean.length) return esc(raw);
  const re = new RegExp(clean.map((key) => key.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|"), "g");
  let out = "";
  let last = 0;
  for (const match of raw.matchAll(re)) {
    out += esc(raw.slice(last, match.index)) + `<mark>${esc(match[0])}</mark>`;
    last = match.index + match[0].length;
  }
  return out + esc(raw.slice(last));
}

function viewFilm(row, E, arg, q) {
  if (!row.has.cut && !row.has.film) return missingView(row, "film");
  const C = context(E);
  const CL = E.cutlist;
  const clipsTab = arg === "clips";
  const header = `<div class="head"><div><h2>Dựng và xuất phim</h2><div class="sub">${CL ? `${C.cuts.length} đoạn · ${fmt(C.cutTotal)} · Theo thứ tự trong danh sách dựng` : "Đã có phim hoàn chỉnh, chưa có danh sách dựng"}</div></div>
      <div class="actions"><div class="seg"><a href="#/${esc(row.id)}/film" ${clipsTab ? "" : 'aria-current="page"'}>Phim hoàn chỉnh</a><a href="#/${esc(row.id)}/film/clips" ${clipsTab ? 'aria-current="page"' : ""}>Tư liệu theo cú máy</a></div>${editButton(E.docs["Danh sách dựng.md"], "", "Sửa danh sách dựng")}</div></div>`;
  if (row.has.cut && !CL) return `<div class="wrap" data-view="film">${header}${problemNotices(E)}<div data-raw="${esc(E.docs["Danh sách dựng.md"])}"><div class="loading">Đang đọc bản gốc…</div></div></div>`;
  if (clipsTab) return `<div class="wrap" data-view="film">${header}${problemNotices(E)}${clipsView(C, row)}</div>`;
  const total = C.cutTotal || 1;
  const X = (t) => `${(t / total) * 100}%`;
  const ticks = [];
  for (let t = 0; t <= total + 0.001; t += total > 90 ? 10 : 5) ticks.push(`<span data-css="left:${X(t)}">${t}</span>`);
  const kindOf = (text) => { for (const scene of C.scenes) for (const block of scene.blocks) if (block.k === "line" && squash(block.text) === squash(text)) return block.tag === "VO" ? "vo" : ""; return ""; };
  const timeline = CL ? `<div class="tl-inner" id="tl">
    <div class="tl-row"><span></span><div class="tl-ruler">${ticks.join("")}</div></div>
    <div class="tl-row"><span class="tl-lab">Hình ảnh</span><div class="tl-track">${C.cuts.map((cut, i) => `<button class="tl-cut ${i % 2 ? "b" : ""}${cut.still ? " still" : ""}" type="button" data-cut="${esc(cut.id)}" data-css="left:${X(cut.at)};width:calc(${X(cut.sec)} - 2px)" data-tip-b="${esc(cut.n)}" data-tip="${esc(`${cut.title} · ${num(cut.sec)}s${cut.still ? ` · Ảnh tĩnh ${moveLabel(cut)}` : ""}`)}">${esc(cut.n.slice(-2))}</button>`).join("")}</div></div>
    <div class="tl-row"><span class="tl-lab">Phụ đề</span><div class="tl-track">${C.cuts.flatMap((cut) => cut.subs.map((sub) => { const s = sub.s ?? 0; const e = sub.e ?? cut.sec; return `<span class="tl-sub ${kindOf(sub.text)}" data-css="left:${X(cut.at + s)};width:${X(Math.max(0.1, e - s))}" data-tip="${esc(sub.text)}">${esc(sub.text)}</span>`; })).join("")}</div></div>
    <div class="tl-row"><span class="tl-lab">Chữ trên hình</span><div class="tl-track">${C.cuts.flatMap((cut) => cut.texts.map((text) => `<span class="tl-txt" data-css="left:${X(cut.at + text.s)};width:${X(Math.max(0.1, text.e - text.s))}" data-tip-b="${esc(text.style)}" data-tip="${esc(text.items.join(" ｜ "))}">${esc(text.style)}</span>`)).join("")}</div></div>
    <div class="tl-row"><span class="tl-lab">Hiệu ứng âm thanh</span><div class="tl-track">${C.cuts.flatMap((cut) => cut.sfx.map((sfx) => { const name = sfx.path.split("/").at(-1); return `<span class="tl-sfx" data-css="left:${X(cut.at + sfx.s)}" data-tip="${esc(`${name} · ${num(sfx.gain)} dB`)}"></span><span class="sfx-l" data-css="left:calc(${X(cut.at + sfx.s)} + 10px)">${esc(name.replace(/\.\w+$/, ""))}</span>`; })).join("")}</div></div>
    ${C.cuts.some((cut) => cut.voices.length) ? `<div class="tl-row"><span class="tl-lab">Lồng tiếng</span><div class="tl-track">${C.cuts.flatMap((cut) => cut.voices.map((voice) => { const name = voice.path.split("/").at(-1); return `<span class="tl-sfx tl-voice" data-css="left:${X(cut.at + voice.s)}" data-tip="${esc(`${name}${voice.gain ? ` · ${num(voice.gain)} dB` : ""}`)}"></span><span class="sfx-l" data-css="left:calc(${X(cut.at + voice.s)} + 10px)">${esc(name.replace(/\.\w+$/, ""))}</span>`; })).join("")}</div></div>` : ""}
    <div class="tl-head" id="playhead" data-css="left:64px"></div><div class="tl-hit" id="tlhit" aria-label="Nhấn để chuyển đến đoạn này"></div></div>` : "";
  const rows = C.cuts.map((cut) => `<tr data-cut="${esc(cut.id)}" id="r-${esc(cut.id)}"><td class="mono">${esc(cut.n)}</td><td><b>${esc(cut.title)}</b><div class="muted small">${cut.still ? `<span class="pill">Ảnh tĩnh · ${esc(moveLabel(cut))}</span> ` : ""}${C.shot[cut.shot] ? `<a href="#/${esc(row.id)}/board/${esc(cut.shot)}">cú máy ${esc(sceneShort(cut.shot))}</a> · ` : ""}<span class="mono">${fmt(cut.at)}</span></div></td>
    <td class="mono hide-m">${cut.in.toFixed(2)}–${cut.out.toFixed(2)}</td><td class="mono">${esc(num(cut.sec))}s</td>
    <td>${cut.subs.map((sub) => `<span class="subline">${highlight(sub.text, sub.keys)}</span>`).join("") || '<span class="muted">—</span>'}${cut.texts.map((text) => `<div><span class="stxt">${esc(text.style)}｜${esc(text.items.join("｜"))}</span></div>`).join("")}</td>
    <td class="hide-m">${cut.bed?.path ? `<span class="pill id">Âm thanh môi trường · ${esc(cut.bed.path.split("/").at(-1))}</span>` : ""}${cut.voices.map((voice) => `<span class="pill id">${icon("voice")}${esc(voice.path.split("/").at(-1))}</span>`).join("")}${cut.sfx.map((sfx) => `<span class="pill id">${icon("sfx")}${esc(sfx.path.split("/").at(-1))}</span>`).join("")}</td></tr>`).join("");
  const film = E.media.film;
  const ask = CL ? `Hãy kết xuất tập ${row.id} theo Danh sách dựng.md.` : "";
  return `<div class="wrap" data-view="film">${header}${problemNotices(E)}<div class="film">
      <div class="player"><div class="frame">${film ? `<video id="film" src="${esc(mediaUrl(film))}" controls playsinline preload="metadata"></video>` : `<span class="ph-note">Chưa kết xuất phim. Hãy xác nhận kết xuất trong cuộc trò chuyện với trợ lý.</span>`}</div>
        ${CL ? `<div class="now"><span id="nowCut">${C.cuts[0] ? `CUT ${esc(C.cuts[0].n)} · ${esc(C.cuts[0].title)}` : ""}</span><span id="nowTime">0:00 / ${fmt(C.cutTotal)}</span></div>` : ""}
        <div class="muted small">Trình duyệt phát các tệp hiện có. Xác nhận kết xuất lại trong cuộc trò chuyện với trợ lý.</div>${film ? "" : askButton(ask, false, "Sao chép yêu cầu kết xuất")}</div>
      <div>
        ${CL ? `<div class="deliv">${[CL.target != null ? `Mục tiêu ${num(CL.target)} giây` : "", CL.frame ? `${S.series.format.aspect_ratio ? `${S.series.format.aspect_ratio} · ` : ""}${CL.frame.join("×")}${CL.fps ? ` · ${num(CL.fps)}fps` : ""}` : "", CL.lufs != null ? `Độ lớn âm thanh ${num(CL.lufs)} LUFS` : "", CL.burn ? "Phụ đề gắn vào hình" : "Không gắn phụ đề vào hình", CL.grain != null ? `Hạt phim ${num(CL.grain)}` : "", CL.shot_match ? "Khớp nối cảnh" : ""].filter(Boolean).map((item) => `<span class="pill">${esc(item)}</span>`).join("")}</div>
        <section class="card tl">${timeline}</section>
        <div class="card table-card"><table class="cuts"><thead><tr><th>Đoạn</th><th>Cú máy</th><th class="hide-m">Vào–Ra</th><th>Thời lượng</th><th>Phụ đề và chữ trên hình</th><th class="hide-m">Lồng tiếng và hiệu ứng</th></tr></thead><tbody>${rows}</tbody></table></div>
        ${CL.unused.length ? `<p class="muted small">Không sử dụng: ${esc(CL.unused.join("; "))}</p>` : ""}` : '<div class="empty"><p>Khi có danh sách dựng, phụ đề, chữ trên hình, lồng tiếng và hiệu ứng sẽ hiển thị theo từng đoạn.</p></div>'}
      </div></div></div>`;
}

function clipsView(C, row) {
  if (!C.shots.length) return '<div class="empty"><p>Khi có phân cảnh, mỗi ô sẽ hiển thị một cú máy.</p></div>';
  return `<p class="muted small">Tư liệu được lấy từ trường Nguồn trong danh sách dựng. Cú máy chưa có nguồn sẽ để trống.</p><div class="clips">${C.shots.map((shot) => { const clip = C.clipByShot[shot.id];
    return `<a class="cliptile" href="#/${esc(row.id)}/board/${esc(shot.id)}" data-shot-tile="${esc(shot.id)}" data-has-clip="${clip ? 1 : 0}">${clip ? `<div class="thumb">${clip.cut.still ? `<img src="${esc(mediaUrl(clip.path))}" alt="${esc(shot.title)} Khung hình chính" loading="lazy">` : `<video src="${esc(mediaUrl(clip.path))}#t=${num(clip.cut.in)}" preload="metadata" muted playsinline></video>`}<span class="sec">${esc(num(shot.sec))}s</span></div>` : `<div class="thumb">${placeholderSVG(shot)}<span class="sec">${esc(num(shot.sec))}s</span></div>`}<span class="m"><b>${esc(shot.n)}</b>${clip ? esc(shot.title) : "Chờ tạo"}</span></a>`; }).join("")}</div>`;
}

function bindFilm(C) {
  const video = $("#film");
  const tl = $("#tl");
  if (!tl) return;
  const hit = $("#tlhit");
  const head = $("#playhead");
  const total = C.cutTotal || 1;
  // The rendered film can differ from the declared total by a few frames; scale to what plays.
  const scale = () => (video && video.duration && Number.isFinite(video.duration) ? video.duration / total : 1);
  let last = null;
  const place = (t) => {
    head.style.left = `${64 + (Math.min(total, t) / total) * (tl.clientWidth - 64)}px`;
    const cut = C.cuts.find((item) => t >= item.at && t < item.at + item.sec) || C.cuts.at(-1);
    const now = $("#nowTime");
    if (now) now.textContent = `${fmt(t)} / ${fmt(total)}`;
    if (cut && cut.id !== last) {
      last = cut.id;
      const label = $("#nowCut");
      if (label) label.textContent = `CUT ${cut.n} · ${cut.title}`;
      $$(".cuts tr.on, .tl-cut.on").forEach((node) => node.classList.remove("on"));
      document.getElementById(`r-${cut.id}`)?.classList.add("on");
      $(`.tl-cut[data-cut="${CSS.escape(cut.id)}"]`)?.classList.add("on");
      if (video && !video.paused) document.getElementById(`r-${cut.id}`)?.scrollIntoView({ block: "nearest" });
    }
  };
  const sync = () => place(video ? video.currentTime / scale() : 0);
  const seek = (t) => { if (video) { video.currentTime = t * scale(); } place(t); };
  if (video) ["timeupdate", "seeked", "loadedmetadata"].forEach((name) => video.addEventListener(name, sync));
  hit.addEventListener("click", (event) => {
    const box = hit.getBoundingClientRect();
    if (!(box.width > 0)) return;
    const t = Math.max(0, Math.min(total, ((event.clientX - box.left) / box.width) * total));
    seek(t);
  });
  $$(".cuts tr[data-cut], .tl-cut").forEach((node) => node.addEventListener("click", (event) => {
    if (event.target.closest("a")) return;
    const cut = C.cuts.find((item) => item.id === node.dataset.cut);
    if (cut) seek(cut.at + 0.01);
  }));
  const focus = parseRoute(location.hash).q.get("cut");
  const wanted = C.cuts.find((item) => item.id === focus);
  if (wanted) { seek(wanted.at + 0.01); document.getElementById(`r-${wanted.id}`)?.scrollIntoView({ block: "center" }); }
  else sync();
}

/* ================================================================ review */

function viewReview(row, E, arg) {
  if (!row.has.review) return missingView(row, "review");
  const review = E.review;
  const hooks = review?.deleted_hooks || [];
  if (!review || (!review.findings.length && !hooks.length && !review.verdict)) {
    return `<div class="wrap" data-view="review"><div class="head"><div><h2>Nhận xét thẩm định</h2><div class="sub">Đang hiển thị bản gốc. Bạn có thể yêu cầu trợ lý chỉnh sửa</div></div><div class="actions">${editButton(E.docs.review)}</div></div>${problemNotices(E)}<div data-raw="${esc(E.docs.review)}"><div class="loading">Đang đọc bản gốc…</div></div></div>`;
  }
  const C = context(E);
  const counts = { must: 0, should: 0, could: 0 };
  review.findings.forEach((finding) => counts[finding.sev]++);
  if (arg && S.reviewFilter !== "all" && review.findings.some((finding) => finding.id === arg && finding.sev !== S.reviewFilter)) {
    S.reviewFilter = "all";
  }
  const list = review.findings.filter((finding) => S.reviewFilter === "all" || finding.sev === S.reviewFilter);
  const where = (id) => {
    if (id.startsWith("SHOT-")) return `<a class="pill id" href="#/${esc(row.id)}/board/${esc(id)}">${icon("film")}cú máy ${esc(sceneShort(id))} ${esc(C.shot[id]?.title || "")}</a>`;
    if (id.startsWith("CUT-")) return `<a class="pill id" href="#/${esc(row.id)}/film?cut=${esc(id)}">${icon("sfx")}Dựng phim ${esc(sceneShort(id))}</a>`;
    return `<a class="pill id" href="#/${esc(row.id)}/script/${esc(id)}">${icon("text")}Kịch bản ${esc(sceneShort(id))}</a>`;
  };
  const tone = review.verdictTone || (/Có thể tiếp tục/i.test(review.verdict) ? "ok" : /Cần bổ sung/i.test(review.verdict) ? "warn" : "bad");
  const hooksHtml = hooks.length ? `<article class="card finding should" id="f-deleted-hooks"><span class="stripe"></span><div class="fb">
    <div class="fh"><span class="tag should">Điểm nhấn cần giữ</span><span class="t">Điểm thu hút đã lược bỏ</span></div>
    <div>${hooks.map((hook) => `<p>${esc(hook)}</p>`).join("")}</div>
  </div></article>` : "";
  return `<div class="wrap" data-view="review">
    <div class="head"><div><h2>Nhận xét thẩm định</h2><div class="sub">Chế độ đọc. Gửi yêu cầu chỉnh sửa cho trợ lý</div></div><div class="actions">${editButton(E.docs.review)}</div></div>
    ${problemNotices(E)}
    <section class="card verdict"><span class="vv ${esc(tone)}">${icon(tone === "ok" ? "check" : "alert")}${esc(review.verdict || "Đã thẩm định")}</span><span class="vm">${review.independent ? "Thẩm định độc lập" : "Tự kiểm tra"}${review.scope ? ` · Phạm vi: ${esc(review.scope)}` : ""}</span>
      ${review.findings.length ? `<div class="seg">${[["all", `Tất cả ${review.findings.length}`], ["must", `Bắt buộc sửa ${counts.must}`], ["should", `Nên sửa ${counts.should}`], ["could", `Có thể cải thiện ${counts.could}`]].map(([key, label]) => `<button type="button" data-rf="${key}" aria-pressed="${S.reviewFilter === key}">${label}</button>`).join("")}</div>` : ""}</section>
    ${list.map((finding) => { const shots = finding.targets.filter((id) => C.shot[id]);
      return `<article class="card finding ${finding.sev}" id="f-${esc(finding.id)}"><span class="stripe"></span><div class="fb">
      <div class="fh"><span class="tag ${finding.sev}">${SEVERITY_LABEL[finding.sev]}</span><span class="t">${esc(finding.title)}</span><span class="rid">${esc(finding.id)}</span></div>
      <div class="fgrid"><span class="k">Vị trí</span><div class="pills">${finding.targets.map(where).join("") || esc(finding.where || "—")}</div>
        <span class="k">Điều quan sát được</span><div>${esc(finding.evidence || "—")}</div>
        <span class="k">Lý do cần sửa</span><div>${esc(finding.impact || "—")}</div>
        <span class="k">Thay đổi mong muốn</span><div class="fix">${esc(finding.fix || "—")}</div></div>
      <div class="ff"><button class="btn sm primary" type="button" data-copy="${esc(`Hãy chỉnh sửa ${row.id} theo nhận xét ${finding.id} (${finding.title}): ${finding.fix}`)}" data-copy-label="Đã sao chép. Dán vào cuộc trò chuyện với trợ lý">${icon("copy")}Sao chép yêu cầu sửa</button>
        ${shots.length ? `<span class="mini-thumbs">${shots.map((id) => `<a href="#/${esc(row.id)}/board/${esc(id)}" title="${esc(id)}">${thumb(C, C.shot[id], false)}</a>`).join("")}</span>` : ""}</div>
    </div></article>`; }).join("")}
    ${hooksHtml}
  </div>`;
}

/* ================================================================ files and editor */

function viewFiles() {
  const visible = (S.files || []).filter((file) => creatorSection(file.path, S.status?.ownership));
  const groups = new Map();
  for (const file of visible) {
    const key = episodeName(file.path) || "Toàn phim";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(file);
  }
  const order = [...groups.keys()].sort((a, b) => (a === "Toàn phim" ? -1 : b === "Toàn phim" ? 1 : a.localeCompare(b, "vi-VN", { numeric: true })));
  const rank = (file) => SECTION_ORDER.indexOf(creatorSection(file.path, S.status?.ownership));
  return `<div class="wrap" data-view="files"><div class="head"><div><h2>Tất cả tệp</h2><div class="sub">${visible.length} tệp · Danh sách chỉ gồm các tệp sáng tác</div></div></div>
    ${(S.tree?.warnings || []).length ? '<div class="notice">Chưa đọc được một số tệp. Các tệp còn lại vẫn được liệt kê.</div>' : ""}
    ${order.map((key) => `<div class="file-group"><h4>${esc(key)}</h4><div class="card files-list">${groups.get(key).sort((a, b) => rank(a) - rank(b) || fileLabel(a.path).localeCompare(fileLabel(b.path), "zh-Hans-CN")).map(fileRow).join("")}</div></div>`).join("") || '<div class="empty"><p>Dự án chưa có tệp sáng tác.</p></div>'}
  </div>`;
}

function viewFile(q) {
  const path = q.get("path") || "";
  const file = (S.files || []).find((item) => item.path === path);
  const back = episodeName(path) ? `#/${episodeName(path)}` : "#/files";
  return `<div class="wrap" data-view="file"><div class="head"><div><div class="eyebrow">${esc([episodeName(path) || "Toàn phim", CONTENT_META[creatorSection(path)]?.label].filter(Boolean).join(" · "))}</div><h2>${esc(fileLabel(path))}</h2><div class="sub mono">${esc(pathSegments(path).at(-1) || "")}</div></div>
    <div class="actions"><a class="btn ghost" href="${esc(back)}">${icon("left")}Quay lại</a>${file && creatorEditable(file) ? editButton(path) : ""}</div></div>
    <div data-raw="${esc(path)}" data-kind="${file?.type === "media" ? "media" : "text"}"><div class="loading">Đang đọc…</div></div></div>`;
}

async function fillRaw(sequence) {
  for (const host of $$("[data-raw]")) {
    const path = host.dataset.raw;
    if (!path) { host.innerHTML = '<p class="muted">Không tìm thấy tệp.</p>'; continue; }
    try {
      if (host.dataset.kind === "media") {
        const info = await api(`/api/media?${query({ project: S.project, path })}`);
        if (sequence !== S.renderSequence) return;
        const box = element("div", "media-view");
        const node = document.createElement(info.kind === "video" ? "video" : info.kind === "audio" ? "audio" : "img");
        node.src = info.contentUrl;
        if (info.kind === "image") node.alt = fileLabel(path);
        else { node.controls = true; node.preload = "metadata"; if (info.kind === "video") node.playsInline = true; }
        box.append(node, element("span", "muted small", formatBytes(info.size)));
        host.replaceChildren(box);
      } else {
        const data = await api(`/api/file?${query({ project: S.project, path })}`);
        if (sequence !== S.renderSequence) return;
        host.replaceChildren(renderDocument(path, data.content));
      }
    } catch (error) {
      if (sequence !== S.renderSequence) return;
      host.innerHTML = `<div class="notice danger">${icon("alert")}<span>${esc(friendlyFailure(error.message))}</span></div>`;
    }
  }
}

function viewEdit(q) {
  const path = q.get("path") || "";
  return `<div class="wrap" data-view="edit"><div class="editbar" id="editbar">${icon("edit")}<span>Đang chỉnh sửa <b class="mono">${esc(pathSegments(path).at(-1) || "")}</b>. Chỉ tệp Markdown này được cập nhật khi lưu.</span>
      <span class="actions"><span class="state" id="editState">Đang đọc…</span><a class="btn sm ghost" href="${esc(q.get("back") || viewForPath(path))}">Quay lại</a><button class="btn sm primary" type="button" id="saveButton" data-act="save" disabled>Lưu <kbd>⌘S</kbd></button></span></div>
    <div id="editNotice"></div>
    <label class="sr-only" for="editor">Bản gốc</label><textarea class="editor" id="editor" spellcheck="false" disabled></textarea></div>`;
}

function findHeadingOffset(content, at) {
  const target = String(at || "").trim();
  if (!target) return -1;
  const text = String(content || "");
  const escaped = target.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const headingRe = new RegExp(`^##[ \\t\\u3000]+${escaped}(?=[ \\t\\u3000·\\r\\n]|$)`);
  let fence = null;
  let inComment = false;
  let offset = 0;
  for (const rawLine of text.split("\n")) {
    const lineStart = offset;
    offset += rawLine.length + 1;
    const line = rawLine.endsWith("\r") ? rawLine.slice(0, -1) : rawLine;
    if (fence !== null) {
      if (fence.test(line)) fence = null;
      continue;
    }
    let scan = line;
    if (inComment) {
      const closeAt = scan.indexOf("-->");
      if (closeAt === -1) continue;
      inComment = false;
      scan = scan.slice(closeAt + 3);
    }
    const fenceOpen = /^\s*(`{3,}|~{3,})/.exec(scan);
    if (fenceOpen) {
      const ch = fenceOpen[1][0];
      fence = new RegExp(`^\\s*${ch}{${fenceOpen[1].length},}\\s*$`);
      continue;
    }
    let stripped = scan;
    for (let prev = null; prev !== stripped;) {
      prev = stripped;
      stripped = stripped.replace(/<!--[\s\S]*?-->/g, "");
    }
    const openAt = stripped.indexOf("<!--");
    if (openAt !== -1) {
      inComment = true;
      stripped = stripped.slice(0, openAt);
    }
    if (headingRe.test(stripped) && line.trimStart().startsWith("##")) {
      return lineStart + line.indexOf("##");
    }
  }
  return -1;
}

async function openEditor(q, sequence) {
  const path = q.get("path") || "";
  const at = q.get("at") || "";
  try {
    const data = await api(`/api/file?${query({ project: S.project, path })}`);
    if (sequence !== S.renderSequence) return;
    const editable = Boolean(data.writable);
    S.edit = { path, version: data.version, original: data.content, dirty: false, saving: false, writable: editable };
    const editor = $("#editor");
    editor.value = data.content;
    editor.disabled = !editable;
    editor.addEventListener("input", () => setDirty(editor.value !== S.edit.original));
    setDirty(false);
    $("#editState").textContent = editable ? "Đã tải" : "Chỉ đọc";
    if (at) {
      const fullText = editor.value;
      const index = findHeadingOffset(fullText, at);
      if (index >= 0) {
        // Measure the wrapped height of everything above the heading, so the
        // shot lands at the top however long its preceding lines wrap.
        editor.value = fullText.slice(0, index);
        const above = editor.scrollHeight;
        editor.value = fullText;
        editor.focus({ preventScroll: true });
        editor.setSelectionRange(index, index);
        editor.scrollTop = Math.max(0, above - 40);
      }
    } else if (editable) editor.focus({ preventScroll: true });
  } catch (error) {
    if (sequence !== S.renderSequence) return;
    $("#editState").textContent = "";
    $("#editNotice").innerHTML = `<div class="notice danger">${icon("alert")}<span>${esc(friendlyFailure(error.message))}</span></div>`;
  }
}

function setDirty(dirty) {
  if (!S.edit) return;
  S.edit.dirty = dirty;
  const save = $("#saveButton");
  if (save) save.disabled = !S.edit.writable || S.edit.saving || !dirty;
  const state = $("#editState");
  if (state && !S.edit.saving) state.textContent = dirty ? "Có thay đổi chưa lưu" : state.textContent === "Có thay đổi chưa lưu" ? "Đã lưu" : state.textContent;
  document.title = `${dirty ? "● " : ""}${document.title.replace(/^● /, "")}`;
}

async function save() {
  const edit = S.edit;
  if (!edit || !edit.dirty || edit.saving || !edit.writable) return;
  const editor = $("#editor");
  const content = editor.value;
  edit.saving = true;
  setDirty(true);
  $("#editState").textContent = "Đang lưu…";
  try {
    const result = await api(`/api/file?${query({ project: S.project, path: edit.path })}`, {
      method: "PUT", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, expectedVersion: edit.version }),
    });
    if (S.edit !== edit) return;
    // Structured views must never show the text from before this save.
    S.episodes = new Map();
    edit.version = result.version;
    edit.original = content;
    edit.saving = false;
    $("#editNotice").innerHTML = "";
    $("#editState").textContent = `Đã lưu · ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;
    setDirty(!savedContentIsCurrent(content, editor.value));
    toast("Đã lưu và cập nhật trang.");
    try { await refreshProject(); } catch (_error) { toast("Đã lưu thành công nhưng chưa tải lại được trang. Hãy thử lại"); }
  } catch (error) {
    if (S.edit !== edit) return;
    edit.saving = false;
    setDirty(true);
    $("#editState").textContent = "Chưa lưu";
    const conflict = error.status === 409 || /changed since it was opened/.test(error.message);
    $("#editNotice").innerHTML = `<div class="notice danger" id="saveError" data-conflict="${conflict ? 1 : 0}">${icon("alert")}<span>${esc(conflict ? "Tệp đã thay đổi ở nơi khác. Hãy sao chép phần vừa sửa, tải phiên bản mới nhất và gộp các thay đổi." : friendlyFailure(error.message))}</span>
      ${conflict ? `<span class="actions"><button class="btn sm" type="button" data-act="copy-draft">${icon("copy")}Sao chép phần vừa sửa</button><button class="btn sm primary" type="button" data-act="reload-latest">Tải phiên bản mới nhất</button></span>` : ""}</div>`;
  }
}

/* ================================================================ search */

function openPalette(initial = "") {
  const host = $("#palette");
  const route = parseRoute(location.hash);
  S.palette.scope = route.ep ? "ep" : "series";
  S.palette.ep = route.ep;
  host.hidden = false;
  host.innerHTML = `<div class="pal"><div class="pal-in">${icon("search")}<input id="palq" placeholder="Tìm lời thoại, cú máy, thiết kế, prompt, nhận xét…" autocomplete="off" aria-label="Tìm kiếm"><kbd>esc</kbd></div>
    <div class="pal-scope">${route.ep ? `<button class="pill ${S.palette.scope === "ep" ? "on" : ""}" type="button" data-scope="ep">Tập này ${esc(route.ep)}</button>` : ""}<button class="pill ${S.palette.scope === "series" ? "on" : ""}" type="button" data-scope="series">Toàn phim</button></div>
    <div class="pal-res" id="palres" role="listbox"></div>
    <div class="pal-foot"><span>↑↓ Chọn</span><span>↵ Mở</span><span>Tìm kiếm chỉ đọc dữ liệu</span></div></div>`;
  const input = $("#palq");
  input.value = initial;
  input.focus();
  input.addEventListener("input", () => { S.palette.sel = 0; scheduleSearch(); });
  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      S.palette.sel = Math.max(0, Math.min(S.palette.items.length - 1, S.palette.sel + (event.key === "ArrowDown" ? 1 : -1)));
      paintResults(input.value, true);
    }
    if (event.key === "Enter" && S.palette.items[S.palette.sel]) pick(S.palette.items[S.palette.sel]);
  });
  scheduleSearch(0);
}

function scheduleSearch(delay = 140) {
  clearTimeout(S.palette.timer);
  S.palette.timer = setTimeout(runSearch, delay);
}

async function runSearch() {
  const input = $("#palq");
  if (!input) return;
  const text = input.value.trim();
  const sequence = ++S.palette.sequence;
  if (!text) { S.palette.items = []; paintResults(""); return; }
  try {
    const params = { project: S.project, q: text, scope: S.palette.scope };
    if (S.palette.scope === "ep" && S.palette.ep) params.ep = S.palette.ep;
    const data = await api(`/api/search?${query(params)}`);
    if (sequence !== S.palette.sequence) return;
    S.palette.items = data.hits;
    paintResults(text);
  } catch (error) {
    if (sequence !== S.palette.sequence) return;
    $("#palres").innerHTML = `<div class="pal-empty">${esc(friendlyFailure(error.message))}</div>`;
  }
}

function snippet(hit) {
  const text = hit.snippet;
  const at = hit.at;
  if (at < 0) return esc(text);
  return `${hit.clipped ? "…" : ""}${esc(text.slice(0, at))}<mark>${esc(text.slice(at, at + hit.len))}</mark>${esc(text.slice(at + hit.len))}`;
}

function paintResults(text, keepScroll = false) {
  const host = $("#palres");
  if (!host) return;
  if (!text) {
    host.innerHTML = '<div class="pal-g">Có thể tìm</div><div class="pal-hint">Một câu thoại · Mã cú máy“014”· Tên nhân vật · Đạo cụ · Chữ trên hình · Nhận xét thẩm định</div>';
    return;
  }
  const hits = S.palette.items;
  if (!hits.length) { host.innerHTML = `<div class="pal-empty">Không tìm thấy “${esc(text)}”</div>`; return; }
  const groups = [...new Set(hits.map((hit) => hit.g))];
  host.innerHTML = groups.map((group) => `<div class="pal-g">${esc(group)}</div>${hits.map((hit, index) => ({ hit, index })).filter((item) => item.hit.g === group).map(({ hit, index }) => {
    const inTitle = hit.field !== "x";
    return `<div class="pal-item" role="option" data-i="${index}" aria-selected="${index === S.palette.sel}"><span class="w">${S.palette.scope === "series" ? `${esc(hit.ep)} · ` : ""}${hit.field === "w" ? snippet(hit) : esc(hit.w)}</span><span class="x">${hit.field === "t" ? snippet(hit) : esc(hit.t)}${inTitle ? "" : `<span class="sn">${snippet(hit)}</span>`}</span></div>`;
  }).join("")}`).join("");
  $$(".pal-item", host).forEach((node) => node.addEventListener("click", () => pick(S.palette.items[Number(node.dataset.i)])));
  const selected = $('.pal-item[aria-selected="true"]', host);
  if (keepScroll && selected) selected.scrollIntoView({ block: "nearest" });
}

function hitHref(hit) {
  const base = `#/${hit.ep}`;
  if (hit.view === "board") return `${base}/board/${hit.arg}`;
  if (hit.view === "script") return `${base}/script/${hit.arg}`;
  if (hit.view === "settings") return `${base}/settings/${encodeURIComponent(settingKey(hit.w, hit.arg))}`;
  if (hit.view === "prompts") return `${base}/prompts/${hit.arg}?id=${encodeURIComponent(hit.id)}`;
  if (hit.view === "review") return `${base}/review/${hit.arg}`;
  if (hit.view === "film") return `${base}/film?cut=${encodeURIComponent(hit.cut || "")}`;
  return base;
}

function pick(hit) {
  closePalette();
  S.pendingLine = hit.line || null;
  go(hitHref(hit));
}
const closePalette = () => { const host = $("#palette"); host.hidden = true; host.innerHTML = ""; };

/* ================================================================ render */

function applyCss(root) {
  // Geometry goes through the CSSOM, which the page's CSP allows; inline style attributes it does not.
  for (const node of $$("[data-css]", root)) {
    node.style.cssText = node.dataset.css;
    node.removeAttribute("data-css");
  }
}

function go(hash) {
  if (location.hash === hash) render();
  else location.hash = hash;
}

function showError(message) {
  $("#view").innerHTML = `<div class="wrap"><div class="notice danger" id="notices">${icon("alert")}<span>${esc(message)}</span></div></div>`;
  $("#view").dataset.state = "error";
}

async function render() {
  const sequence = ++S.renderSequence;
  const route = parseRoute(location.hash);
  closeMenus();
  if (!S.series) return;
  const view = $("#view");
  if (route.page !== "edit") S.edit = null;
  view.dataset.state = "loading";
  let E = null;
  const row = route.ep ? rowById(route.ep) : null;
  if (route.page === "episode" && row) {
    if (!S.episodes.has(row.id)) {
      renderTop(route);
      view.innerHTML = '<div class="loading">Đang tải tập phim…</div>';
    }
    try { E = await loadEpisode(row.id); }
    catch (error) { if (sequence === S.renderSequence) showError(friendlyFailure(error.message)); return; }
    if (sequence !== S.renderSequence) return;
  }
  renderTop(route);
  let html;
  if (route.page === "files") html = viewFiles();
  else if (route.page === "file") html = viewFile(route.q);
  else if (route.page === "edit") html = viewEdit(route.q);
  else if (route.page === "episode" && !row) html = `<div class="wrap"><div class="empty"><h3>Không tìm thấy tập ${esc(route.ep)}</h3><p>Tập có thể đã được di chuyển hoặc đổi tên.</p><a class="btn" href="#/">Về tổng quan toàn phim</a></div></div>`;
  else if (route.page === "episode" && row.legacy) html = viewLegacyEpisode(row);
  else if (route.page === "episode") {
    const args = [row, E, route.arg, route.q];
    switch (route.view) {
      case "script": html = viewScript(...args); break;
      case "settings": html = viewSettings(...args); break;
      case "board": html = viewBoard(...args); break;
      case "prompts": html = viewPrompts(...args); break;
      case "film": html = viewFilm(...args); break;
      case "review": html = viewReview(...args); break;
      default: html = viewEpisode(...args);
    }
  } else html = viewOverview();
  view.innerHTML = html;
  applyCss(view);
  applyCss($("#topbar"));
  const viewLabel = VIEWS.find((item) => item.key === route.view)?.label || "";
  document.title = `${route.ep ? `${route.ep} ${viewLabel} · ` : ""}“${creatorTitle(S.series.title)}”· Bàn làm phim`;
  renderInspector(row, E, route.page === "episode" && route.view === "board" ? route.arg : null);
  applyCss($("#inspector"));
  if (route.page === "episode" && route.view === "film" && E) bindFilm(context(E));
  if (route.page === "edit") await openEditor(route.q, sequence);
  if (sequence !== S.renderSequence) return;
  view.dataset.route = location.hash || "#/";
  view.dataset.state = "ready";
  afterRender(route);
  await fillRaw(sequence);
}

function afterRender(route) {
  let node = null;
  if (route.view === "script" && route.arg) node = document.getElementById(route.arg);
  if (route.view === "board" && route.arg) node = document.getElementById(`c-${route.arg}`);
  if (route.view === "settings" && route.arg) {
    node = document.getElementById(`a-${route.arg}`) || $(`.asset[data-entry="${CSS.escape(route.arg)}"]`);
  }
  if (route.view === "review" && route.arg) node = document.getElementById(`f-${route.arg}`);
  if (route.view === "prompts" && route.q.get("id")) node = document.getElementById(`p-${route.q.get("id")}`);
  if (S.pendingLine) {
    const line = $$("[data-line]").find((item) => item.dataset.line === S.pendingLine);
    if (line) { node = line; line.classList.add("hl"); }
    S.pendingLine = null;
  }
  if (node) {
    const target = node;
    requestAnimationFrame(() => {
      target.scrollIntoView({ block: route.view === "board" ? "nearest" : "start" });
      if (!target.classList.contains("hl")) { target.classList.add("flash"); setTimeout(() => target.classList.remove("flash"), 1300); }
    });
  } else if (!(route.view === "board" && route.arg) && route.page !== "edit") scrollTo(0, 0);
}

function toast(message) {
  const host = $("#toast");
  host.textContent = message;
  host.classList.add("show");
  clearTimeout(host.hideTimer);
  host.hideTimer = setTimeout(() => host.classList.remove("show"), 2400);
}

/* ================================================================ events */

async function onClick(event) {
  const node = event.target;
  if (!node.closest("#epMenu") && !node.closest("#epMenuBtn")) closeMenus();
  if (node.closest("#epMenuBtn")) { episodeMenu(node.closest("#epMenuBtn")); return; }
  if (node.id === "palette") { closePalette(); return; }
  if (node.id === "scrim") { go($("#inspector").dataset.back || location.hash.split("/SHOT-")[0]); return; }
  const scope = node.closest("[data-scope]");
  if (scope) { S.palette.scope = scope.dataset.scope; $$(".pal-scope .pill").forEach((pill) => pill.classList.toggle("on", pill === scope)); S.palette.sel = 0; scheduleSearch(0); return; }
  const copy = node.closest("[data-copy]");
  if (copy) {
    const copied = await writeClipboard(copy.dataset.copy);
    if (copy.dataset.key) {
      S.copied.add(copy.dataset.key);
      local.set(`copied.${S.project}`, [...S.copied]);
    }
    toast(copied ? (copy.dataset.copyLabel || `Đã sao chép · ${copy.dataset.copy.length} ký tự`) : "Trình duyệt từ chối truy cập bộ nhớ tạm. Hãy chọn và sao chép thủ công");
    if (copy.dataset.key) {
      const route = parseRoute(location.hash);
      const next = copy.dataset.next ? copy.dataset.key : null;
      await render();
      if (next) {
        const domId = next.startsWith("ckf-") ? `${next.slice(4)}-closing` : next.replace(/^kf-/, "");
        document.getElementById(`p-${domId}`)?.scrollIntoView({ block: "center" });
      }
      if (route.view !== "prompts") $(`#inspector [data-key="${CSS.escape(copy.dataset.key)}"]`)?.focus();
    }
    return;
  }
  const jump = node.closest("[data-go]");
  if (jump && jump.dataset.go && !jump.disabled && !node.closest("a")) { go(jump.dataset.go); return; }
  const nav = node.closest("[data-shot-nav]");
  if (nav && nav.dataset.shotNav) { go(shotHref(nav.dataset.shotNav)); return; }
  const action = node.closest("[data-act]")?.dataset.act;
  if (action === "search") { openPalette(); return; }
  if (action === "theme") { S.theme = isDark() ? "light" : "dark"; local.set("theme", S.theme); applyTheme(); renderTop(parseRoute(location.hash)); return; }
  if (action === "save") { save(); return; }
  if (action === "close-ins") { go($("#inspector").dataset.back); return; }
  if (action === "copy-draft") { const ok = await writeClipboard($("#editor").value); toast(ok ? "Đã sao chép phần vừa sửa" : "Trình duyệt từ chối truy cập bộ nhớ tạm. Hãy chọn và sao chép thủ công"); return; }
  if (action === "reload-latest") {
    if (!confirm("Tải phiên bản mới nhất sẽ bỏ các thay đổi chưa lưu. Tiếp tục?")) return;
    S.edit.dirty = false;
    render();
    return;
  }
  if (action === "clear-copied") {
    const tab = node.closest("[data-act]").dataset.tab;
    const keys = new Set($$(".pcard").map((card) => card.dataset.key));
    for (const key of [...S.copied]) if (keys.has(key)) S.copied.delete(key);
    local.set(`copied.${S.project}`, [...S.copied]);
    if (tab) render();
    return;
  }
  if (action === "expand") { node.closest("[data-act]").classList.toggle("clamp"); return; }
  const layout = node.closest("[data-layout]");
  if (layout) { S.layout = layout.dataset.layout; local.set("layout", S.layout); render(); return; }
  const filter = node.closest("[data-rf]");
  if (filter) {
    S.reviewFilter = filter.dataset.rf;
    const route = parseRoute(location.hash);
    if (route.view === "review" && route.arg && typeof history !== "undefined" && typeof history.replaceState === "function") {
      history.replaceState(null, "", `#/${route.ep}/review`);
      S.lastHash = location.hash;
    }
    render();
    return;
  }
  const shot = node.closest("[data-shot]");
  if (shot && shot.dataset.shot && !node.closest("a") && !node.closest("video")) go(shotHref(shot.dataset.shot));
}

function shotHref(id) {
  const route = parseRoute(location.hash);
  const qs = location.hash.includes("?") ? `?${location.hash.split("?")[1]}` : "";
  return `#/${route.ep}/board/${id}${qs}`;
}

function onKey(event) {
  const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "");
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") { event.preventDefault(); openPalette(); return; }
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "s") { if (S.edit) { event.preventDefault(); save(); } return; }
  if (event.key === "Escape") {
    if (!$("#palette").hidden) { closePalette(); return; }
    if (!$("#inspector").hidden) { go($("#inspector").dataset.back); return; }
  }
  if (event.key === "/" && !typing && $("#palette").hidden) { event.preventDefault(); openPalette(); return; }
  const route = parseRoute(location.hash);
  if (route.view === "board" && route.arg && !typing && $("#palette").hidden && ["ArrowRight", "ArrowLeft", "j", "k"].includes(event.key)) {
    const E = S.episodes.get(route.ep);
    const shots = E?.board?.shots || [];
    const index = shots.findIndex((shot) => shot.id === route.arg);
    const next = shots[index + (event.key === "ArrowRight" || event.key === "j" ? 1 : -1)];
    if (next) go(shotHref(next.id));
  }
  if (event.key === "Enter" && event.target.classList?.contains("shot")) event.target.click();
}

function onHover(event) {
  const node = event.target.closest?.("[data-tip]");
  const tip = $("#tip");
  if (!node) { tip.hidden = true; return; }
  tip.replaceChildren();
  if (node.dataset.tipB) tip.append(element("b", "", node.dataset.tipB));
  tip.append(document.createTextNode(node.dataset.tip));
  tip.hidden = false;
  const box = node.getBoundingClientRect();
  tip.style.left = `${Math.min(innerWidth - tip.offsetWidth - 8, Math.max(8, box.left + box.width / 2 - tip.offsetWidth / 2))}px`;
  tip.style.top = `${Math.max(8, box.top - tip.offsetHeight - 8)}px`;
}

function onHashChange() {
  if (S.edit?.dirty && !confirm("Bạn có thay đổi chưa lưu. Rời khỏi trang?")) {
    history.replaceState(null, "", S.lastHash);
    return;
  }
  S.lastHash = location.hash;
  render();
}

async function selectProject(id) {
  if (S.edit?.dirty && !confirm("Bạn có thay đổi chưa lưu. Rời khỏi trang?")) { render(); return; }
  S.edit = null;
  $("#view").dataset.state = "loading";
  try {
    const loaded = await loadProject(id);
    if (!loaded) return;
    if (location.hash !== "#/") { S.lastHash = "#/"; history.replaceState(null, "", "#/"); }
    render();
  } catch (error) {
    showError(friendlyFailure(error.message));
  }
}

async function boot() {
  applyTheme();
  try {
    await establishSession();
    const data = await api("/api/projects");
    if (!data || !Array.isArray(data.projects)) throw new Error("invalid dashboard response");
    S.projects = data.projects;
    if (!S.projects.length) { $("#topbar").innerHTML = '<a class="zs-mark" href="#/" aria-label="Bàn làm phim">DS</a>'; showError("Chưa tìm thấy dự án phim nào để mở."); return; }
    const remembered = local.get("project", null);
    const id = S.projects.some((project) => project.id === remembered) ? remembered : S.projects[0].id;
    const loaded = await loadProject(id);
    if (!loaded) return;
    S.lastHash = location.hash;
    await render();
  } catch (error) {
    showError(friendlyFailure(error.message));
  }
}

/** Documents are written in the conversation, not here: reread them when the creator comes back to this tab. */
async function refreshOnReturn() {
  if (!S.project || parseRoute(location.hash).page === "edit") return;
  try {
    const refreshed = await refreshProject();
    if (!refreshed) return;
  } catch (_error) { return; }
  render();
}

function start() {
  document.addEventListener("click", (event) => { onClick(event); });
  document.addEventListener("keydown", onKey);
  document.addEventListener("mouseover", onHover);
  document.addEventListener("change", (event) => { if (event.target.id === "projectSelect") selectProject(event.target.value); });
  addEventListener("hashchange", onHashChange);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") refreshOnReturn(); });
  addEventListener("beforeunload", (event) => { if (S.edit?.dirty) { event.preventDefault(); event.returnValue = ""; } });
  if (typeof matchMedia === "function") matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { if (S.theme === "auto") renderTop(parseRoute(location.hash)); });
  boot();
}

if (hasDocument && typeof window !== "undefined" && !window.__DESK_NO_START__) start();
if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    S,
    aspectLabel,
    context,
    creatorEditable,
    creatorProjection,
    creatorSection,
    creatorStatus,
    creatorTitle,
    entryLocks,
    episodeName,
    fileLabel,
    findHeadingOffset,
    formatBytes,
    friendlyFailure,
    friendlyKey,
    highlight,
    hitHref,
    keyframeCopyUnits,
    lineShot,
    lineShots,
    loadEpisode,
    loadProject,
    mediaKind,
    musicCopyUnits,
    nextFor,
    parseRoute,
    parseSettingKey,
    pips,
    presence,
    readJsonLines,
    refreshProject,
    renderMarkdown,
    reviewNeedsAttention,
    reviewPassed,
    rhythmChecks,
    rhythmProfileRows,
    savedContentIsCurrent,
    seriesTodos,
    settingKey,
    stageMeta,
    stageState,
    viewEpisode,
    viewFilm,
    viewForPath,
    viewOverview,
    viewPrompts,
    viewReview,
    viewSettings,
    bindFilm,
    OWNER_SECTIONS,
    SECTION_ORDER,
  };
}
