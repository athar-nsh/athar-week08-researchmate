"""Start the app: python app.py (Hugging Face Spaces also starts this file)."""

import logging

from researchmate.theme import CSS, THEME
from researchmate.ui import build_ui

logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(message)s")
logging.getLogger("researchmate").setLevel(logging.INFO)

demo = build_ui()

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS, footer_links=[])
