"""Streamlit Cloud entry point for the International Orders Dashboard."""

from pathlib import Path
import runpy


runpy.run_path(str(Path(__file__).with_name("app.py")))
