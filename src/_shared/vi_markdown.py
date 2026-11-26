"""Vietnamese creator document field grammar. Included at suite build time."""

import re
import unicodedata

# BEGIN SHARED: vi_markdown
_VI_CONTRACT_FIELDS = frozenset({
    "Ảnh tham chiếu đầu vào", "Âm thanh tham chiếu", "Tham chiếu", "Mục prompt ảnh",
    "Thiết kế xuất hiện", "Khóa liên tục", "Cảnh không quay", "Giọng tham chiếu",
})
_VI_FIELD = re.compile(r"^(?P<start>[ \t\u3000]*[-*+][ \t\u3000]*)(?P<name>[^：:\r\n]+)(?P<colon>[:：])(?P<value>[^\r\n]*)$", re.M)
_VI_SUBFIELD = re.compile(
    r"(Thứ tự|Vai trò|Không được chi phối|Chi phối|Cú máy|Mục prompt ảnh|"
    r"Cụm từ cố định|Lý do|Ngoài hình|Ảnh tham chiếu cần bổ sung)[ \t]*[:：][ \t]*"
)


_VI_MEDIA_PATH = re.compile(
    r"(?<=·)([ \t]*[^\n；]*?\.(?:png|jpe?g|webp|wav|mp3|m4a|aac|flac|ogg|opus))"
    r"(?=[ \t]*[《«\[])", re.I,
)


def _vi_metadata_delimiters(value: str) -> str:
    """Recognize keyboard-friendly punctuation for one non-path metadata span."""
    value = re.sub(r'\[([^\[\]\r\n]+)\](?=[ \t]*(?:·|[(（]))', r'《\1》', value)
    value = re.sub(r'(Nhân vật|Tạo hình|Bối cảnh|Đạo cụ)[ \t]*"([^"\r\n]+)"', r'\1「\2」', value)
    value = value.translate(str.maketrans("«»“”", "《》「」"))
    value = re.sub(r"[ \t]*(《|「)", r"\1", value)
    value = re.sub(r"[ \t]*\([ \t]*", "（", value)
    value = re.sub(r"[ \t]*\)", "）", value)
    value = re.sub(r"[ \t]*;[ \t]*", "；", value)
    value = re.sub(r"[ \t]*·[ \t]*", "· ", value).replace("》· ", "》·")
    return _VI_SUBFIELD.sub(lambda item: item[1] + "：", value)


def normalize_vi_contract_fields(document: str) -> str:
    """Read Vietnamese metadata without changing file locators or quoted prompts."""
    def field(match: "re.Match[str]") -> str:
        name = unicodedata.normalize("NFC", match["name"])
        value = match["value"]
        if name.strip("*_ \t") in _VI_CONTRACT_FIELDS:
            pieces = _VI_MEDIA_PATH.split(value)
            value = "".join(
                part.lstrip(" \t") if index % 2 else _vi_metadata_delimiters(part)
                for index, part in enumerate(pieces)
            )
            if value.endswith("."):
                value = value[:-1] + "。"
        return match["start"] + name + match["colon"] + value

    return _VI_FIELD.sub(field, document)
# END SHARED: vi_markdown
