import os
import pytest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
REPORT_PATH = os.path.join(OUTPUTS_DIR, "dashboard_report.pdf")

def test_report_exists():
    assert os.path.exists(REPORT_PATH), "PDF report not found."

def test_report_size():
    size = os.path.getsize(REPORT_PATH)
    assert size > 0, "PDF report is empty."
