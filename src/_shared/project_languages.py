"""Read the declared prompt languages of new and legacy creator projects."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


# BEGIN SHARED: project_languages
def project_languages(project: Mapping[str, Any]) -> dict[str, str]:
    format_block = project.get("format")
    prompt_language = (
        format_block.get("prompt_language")
        if isinstance(format_block, Mapping)
        else None
    )
    authority = project.get("creator_authority")
    production_profile = (
        authority.get("production_profile")
        if isinstance(authority, Mapping)
        else None
    )
    choices = (
        production_profile.get("choices")
        if isinstance(production_profile, Mapping)
        else None
    )
    video_prompt_language = (
        choices.get("video_prompt_language") if isinstance(choices, Mapping) else None
    )
    # Older projects used English when they had no prompt_language field.
    legacy_prompt_language = prompt_language or "en"
    return {
        "language": str(project.get("language") or "vi-VN"),
        "prompt_language": str(legacy_prompt_language),
        "video_prompt_language": str(
            video_prompt_language or legacy_prompt_language
        ),
    }
# END SHARED: project_languages
