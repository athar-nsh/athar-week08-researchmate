"""Deploy to Modal with: modal deploy modal_app.py

The code is copied into the image without .env. The keys are sent separately, as a Modal secret.
"""

from pathlib import Path

import modal

HERE = Path(__file__).parent

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install_from_requirements(str(HERE / "requirements.txt"))
    .add_local_file(HERE / "app.py", "/root/app.py")
    .add_local_dir(HERE / "researchmate", "/root/researchmate", ignore=["**/__pycache__"])
    .add_local_dir(HERE / "assets", "/root/assets")
)
app = modal.App("researchmate")


@app.function(
    image=image,
    secrets=[modal.Secret.from_dotenv(__file__)],
    max_containers=1,  # one container, so visitors share one session store and one daily limit
    scaledown_window=300,
    timeout=900,
)
@modal.concurrent(max_inputs=50)
@modal.asgi_app(label="noha-researchmate")
def web():
    import gradio as gr
    from fastapi import FastAPI

    from app import demo
    from researchmate.theme import CSS, THEME

    return gr.mount_gradio_app(FastAPI(), demo, path="/", theme=THEME, css=CSS, footer_links=[])
