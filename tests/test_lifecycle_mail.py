import pytest

from src.lifecycle_mail import Matter, template_for


def test_deadline_matter_selects_deadline_template():
    subject, html = template_for(Matter("MAT-7", "counsel@example.com", "deadline", "2026-12-01"))
    assert subject == "Deadline follow-up"
    assert "{{deadline}}" in html


def test_unknown_stage_is_rejected():
    with pytest.raises(ValueError):
        template_for(Matter("MAT-7", "counsel@example.com", "closed"))
