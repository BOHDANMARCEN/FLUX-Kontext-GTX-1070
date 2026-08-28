# FLUX-Kontext-GTX1070 Portable

A small Windows portable launcher for **FLUX.1 Kontext dev Q3_K_S** with a normal **Gradio** web interface and **stable-diffusion.cpp CUDA** inference. It is designed around older NVIDIA Pascal cards such as the GTX 1070 8 GB and deliberately avoids ComfyUI and PyTorch/Diffusers at runtime.

## What is included

```text
FLUX-Kontext-GTX1070/
├─ INSTALL.bat          # one-time local install
├─ START.bat            # launches Gradio
├─ app.py               # UI + model downloader + sd.cpp wrapper
├─ check_env.py         # engine / NVIDIA sanity check
├─ config.json          # model and UI defaults
├─ requirements.txt
├─ models/              # downloaded weights
├─ outputs/             # generated PNG files
├─ logs/                # sd-cli logs
├─ cache/               # local Hugging Face cache
├─ temp/                # temporary reference images
└─ runtime/             # local Python + stable-diffusion.cpp
```

## First run

1. Extract the ZIP to a normal writable folder, for example `D:\AI\FLUX-Kontext-GTX1070`.
2. Double-click **`INSTALL.bat`**.
3. When installation finishes, double-click **`START.bat`**.
4. A browser opens at `http://127.0.0.1:7860`.
5. Upload an image, write the edit instruction, choose resolution / steps / seed, and press **GENERATE EDIT**. On the first generation the app automatically downloads all missing model files.
6. The **Download / check models** button is also available if you want to pre-download or resume them before generating.

No global Python installation is required. The installer downloads its own Python 3.11 environment with `uv` and keeps it under this directory.

## Model files downloaded on first use

| Component | Source | File | Approx. size |
|---|---|---|---:|
| Kontext transformer | `QuantStack/FLUX.1-Kontext-dev-GGUF` | `flux1-kontext-dev-Q3_K_S.gguf` | 5.23 GB |
| CLIP-L | `comfyanonymous/flux_text_encoders` | `clip_l.safetensors` | 246 MB |
| T5-XXL | `comfyanonymous/flux_text_encoders` | `t5xxl_fp16.safetensors` | 9.8 GB |
| VAE | `second-state/FLUX.1-schnell-GGUF` | `ae.safetensors` | 335 MB |

Allow roughly **20–25 GB of free disk space** for models, engine, cache and outputs.

## GTX 1070 memory strategy

Default mode is **GTX 1070 Balanced**:

```text
Reference image ───────┐
Prompt ─> CLIP/T5 ─ CPU/RAM
                      │
                      ▼
            Kontext Q3_K_S ─ CUDA / GTX 1070
                      │
                Flash Attention
                      │
                      ▼
                 VAE ─ CPU/RAM
                      │
                      ▼
                  output.png
```

The app uses:

- `--backend te=cpu,vae=cpu,diffusion=cuda0`
- `--max-vram -0.8` to leave some VRAM headroom
- `--diffusion-fa` to reduce diffusion memory
- `--vae-tiling`
- Kontext-recommended `--cfg-scale 1.0`

If the first attempt fails with a recognizable CUDA out-of-memory error, the app automatically retries with:

- `--offload-to-cpu`
- `--max-vram -1`
- `--stream-layers`

That fallback is slower because transformer blocks are streamed from RAM, but it is much more forgiving on 8 GB cards.

## Recommended settings for GTX 1070

Start here:

- **Resolution:** 512×512
- **Steps:** 10–14
- **Guidance:** 2.5
- **Memory mode:** GTX 1070 Balanced
- Close browsers/games/other GPU-heavy programs before generation.

Then try 640×640 or 768×768. 1024-class outputs are available in the UI but are expected to be substantially slower and may require Ultra Low VRAM mode.

## Portable engine

The installer pins **stable-diffusion.cpp `master-829-0a565f2`** and downloads the Windows **CUDA 12 x64** binary plus its CUDA runtime DLL package from the project's GitHub Releases. Pinning the engine prevents a later CLI flag change from silently breaking this launcher.

## Troubleshooting

### `sd-cli.exe` does not start
Run `INSTALL.bat` again. It re-checks the portable engine. Also update the NVIDIA driver.

### CUDA out of memory
Choose **Ultra Low VRAM / RAM streaming**, lower resolution to 512×512, and close other GPU applications. The Balanced mode also performs one automatic low-VRAM retry when it recognizes an OOM.

### Model download stopped
Press **Download / check models** again. Hugging Face downloads are cached under `cache\huggingface` and normally resume rather than starting from zero.

### Very slow prompt encoding
This is expected: T5-XXL is deliberately kept on CPU to protect the 8 GB VRAM budget. The diffusion pass still runs on CUDA.

### Windows SmartScreen / antivirus warning
The launcher downloads prebuilt open-source `stable-diffusion.cpp` binaries from its official GitHub Releases. If Windows blocks an executable, inspect the downloaded file/source and decide whether to allow it; do not disable system security globally.

## Upstream projects / weights

- stable-diffusion.cpp: https://github.com/leejet/stable-diffusion.cpp
- FLUX.1 Kontext dev: https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev
- Q3_K_S GGUF: https://huggingface.co/QuantStack/FLUX.1-Kontext-dev-GGUF
- FLUX text encoders: https://huggingface.co/comfyanonymous/flux_text_encoders

## License note

This launcher code is merely a local wrapper. The downloaded models keep their own upstream licenses. In particular, **FLUX.1 Kontext dev is distributed under the FLUX.1 dev non-commercial license**; using this launcher does not change or expand those rights.
