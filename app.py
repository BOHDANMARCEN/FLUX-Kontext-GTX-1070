from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
import threading
import time
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any

import gradio as gr
from huggingface_hub import hf_hub_download
from PIL import Image

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"
MODELS_DIR = ROOT / "models"
OUTPUTS_DIR = ROOT / "outputs"
TEMP_DIR = ROOT / "temp"
LOGS_DIR = ROOT / "logs"
ENGINE = ROOT / "runtime" / "sdcpp" / "bin" / "sd-cli.exe"

for folder in (MODELS_DIR, OUTPUTS_DIR, TEMP_DIR, LOGS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

with CONFIG_PATH.open("r", encoding="utf-8") as f:
    CONFIG: dict[str, Any] = json.load(f)

MODEL_SPECS = CONFIG["models"]
DEFAULTS = CONFIG["defaults"]

RESOLUTIONS = [
    "512x512",
    "640x640",
    "768x768",
    "768x1024",
    "1024x768",
    "1024x1024",
]

MODEL_LABELS = {
    "diffusion": "FLUX.1 Kontext Q3_K_S",
    "clip_l": "CLIP-L",
    "t5xxl": "T5-XXL FP16",
    "vae": "FLUX VAE",
}

MODEL_APPROX = {
    "diffusion": "~5.23 GB",
    "clip_l": "~246 MB",
    "t5xxl": "~9.8 GB",
    "vae": "~335 MB",
}

_generation_lock = threading.Lock()


def model_path(key: str) -> Path:
    return MODELS_DIR / MODEL_SPECS[key]["filename"]


def human_bytes(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024.0 or unit == "TB":
            return f"{value:.2f} {unit}"
        value /= 1024.0
    return f"{size} B"


def models_status_text() -> str:
    rows: list[str] = []
    for key in ("diffusion", "clip_l", "t5xxl", "vae"):
        path = model_path(key)
        label = MODEL_LABELS[key]
        if path.exists() and path.stat().st_size > 1024 * 1024:
            rows.append(f"✅ {label}: {human_bytes(path.stat().st_size)}")
        else:
            rows.append(f"⬇️ {label}: missing ({MODEL_APPROX[key]})")
    return "\n".join(rows)


def download_models(progress=gr.Progress(track_tqdm=True)) -> str:
    """Download all public model files into ./models using resumable HF downloads."""
    messages: list[str] = []
    ordered = ("diffusion", "clip_l", "t5xxl", "vae")

    for index, key in enumerate(ordered, start=1):
        spec = MODEL_SPECS[key]
        label = MODEL_LABELS[key]
        target = model_path(key)

        progress((index - 1) / len(ordered), desc=f"Checking {label}")
        if target.exists() and target.stat().st_size > 1024 * 1024:
            messages.append(f"✅ {label}: already present")
            continue

        progress((index - 0.75) / len(ordered), desc=f"Downloading {label} {MODEL_APPROX[key]}")
        try:
            downloaded = hf_hub_download(
                repo_id=spec["repo"],
                filename=spec["filename"],
                local_dir=str(MODELS_DIR),
                local_dir_use_symlinks=False,
            )
            downloaded_path = Path(downloaded)
            if downloaded_path.resolve() != target.resolve():
                shutil.copy2(downloaded_path, target)
            messages.append(f"✅ {label}: {human_bytes(target.stat().st_size)}")
        except TypeError:
            # Newer huggingface_hub versions removed local_dir_use_symlinks.
            downloaded = hf_hub_download(
                repo_id=spec["repo"],
                filename=spec["filename"],
                local_dir=str(MODELS_DIR),
            )
            downloaded_path = Path(downloaded)
            if downloaded_path.resolve() != target.resolve():
                shutil.copy2(downloaded_path, target)
            messages.append(f"✅ {label}: {human_bytes(target.stat().st_size)}")
        except Exception as exc:
            messages.append(f"❌ {label}: {exc}")
            progress(1.0, desc="Download stopped")
            return "\n".join(messages)

    progress(1.0, desc="Models ready")
    return "\n".join(messages) + "\n\n🎉 All model files are ready."


def nvidia_status() -> str:
    smi = shutil.which("nvidia-smi")
    if not smi:
        return "NVIDIA driver: nvidia-smi not found"
    try:
        cp = subprocess.run(
            [
                smi,
                "--query-gpu=name,memory.total,memory.used,memory.free,driver_version",
                "--format=csv,noheader,nounits",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        line = cp.stdout.strip().splitlines()[0] if cp.stdout.strip() else "unknown"
        parts = [x.strip() for x in line.split(",")]
        if len(parts) >= 5:
            return (
                f"GPU: {parts[0]} | VRAM: {parts[2]} MB used / {parts[1]} MB total "
                f"({parts[3]} MB free) | Driver: {parts[4]}"
            )
        return line
    except Exception as exc:
        return f"Could not query NVIDIA GPU: {exc}"


def engine_status() -> str:
    if not ENGINE.exists():
        return "❌ Engine missing — run INSTALL.bat"
    try:
        cp = subprocess.run(
            [str(ENGINE), "--help"],
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        text = cp.stdout.lower()
        flags = []
        for flag in ("--diffusion-model", "--backend", "--max-vram", "--stream-layers", "--diffusion-fa"):
            flags.append(f"{flag}: {'✅' if flag in text else '⚠️'}")
        return "Engine: ✅ sd-cli.exe\n" + " | ".join(flags)
    except Exception as exc:
        return f"❌ Engine check failed: {exc}"


def full_status() -> str:
    return f"{nvidia_status()}\n{engine_status()}\n\n{models_status_text()}"


def random_seed() -> int:
    return random.randint(0, 2_147_483_647)


def parse_resolution(value: str) -> tuple[int, int]:
    try:
        w, h = value.lower().split("x", 1)
        width, height = int(w), int(h)
    except Exception as exc:
        raise gr.Error(f"Invalid resolution: {value}") from exc
    if width % 64 != 0 or height % 64 != 0:
        raise gr.Error("Width and height must be multiples of 64.")
    return width, height


def ensure_engine() -> None:
    if not ENGINE.exists():
        raise gr.Error("sd-cli.exe is missing. Run INSTALL.bat first.")


def missing_model_keys() -> list[str]:
    return [k for k in MODEL_SPECS if not model_path(k).exists() or model_path(k).stat().st_size < 1024 * 1024]


def save_input(image: Image.Image) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = TEMP_DIR / f"input_{stamp}.png"
    image.convert("RGB").save(path, format="PNG")
    return path


def output_paths(seed: int) -> tuple[Path, Path]:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image = OUTPUTS_DIR / f"kontext_{stamp}_seed{seed}.png"
    log = LOGS_DIR / f"kontext_{stamp}_seed{seed}.log"
    return image, log


def base_command(
    input_path: Path,
    output_path: Path,
    prompt: str,
    width: int,
    height: int,
    steps: int,
    guidance: float,
    seed: int,
) -> list[str]:
    return [
        str(ENGINE),
        "-r", str(input_path),
        "--diffusion-model", str(model_path("diffusion")),
        "--vae", str(model_path("vae")),
        "--clip_l", str(model_path("clip_l")),
        "--t5xxl", str(model_path("t5xxl")),
        "-p", prompt,
        "--cfg-scale", "1.0",
        "--guidance", f"{guidance:.3f}",
        "--sampling-method", "euler",
        "--steps", str(steps),
        "-W", str(width),
        "-H", str(height),
        "--seed", str(seed),
        "--diffusion-fa",
        "--vae-tiling",
        "-o", str(output_path),
        "-v",
    ]


def build_fast_command(*args: Any) -> list[str]:
    # Keep text encoders and VAE compute on CPU, leave quantized diffusion on CUDA.
    cmd = base_command(*args)
    cmd += [
        "--backend", "te=cpu,vae=cpu,diffusion=cuda0",
        "--max-vram", "-0.8",
    ]
    return cmd


def build_streaming_command(*args: Any) -> list[str]:
    # Maximum compatibility fallback: keep parameters in RAM and stream layers to CUDA.
    cmd = base_command(*args)
    cmd += [
        "--backend", "te=cpu,vae=cpu,diffusion=cuda0",
        "--offload-to-cpu",
        "--max-vram", "-1",
        "--stream-layers",
    ]
    return cmd


def execute(cmd: list[str], log_path: Path) -> tuple[int, str]:
    env = os.environ.copy()
    env["PATH"] = str(ENGINE.parent) + os.pathsep + env.get("PATH", "")
    tail: deque[str] = deque(maxlen=120)

    creationflags = 0
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    with log_path.open("a", encoding="utf-8", errors="replace") as log_file:
        log_file.write("\nCOMMAND:\n" + subprocess.list2cmdline(cmd) + "\n\n")
        log_file.flush()
        process = subprocess.Popen(
            cmd,
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            creationflags=creationflags,
        )
        assert process.stdout is not None
        for line in process.stdout:
            log_file.write(line)
            log_file.flush()
            tail.append(line.rstrip())
        code = process.wait()

    return code, "\n".join(tail)


def looks_like_oom(text: str) -> bool:
    t = text.lower()
    needles = (
        "out of memory",
        "cuda error",
        "cuda malloc",
        "failed to allocate",
        "ggml_backend_cuda_buffer_type_alloc_buffer",
        "not enough memory",
    )
    return any(n in t for n in needles)


def generate(
    image: Image.Image | None,
    prompt: str,
    resolution: str,
    steps: int,
    guidance: float,
    seed: int,
    memory_mode: str,
    progress=gr.Progress(),
):
    if image is None:
        raise gr.Error("Upload an input image first.")
    if not prompt or not prompt.strip():
        raise gr.Error("Write an edit instruction.")

    ensure_engine()
    missing_before = missing_model_keys()
    if missing_before:
        progress(0.01, desc="First run: downloading required model files")
        download_report = download_models(progress)
        missing_after = missing_model_keys()
        if missing_after:
            raise gr.Error(
                "Automatic model download did not finish. You can press 'Download / check models' to resume.\n\n"
                + download_report
            )

    width, height = parse_resolution(resolution)
    steps = int(steps)
    seed = int(seed)
    guidance = float(guidance)

    if steps < 1 or steps > 50:
        raise gr.Error("Steps must be between 1 and 50.")

    if not _generation_lock.acquire(blocking=False):
        raise gr.Error("A generation is already running. GTX 1070 can only handle one job at a time.")

    input_path = save_input(image)
    out_path, log_path = output_paths(seed)

    try:
        progress(0.03, desc="Preparing FLUX Kontext")
        common_args = (input_path, out_path, prompt.strip(), width, height, steps, guidance, seed)

        if memory_mode.startswith("Ultra"):
            cmd = build_streaming_command(*common_args)
            mode_used = "Ultra Low VRAM / streaming"
        else:
            cmd = build_fast_command(*common_args)
            mode_used = "GTX 1070 balanced"

        progress(0.08, desc=f"Running {mode_used}")
        code, tail = execute(cmd, log_path)

        # Automatic OOM recovery: retry once with layer streaming.
        retried = False
        if code != 0 and not memory_mode.startswith("Ultra") and looks_like_oom(tail):
            retried = True
            with log_path.open("a", encoding="utf-8") as f:
                f.write("\n\n=== AUTOMATIC LOW-VRAM RETRY ===\n")
            if out_path.exists():
                out_path.unlink(missing_ok=True)
            progress(0.25, desc="VRAM was tight — retrying with RAM streaming")
            code, tail = execute(build_streaming_command(*common_args), log_path)
            mode_used = "Ultra Low VRAM / automatic fallback"

        if code != 0 or not out_path.exists():
            short_log = tail[-6000:] if tail else "No log output was captured."
            raise gr.Error(
                "Generation failed. The full log is in the logs folder.\n\n"
                + short_log[-1800:]
            )

        progress(1.0, desc="Done")
        result = Image.open(out_path).convert("RGB")
        status = (
            f"✅ Done | {width}×{height} | {steps} steps | guidance {guidance:g} | "
            f"seed {seed} | mode: {mode_used}"
        )
        if retried:
            status += "\n🛟 Automatic low-VRAM fallback was used."
        return result, str(out_path), status, tail[-6000:]
    finally:
        _generation_lock.release()
        try:
            input_path.unlink(missing_ok=True)
        except Exception:
            pass


CSS = r"""
:root { --app-radius: 18px; }
.gradio-container { max-width: 1220px !important; margin: 0 auto !important; }
.hero {
  border-radius: 22px;
  padding: 22px 24px;
  margin-bottom: 14px;
  background: linear-gradient(135deg, rgba(98,84,255,.16), rgba(0,190,255,.08));
  border: 1px solid rgba(145,145,255,.22);
}
.hero h1 { margin: 0 0 5px 0 !important; font-size: 30px !important; }
.hero p { opacity: .82; margin: 0 !important; }
.card { border-radius: var(--app-radius) !important; }
#generate-btn { min-height: 48px; font-size: 16px; font-weight: 700; }
.statusbox textarea, .logbox textarea { font-family: ui-monospace, SFMono-Regular, Consolas, monospace !important; }
.footer-note { opacity: .72; font-size: 12px; }
"""

with gr.Blocks(
    title="FLUX Kontext GTX1070",
    theme=gr.themes.Soft(primary_hue="indigo", secondary_hue="cyan"),
    css=CSS,
) as demo:
    gr.HTML(
        """
        <div class="hero">
          <h1>✨ FLUX.1 Kontext — GTX 1070 Portable</h1>
          <p>Q3_K_S · native CUDA engine · Gradio UI · no ComfyUI · local files only</p>
        </div>
        """
    )

    with gr.Row(equal_height=True):
        with gr.Column(scale=1, elem_classes=["card"]):
            input_image = gr.Image(type="pil", label="Source image", height=430)
            prompt = gr.Textbox(
                label="Edit instruction",
                placeholder="Example: Change the background to a modern Ukrainian hospital reception, keep the person unchanged...",
                lines=4,
            )

            with gr.Row():
                resolution = gr.Dropdown(
                    choices=RESOLUTIONS,
                    value=DEFAULTS.get("resolution", "512x512"),
                    label="Resolution",
                    allow_custom_value=False,
                )
                steps = gr.Slider(4, 30, value=DEFAULTS.get("steps", 12), step=1, label="Steps")

            with gr.Row():
                guidance = gr.Slider(1.0, 5.0, value=DEFAULTS.get("guidance", 2.5), step=0.1, label="Guidance")
                seed = gr.Number(value=DEFAULTS.get("seed", 42), precision=0, label="Seed")
                dice = gr.Button("🎲", min_width=55)

            memory_mode = gr.Radio(
                ["GTX 1070 Balanced (recommended)", "Ultra Low VRAM / RAM streaming"],
                value="GTX 1070 Balanced (recommended)",
                label="Memory mode",
            )

            generate_btn = gr.Button("✨ GENERATE EDIT", variant="primary", elem_id="generate-btn")

        with gr.Column(scale=1, elem_classes=["card"]):
            output_image = gr.Image(type="pil", label="Result", height=430)
            output_file = gr.File(label="Saved PNG")
            gen_status = gr.Textbox(label="Generation status", interactive=False, lines=2)

            with gr.Accordion("Models & system", open=True):
                status = gr.Textbox(
                    value=full_status(),
                    label="Status",
                    lines=8,
                    interactive=False,
                    elem_classes=["statusbox"],
                )
                with gr.Row():
                    download_btn = gr.Button("⬇️ Download / check models", variant="secondary")
                    refresh_btn = gr.Button("↻ Refresh status")

            with gr.Accordion("Engine log", open=False):
                run_log = gr.Textbox(label="Last output", lines=16, interactive=False, elem_classes=["logbox"])

    gr.HTML(
        """
        <div class="footer-note">
          First model download is large (~15.6 GB total). Files are cached inside this folder.
          FLUX.1 Kontext dev remains subject to its upstream license.
        </div>
        """
    )

    dice.click(fn=random_seed, outputs=seed, queue=False)
    refresh_btn.click(fn=full_status, outputs=status, queue=False)
    download_btn.click(fn=download_models, outputs=status)
    generate_btn.click(
        fn=generate,
        inputs=[input_image, prompt, resolution, steps, guidance, seed, memory_mode],
        outputs=[output_image, output_file, gen_status, run_log],
    )

demo.queue(default_concurrency_limit=1, max_size=4)
demo.launch(
    server_name=CONFIG.get("host", "127.0.0.1"),
    server_port=int(CONFIG.get("port", 7860)),
    inbrowser=True,
    show_error=True,
)
