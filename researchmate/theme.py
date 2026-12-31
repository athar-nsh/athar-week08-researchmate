"""The look of the page: colours, header and CSS. No agent logic here."""

from __future__ import annotations

import base64

import gradio as gr

from . import config

INK, PANEL, LINE = "#00000c", "#0a0a22", "#25265a"
TEXT, MUTED = "#eceefe", "#a9aed6"
BLUE, VIOLET, AMBER, RED = "#4f8dff", "#9a5bff", "#ffb066", "#ff7b86"

_colors = {
    "body_background_fill": INK,
    "body_text_color": TEXT,
    "body_text_color_subdued": MUTED,
    "background_fill_primary": INK,
    "background_fill_secondary": PANEL,
    "block_background_fill": PANEL,
    "block_border_color": LINE,
    "block_label_background_fill": PANEL,
    "block_label_text_color": MUTED,
    "block_title_text_color": TEXT,
    "block_info_text_color": MUTED,
    "border_color_primary": LINE,
    "border_color_accent": BLUE,
    "input_background_fill": PANEL,
    "input_border_color": LINE,
    "input_border_color_focus": BLUE,
    "input_placeholder_color": MUTED,
    "checkbox_background_color": INK,
    "checkbox_background_color_selected": BLUE,
    "checkbox_border_color": MUTED,
    "checkbox_label_background_fill": "transparent",
    "checkbox_label_text_color": TEXT,
    "color_accent_soft": "#1b1d57",
    "table_even_background_fill": PANEL,
    "table_odd_background_fill": INK,
    "table_text_color": TEXT,
    "link_text_color": "#8fb6ff",
    "link_text_color_hover": AMBER,
    "link_text_color_visited": "#8fb6ff",
    "button_primary_background_fill": "linear-gradient(120deg, #2f63d6, #7038d8)",
    "button_primary_text_color": "#ffffff",
    "button_secondary_background_fill": PANEL,
    "button_secondary_background_fill_hover": "#1b1d57",
    "button_secondary_border_color": LINE,
    "button_secondary_text_color": TEXT,
}
# The same values for light and dark mode, so the page always looks the same.
THEME = gr.themes.Base(font=[gr.themes.GoogleFont("Alexandria"), "Segoe UI", "Tahoma", "sans-serif"]).set(
    **_colors, **{f"{name}_dark": value for name, value in _colors.items()}
)

CSS = f"""
.gradio-container {{ max-width: 1120px !important; margin: 0 auto !important; }}
#head .rm-head {{ display: flex; align-items: center; gap: 22px; padding: 8px 0 4px; }}
#head, #progress, #trace, #follow-trace {{ background: transparent !important; border: 0 !important; }}
.rm-head img {{ width: 104px; height: 104px; object-fit: cover; border-radius: 22px; }}
.rm-head h1 {{ margin: 0; font-size: 34px; line-height: 1.2; font-weight: 600; color: {TEXT}; }}
.rm-head p {{ margin: 6px 0 0; font-size: 16px; line-height: 1.6; color: {MUTED}; max-width: 62ch; }}
.rm-head .rm-by, .rm-head .rm-by bdi {{ font-size: 14px; color: {AMBER}; }}

.rm-read, .rm-read p, .rm-read li, .rm-read h1, .rm-read h2, .rm-read h3 {{ unicode-bidi: plaintext; text-align: start; }}
.rm-read {{ padding: 8px 14px !important; }}
.rm-read p, .rm-read li {{ line-height: 1.8; font-size: 16px; color: {TEXT}; }}
.rm-read h1 {{ font-size: 26px; line-height: 1.4; }} .rm-read h2 {{ font-size: 20px; margin-top: 26px; color: {AMBER}; }}
.rm-read h3 {{ font-size: 17px; }} .rm-read a {{ overflow-wrap: anywhere; }}
.rm-read .message, .rm-read .message p {{ color: {TEXT} !important; opacity: 1; }}
.rm-read em {{ color: {AMBER}; }}
#question textarea, #follow-question textarea {{ unicode-bidi: plaintext; font-size: 17px; line-height: 1.6; }}

.rm-status {{ display: flex; flex-wrap: wrap; gap: 6px 26px; margin: 0 0 14px; font-size: 14px; color: {MUTED}; }}
.rm-status b {{ color: {TEXT}; font-weight: 500; }}
.rm-status .rm-error {{ color: {RED}; flex-basis: 100%; font-size: 16px; }}
.rm-lanes {{ display: grid; gap: 7px; }}
.rm-lane {{ display: grid; grid-template-columns: minmax(150px, 300px) 1fr 62px; gap: 14px; align-items: center; font-size: 14px; }}
.rm-lane span {{ color: {TEXT}; overflow-wrap: anywhere; line-height: 1.4; }} .rm-lane small {{ display: block; color: {MUTED}; font-size: 13px; }}
.rm-lane time {{ color: {MUTED}; text-align: right; font-variant-numeric: tabular-nums; }}
.rm-track {{ position: relative; height: 14px; border-radius: 7px; background: #12132f; }}
.rm-bar {{ position: absolute; top: 0; bottom: 0; min-width: 6px; border-radius: 7px; background: {BLUE}; }}
.rm-bar.search {{ background: {VIOLET}; }} .rm-bar.failed {{ background: {RED}; }}
.rm-bar.running {{ background: {AMBER}; animation: rm-pulse 1.1s ease-in-out infinite; }}
@keyframes rm-pulse {{ 50% {{ opacity: .45; }} }}
@media (prefers-reduced-motion: reduce) {{ .rm-bar.running {{ animation: none; }} }}

.rm-steps {{ margin-top: 24px; }}
.rm-steps details {{ border-top: 1px solid {LINE}; }}
.rm-steps summary {{ cursor: pointer; padding: 12px 2px; font-size: 15px; color: {TEXT}; }}
.rm-steps summary em {{ font-style: normal; color: {MUTED}; font-size: 14px; }} .rm-steps summary em.bad {{ color: {RED}; }}
.rm-steps h4 {{ margin: 12px 0 5px; font-size: 14px; color: {AMBER}; font-weight: 500; }}
.rm-steps pre {{ margin: 0 0 10px; padding: 12px; max-height: 340px; overflow: auto; white-space: pre-wrap; overflow-wrap: anywhere;
  unicode-bidi: plaintext; background: {PANEL}; border-radius: 10px; font-size: 13px; line-height: 1.6; color: {TEXT}; }}
button:focus-visible, textarea:focus-visible, summary:focus-visible {{ outline: 2px solid {AMBER} !important; outline-offset: 2px; }}

@media (max-width: 640px) {{
  .rm-head img {{ width: 68px; height: 68px; }} .rm-head h1 {{ font-size: 26px; }} .rm-head p {{ font-size: 15px; }}
  .rm-lane {{ grid-template-columns: 1fr 58px; gap: 4px 10px; }} .rm-track {{ grid-column: 1 / -1; grid-row: 2; }}
}}
"""


def header_html() -> str:
    emblem = base64.b64encode((config.BASE_DIR / "assets" / "emblem.webp").read_bytes()).decode("ascii")
    return f"""
<div class="rm-head">
  <img src="data:image/webp;base64,{emblem}" alt="The letter N drawn as a neural network">
  <div>
    <h1>ResearchMate</h1>
    <p>Ask a research question. Five AI agents plan it, search the web, analyse what they find and write a report with its sources.</p>
    <p class="rm-by">Dr. Noha El-Shoafy, <bdi lang="ar">د. نهى الشعافي</bdi></p>
  </div>
</div>"""
