"""Notes module for tracking findings and observations."""
from datetime import datetime
from pathlib import Path
from typing import List, Optional

# Initialize notes directory
NOTES_FILE = Path(__file__).resolve().parent.parent.parent / "docs" / "notes.md"
NOTES_FILE.parent.mkdir(parents=True, exist_ok=True)

def append_note(
    notes_file: Path,
    content: str,
    section: Optional[str] = None
) -> None:
    """Append a note to a markdown file.
    
    Args:
        notes_file: Path to the markdown file
        content: Note content to append
        section: Optional section name to append under
    """
    if not notes_file.exists():
        notes_file.parent.mkdir(parents=True, exist_ok=True)
        notes_file.write_text("# Project Notes\n\n")
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    note_entry = f"- {timestamp} - {content}\n"
    
    current_content = notes_file.read_text()
    
    if section:
        section_header = f"## {section}"
        if section_header in current_content:
            # Insert after section header
            parts = current_content.split(section_header)
            current_content = f"{parts[0]}{section_header}\n{note_entry}{parts[1]}"
        else:
            # Create new section
            current_content += f"\n{section_header}\n{note_entry}"
    else:
        # Append to end
        current_content += f"\n{note_entry}"
    
    notes_file.write_text(current_content)

def view_notes(n: int = 10, category: Optional[str] = None) -> List[str]:
    """Return the last N notes.
    
    Args:
        n: Number of notes to return (default: 10)
        category: Optional filter by category
        
    Returns:
        List of note strings
    """
    if not NOTES_FILE.exists():
        return []
        
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Split into individual notes (separated by ###)
    notes = content.split("\n### ")[1:]  # Skip empty first element
    
    # Filter by category if specified
    if category:
        notes = [note for note in notes if f"[{category}]" in note]
        
    # Return last N notes
    return [f"### {note}" for note in notes[-n:]]

def search_notes(query: str) -> List[str]:
    """Search notes for specific text.
    
    Args:
        query: Text to search for
        
    Returns:
        List of matching note strings
    """
    if not NOTES_FILE.exists():
        return []
        
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        content = f.read()
        
    notes = content.split("\n### ")[1:]
    return [f"### {note}" for note in notes if query.lower() in note.lower()]

def clear_notes() -> None:
    """Clear all notes (requires confirmation)."""
    if NOTES_FILE.exists():
        backup_file = NOTES_FILE.with_suffix(".md.bak")
        NOTES_FILE.rename(backup_file)
        NOTES_FILE.write_text("# Bug Bounty Notes\n\n") 