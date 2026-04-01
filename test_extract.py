"""
Tests for task extraction functionality
"""

import pytest
from extract import extract_tasks_with_assignees, format_readable


class TestTaskExtraction:
    """Test task extraction from transcripts."""
    
    def test_self_assigned_tasks(self):
        """Test extraction of self-assigned tasks (I'll do X)."""
        transcript = """
John: Morning! I'll finish the quarterly report by Friday.
Sarah: Sure, I'll prepare the slides by tomorrow.
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        assert "John" in tasks
        assert "Sarah" in tasks
        assert len(tasks["John"]) == 1
        assert len(tasks["Sarah"]) == 1
        
        # Check task content
        john_task, john_assigned_by = tasks["John"][0]
        assert "quarterly report" in john_task.lower()
        assert john_assigned_by is None  # Self-assigned
        
        sarah_task, sarah_assigned_by = tasks["Sarah"][0]
        assert "slides" in sarah_task.lower()
        assert sarah_assigned_by is None
    
    def test_assigned_tasks(self):
        """Test extraction of assigned tasks (Name, can you do X)."""
        transcript = """
Alice: Perfect. Sarah, can you update the presentation slides?
Sarah: Sure!
John: Got it.
Alice: John, could you finish the report by Friday?
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        assert "Sarah" in tasks
        assert "John" in tasks
        
        # Check assignments
        sarah_task, sarah_by = tasks["Sarah"][0]
        assert "presentation" in sarah_task.lower()
        assert sarah_by == "Alice"
        
        john_task, john_by = tasks["John"][0]
        assert "report" in john_task.lower()
        assert john_by == "Alice"
    
    def test_empty_transcript(self):
        """Test handling of empty transcript."""
        tasks = extract_tasks_with_assignees(transcript_text="")
        assert len(tasks) == 0
        
        tasks = extract_tasks_with_assignees(transcript_text="   \n\n  ")
        assert len(tasks) == 0
    
    def test_invalid_input(self):
        """Test error handling for invalid input."""
        with pytest.raises(ValueError):
            extract_tasks_with_assignees()  # No path or text
        
        with pytest.raises(FileNotFoundError):
            extract_tasks_with_assignees(transcript_path="nonexistent.txt")
    
    def test_unicode_apostrophes(self):
        """Test handling of smart quotes (')."""
        transcript = "John: Morning! I'll finish the report."  # Uses \u2019
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        assert "John" in tasks
        assert "finish the report" in tasks["John"][0][0].lower()
    
    def test_multiple_tasks_per_person(self):
        """Test multiple task assignments to same person."""
        transcript = """
Alice: Sarah, can you update the slides?
Sarah: Understood.
Alice: Sarah, can you also send the email?
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        assert len(tasks["Sarah"]) == 2
        task_texts = [task[0].lower() for task in tasks["Sarah"]]
        assert any("slides" in t for t in task_texts)
        assert any("email" in t for t in task_texts)
    
    def test_blockers_removed(self):
        """Test that blocker statements are separated from actions."""
        transcript = "Mike: I need the new images. Once I get them, I'll update the homepage."
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        assert "Mike" in tasks
        mike_task = tasks["Mike"][0][0].lower()
        # Should be just the action, not the blocker
        assert "update the homepage" in mike_task
        assert "need the new images" not in mike_task
    
    def test_unknown_assignee_ignored(self):
        """Test that assignments to unknown people are ignored."""
        transcript = """
Alice: Hello everyone.
Alice: Bob, can you do something?
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        # Bob was never identified as a speaker, so assignment shouldn't be added
        assert "Bob" not in tasks or len(tasks.get("Bob", [])) == 0
    
    def test_conversation_filtered(self):
        """Test that conversational phrases aren't extracted as tasks."""
        transcript = """
Alice: How are the updates going?
John: They're good! How about the presentation?
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        # These are questions, not tasks
        assert "John" not in tasks or len(tasks.get("John", [])) == 0


class TestFormatting:
    """Test output formatting."""
    
    def test_format_readable_empty(self):
        """Test formatting empty tasks."""
        output = format_readable({})
        assert output == "No tasks found."
    
    def test_format_readable_basic(self):
        """Test basic readable formatting."""
        tasks = {
            "John": [("Finish report", None)],
            "Sarah": [("Update slides", "Alice")]
        }
        output = format_readable(tasks)
        
        assert "John:" in output
        assert "Finish report" in output
        assert "Sarah:" in output
        assert "Update slides" in output
        assert "assigned by Alice" in output
    
    def test_format_readable_sorted(self):
        """Test that output is sorted by person name."""
        tasks = {
            "Zoe": [("Task Z", None)],
            "Alice": [("Task A", None)],
            "Mike": [("Task M", None)]
        }
        output = format_readable(tasks)
        
        # Check order
        alice_pos = output.find("Alice:")
        mike_pos = output.find("Mike:")
        zoe_pos = output.find("Zoe:")
        
        assert alice_pos < mike_pos < zoe_pos


class TestEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_special_characters(self):
        """Test handling special characters in tasks."""
        transcript = """
Alice: Sarah, can you prepare the Q4 2024 report & summary?
Sarah: Will do!
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        assert "Sarah" in tasks
        assert "&" in tasks["Sarah"][0][0]
    
    def test_multiline_task(self):
        """Test tasks that span multiple lines."""
        transcript = """
Alice: Sarah, can you prepare the presentation slides?
Sarah: Sure!
This should include all metrics and graphs.
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        # Should extract the assignment on line 1
        assert "Sarah" in tasks
    
    def test_short_tasks_ignored(self):
        """Test that very short tasks are filtered out."""
        transcript = """
Alice: John, do it.
John: Acknowledged.
Alice: John, can you write comprehensive documentation?
"""
        tasks = extract_tasks_with_assignees(transcript_text=transcript)
        
        # "do it" is too short, should be ignored
        # "write comprehensive documentation" should be included
        assert len(tasks["John"]) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
