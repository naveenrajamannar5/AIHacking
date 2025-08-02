"""Tests for the notes module."""
import pytest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from bountybot.utils.notes import append_note, view_notes, search_notes, clear_notes

def test_append_note(test_notes_dir, monkeypatch):
    """Test appending a note."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "notes.md")
    
    # Test basic note
    append_note("Test note")
    content = (test_notes_dir / "notes.md").read_text()
    assert "Test note" in content
    
    # Test note with category
    append_note("Test note with category", category="recon")
    content = (test_notes_dir / "notes.md").read_text()
    assert "[recon]" in content
    assert "Test note with category" in content

def test_view_notes_empty(test_notes_dir, monkeypatch):
    """Test viewing notes from empty file."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "empty.md")
    assert view_notes() == []

def test_view_notes_with_limit(test_notes_dir, monkeypatch):
    """Test viewing limited number of notes."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "notes.md")
    
    # Add multiple notes
    for i in range(5):
        append_note(f"Note {i}")
    
    # Test limit
    notes = view_notes(n=3)
    assert len(notes) == 3
    assert "Note 4" in notes[-1]  # Should have most recent note

def test_view_notes_with_category(test_notes_dir, monkeypatch):
    """Test viewing notes filtered by category."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "notes.md")
    
    append_note("Recon note 1", category="recon")
    append_note("Exploit note", category="exploit")
    append_note("Recon note 2", category="recon")
    
    recon_notes = view_notes(category="recon")
    assert len(recon_notes) == 2
    assert all("[recon]" in note for note in recon_notes)

def test_search_notes(test_notes_dir, monkeypatch):
    """Test searching notes."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "notes.md")
    
    append_note("Found SQL injection in login")
    append_note("XSS in profile page")
    append_note("Another SQL issue in admin")
    
    sql_notes = search_notes("SQL")
    assert len(sql_notes) == 2
    assert all("SQL" in note for note in sql_notes)

def test_clear_notes(test_notes_dir, monkeypatch):
    """Test clearing notes."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "notes.md")
    
    append_note("Test note")
    clear_notes()
    
    # Check backup created
    assert (test_notes_dir / "notes.md.bak").exists()
    
    # Check new file created
    content = (test_notes_dir / "notes.md").read_text()
    assert content.strip() == "# Bug Bounty Notes"

def test_note_timestamps(test_notes_dir, monkeypatch):
    """Test that notes have correct timestamps."""
    monkeypatch.setattr("bountybot.utils.notes.NOTES_FILE", test_notes_dir / "notes.md")
    
    fake_now = datetime(2024, 1, 1, 12, 0, 0)
    with patch("bountybot.utils.notes.datetime") as mock_dt:
        mock_dt.utcnow.return_value = fake_now
        append_note("Test note")
    
    content = (test_notes_dir / "notes.md").read_text()
    assert "2024-01-01 12:00:00 UTC" in content 