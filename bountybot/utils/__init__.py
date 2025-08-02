"""Utility modules for AIHacking."""

from .secrets import get_openai_client, budget_guard
from .notes import append_note, view_notes
from .project import ProjectManager

__all__ = [
    "get_openai_client",
    "budget_guard", 
    "append_note",
    "view_notes",
    "ProjectManager"
] 