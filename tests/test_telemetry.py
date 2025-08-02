"""Tests for the telemetry module."""
import json
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from freezegun import freeze_time

from bountybot.telemetry import Telemetry

@pytest.fixture
def telemetry(tmp_path):
    """Create a telemetry instance with temporary storage."""
    with patch("bountybot.telemetry.Telemetry._instance", None):
        with patch.object(Telemetry, "data_dir", tmp_path):
            yield Telemetry()

def test_singleton(telemetry):
    """Test that Telemetry is a singleton."""
    t1 = Telemetry()
    t2 = Telemetry()
    assert t1 is t2

def test_increment_metric(telemetry):
    """Test incrementing metrics."""
    telemetry.increment("test_metric")
    assert telemetry.metrics["test_metric"] == 1
    assert telemetry.daily_metrics["test_metric"] == 1
    
    telemetry.increment("test_metric", 2)
    assert telemetry.metrics["test_metric"] == 3
    assert telemetry.daily_metrics["test_metric"] == 3

def test_operation_timing(telemetry):
    """Test operation timing."""
    telemetry.start_operation("test_op")
    time.sleep(0.1)  # Small delay
    telemetry.end_operation("test_op")
    
    assert "test_op" in telemetry.metrics["operation_times"]
    assert len(telemetry.metrics["operation_times"]["test_op"]) == 1
    assert telemetry.metrics["operation_times"]["test_op"][0] >= 0.1

def test_vulnerability_recording(telemetry):
    """Test recording vulnerabilities."""
    telemetry.record_vulnerability("XSS")
    telemetry.record_vulnerability("SQLi")
    telemetry.record_vulnerability("XSS")
    
    assert telemetry.metrics["vulnerabilities_found"] == 3
    assert telemetry.metrics["vulnerability_types"]["XSS"] == 2
    assert telemetry.metrics["vulnerability_types"]["SQLi"] == 1

def test_openai_usage(telemetry):
    """Test recording OpenAI usage."""
    telemetry.record_openai_usage(100, 0.002)
    assert telemetry.metrics["openai_tokens"] == 100
    assert telemetry.metrics["openai_cost"] == 0.002

@freeze_time("2024-01-01 12:00:00")
def test_hourly_activity(telemetry):
    """Test hourly activity tracking."""
    telemetry.increment("test_metric")
    assert telemetry.daily_metrics["hourly_activity"]["12"] == 1

def test_daily_summary(telemetry):
    """Test daily summary generation."""
    # Add some test data
    telemetry.increment("http_requests", 100)
    telemetry.increment("errors", 5)
    telemetry.record_vulnerability("XSS")
    telemetry.record_openai_usage(1000, 0.02)
    
    summary = telemetry.get_daily_summary()
    assert summary["performance"]["http_requests"] == 100
    assert summary["performance"]["errors"] == 5
    assert summary["performance"]["error_rate"] == 0.05
    assert summary["vulnerabilities"]["total"] == 1
    assert summary["costs"]["openai_tokens"] == 1000
    assert summary["costs"]["openai_cost"] == "$0.02"

def test_all_time_summary(telemetry):
    """Test all-time summary generation."""
    # Add test data over multiple days
    with freeze_time("2024-01-01"):
        telemetry.increment("http_requests", 50)
        telemetry.record_vulnerability("SQLi")
    
    with freeze_time("2024-01-02"):
        telemetry.increment("http_requests", 50)
        telemetry.record_vulnerability("XSS")
    
    summary = telemetry.get_all_time_summary()
    assert summary["reliability"]["http_requests"] == 100
    assert summary["total_vulnerabilities"]["count"] == 2
    assert len(summary["total_vulnerabilities"]["by_type"]) == 2

def test_persistence(tmp_path):
    """Test that metrics persist between instances."""
    # Create first instance and add data
    with patch("bountybot.telemetry.Telemetry._instance", None):
        with patch.object(Telemetry, "data_dir", tmp_path):
            t1 = Telemetry()
            t1.increment("test_metric")
            t1.record_vulnerability("XSS")
    
    # Create second instance and verify data
    with patch("bountybot.telemetry.Telemetry._instance", None):
        with patch.object(Telemetry, "data_dir", tmp_path):
            t2 = Telemetry()
            assert t2.metrics["test_metric"] == 1
            assert t2.metrics["vulnerabilities_found"] == 1
            assert t2.metrics["vulnerability_types"]["XSS"] == 1

def test_error_handling(telemetry):
    """Test error handling in metric operations."""
    # Test invalid operation end
    telemetry.end_operation("nonexistent")  # Should not raise
    
    # Test increment with invalid values
    with pytest.raises(TypeError):
        telemetry.increment("test", "not a number")
    
    # Test recording negative tokens
    with pytest.raises(ValueError):
        telemetry.record_openai_usage(-100, 0.0) 