# FLUX Kontext GTX 1070

> A portable Windows Gradio interface for running **FLUX.1 Kontext** image editing with a **GGUF Q3_K_S** model on low-VRAM NVIDIA GPUs such as the **GeForce GTX 1070 8 GB**.

<p align="center">
  <strong>FLUX.1 Kontext · GGUF · CUDA · stable-diffusion.cpp · Gradio</strong>
</p>

---

## Overview

**FLUX Kontext GTX 1070** is a lightweight, portable Windows application designed to make FLUX.1 Kontext image editing practical on older or memory-constrained NVIDIA GPUs.

The project provides a simple browser-based **Gradio interface** while using **stable-diffusion.cpp** as the inference backend.

The default configuration is optimized specifically for GPUs around the **8 GB VRAM** range.

Instead of requiring ComfyUI, a full Python AI stack, manual model setup, or complicated node graphs, the application provides a simple workflow:

```text
Upload image
    ↓
Write edit instruction
    ↓
Choose resolution / seed / steps
    ↓
Generate
    ↓
Save result
```

The application automatically manages:

* portable Python runtime;
* Gradio web interface;
* model downloads;
* CUDA backend;
* FLUX Kontext GGUF model;
* text encoders;
* VAE;
* low-VRAM execution;
* automatic CUDA OOM fallback;
* output storage;
* inference logs.

---

# Features

## FLUX.1 Kontext Image Editing

Use natural-language instructions to modify an existing image.

Example prompts:

```text
Replace the background with a modern Ukrainian hospital reception.
```

```text
Change the jacket to a white laboratory coat.
```

```text
Make the lighting look like natural daylight.
```

```text
Extend the image so the person is visible down to the waist.
```

```text
Change the environment to a rainy cyberpunk city at night.
```

FLUX Kontext attempts to preserve the original image structure and identity while applying the requested transformation.

---

## Optimized for Low-VRAM NVIDIA GPUs

The project was created around hardware such as:

```text
NVIDIA GeForce GTX 1070
VRAM: 8 GB
Architecture: Pascal
CUDA Compute Capability: 6.1
```

It can also work with newer NVIDIA GPUs.

The application minimizes VRAM consumption by keeping large model components in system RAM when possible.

---

## GGUF Quantized FLUX Transformer

The default diffusion model is:

```text
FLUX.1 Kontext
Quantization: Q3_K_S
Approximate size: 5.23 GB
```

GGUF quantization significantly reduces memory requirements compared with a full FP16 transformer.

---

## Gradio Web Interface

No ComfyUI node graph is required.

The interface provides:

* source image upload;
* edit instruction input;
* resolution selector;
* inference steps;
* guidance control;
* seed control;
* random seed generation;
* memory mode selection;
* model status;
* GPU information;
* model downloader;
* inference logs;
* resulting image preview;
* PNG output download.

The interface is available locally at:

```text
http://127.0.0.1:7860
```

---

# Architecture

```mermaid
flowchart TD

    USER[User Browser]

    UI[Gradio Web Interface]

    APP[app.py]

    ENGINE[stable-diffusion.cpp]

    CUDA[NVIDIA CUDA]

    GPU[GPU<br/>GTX 1070 8 GB]

    RAM[System RAM]

    FLUX[FLUX Kontext<br/>Q3_K_S GGUF]

    T5[T5-XXL]

    CLIP[CLIP-L]

    VAE[FLUX VAE]

    OUT[PNG Output]

    USER --> UI
    UI --> APP
    APP --> ENGINE

    FLUX --> ENGINE
    T5 --> RAM
    CLIP --> RAM
    VAE --> RAM

    ENGINE --> CUDA
    CUDA --> GPU

    RAM <--> ENGINE

    ENGINE --> OUT
    OUT --> UI
```

---

# Why stable-diffusion.cpp?

Running FLUX Kontext through a conventional PyTorch/Diffusers pipeline can require a large amount of VRAM and system memory.

A complete FLUX pipeline may contain:

```text
FLUX Transformer
T5-XXL
CLIP-L
VAE
```

Even when the diffusion transformer itself is quantized, loading every component directly into GPU memory can exceed the available VRAM on an 8 GB GPU.

This project therefore uses:

```text
stable-diffusion.cpp
```

as the inference engine.

This provides several advantages:

* GGUF model support;
* CUDA acceleration;
* lower runtime overhead;
* CPU offloading;
* layer streaming;
* reduced dependency footprint;
* easier portable deployment.

---

# Memory Architecture

The default configuration follows this strategy:

```text
                 SYSTEM RAM
                     │
          ┌──────────┼──────────┐
          │          │          │
        T5-XXL     CLIP-L       VAE
          │          │          │
          └──────────┼──────────┘
                     │
                     ▼
            stable-diffusion.cpp
                     │
                     ▼
              FLUX Q3_K_S
                     │
                     ▼
               NVIDIA CUDA
                     │
                     ▼
              GTX 1070 8 GB
```

This prevents the large text encoders from unnecessarily occupying GPU memory.

---

# Automatic Low-VRAM Fallback

The application includes an automatic fallback system.

Normal execution:

```mermaid
flowchart LR

    A[Generate] --> B[Balanced GPU Mode]

    B --> C{CUDA OOM?}

    C -->|No| D[Return Image]

    C -->|Yes| E[Enable Streaming Mode]

    E --> F[Retry Generation]

    F --> D
```

If CUDA runs out of memory, the application can retry using a more aggressive low-VRAM configuration.

This allows the diffusion model to stream model layers between RAM and GPU instead of keeping everything resident in VRAM.

---

# Memory Modes

## GTX 1070 Balanced

Recommended default.

Designed for approximately:

```text
8 GB VRAM
16-32+ GB system RAM
```

Characteristics:

* diffusion model runs primarily on GPU;
* text encoders remain in system memory where possible;
* VAE may be offloaded;
* Flash Attention is enabled when supported;
* good compromise between speed and memory usage.

Recommended for:

```text
GTX 1070 8 GB
GTX 1080 8 GB
RTX 2060 Super 8 GB
RTX 2070 8 GB
RTX 3060 12 GB
```

---

## Ultra Low VRAM / Streaming

Fallback mode for GPUs with very limited available VRAM.

Characteristics:

* diffusion layers may be streamed from system RAM;
* reduced peak VRAM usage;
* significantly slower inference;
* useful when Balanced mode causes CUDA OOM errors.

Recommended when:

```text
CUDA out of memory
```

appears during generation.

---

# Resolution Presets

The interface provides several image sizes.

```text
512 × 512
640 × 640
768 × 768
768 × 1024
1024 × 768
1024 × 1024
```

For an 8 GB GTX 1070, start with:

```text
512 × 512
```

or:

```text
640 × 640
```

Higher resolutions require more VRAM and significantly increase generation time.

---

# Recommended GTX 1070 Settings

Recommended starting configuration:

```text
Resolution:      512 × 512
Steps:           12
Guidance:        2.5
CFG Scale:       1.0
Seed:            Random
Memory Mode:     GTX 1070 Balanced
```

Once the pipeline is confirmed stable, try:

```text
640 × 640
```

and then:

```text
768 × 768
```

---

# Project Structure

```text
FLUX-Kontext-GTX1070/
│
├── INSTALL.bat
├── START.bat
│
├── app.py
├── check_env.py
├── config.json
├── requirements.txt
│
├── README.md
├── README_UA.md
├── VERSION.txt
│
├── models/
│   ├── flux/
│   ├── clip/
│   ├── t5/
│   └── vae/
│
├── outputs/
│
├── logs/
│
├── cache/
│
├── temp/
│
└── runtime/
    ├── python/
    ├── uv/
    └── stable-diffusion.cpp/
```

---

# Installation

## Requirements

### Operating System

Recommended:

```text
Windows 10 64-bit
Windows 11 64-bit
```

---

### GPU

An NVIDIA GPU with CUDA support is required for GPU acceleration.

Recommended minimum:

```text
NVIDIA GTX 10-series or newer
```

Primary development target:

```text
GTX 1070 8 GB
```

---

### System RAM

Recommended:

```text
16 GB minimum
32 GB recommended
```

Because several model components may remain in CPU memory, additional RAM can significantly improve stability.

---

### Storage

Allow approximately:

```text
20-25 GB
```

for:

* application files;
* portable runtime;
* FLUX model;
* T5;
* CLIP;
* VAE;
* caches;
* generated images.

More space is recommended if multiple models are stored.

---

# Portable Installation

Extract the archive.

For example:

```text
D:\AI\FLUX-Kontext-GTX1070
```

Avoid deeply nested directories.

Recommended:

```text
D:\AI\FLUX-Kontext-GTX1070
```

Avoid paths such as:

```text
C:\Users\User\Desktop\Random Folder\AI Stuff\New Folder 7\FLUX...
```

---

## Step 1 — Run INSTALL.bat

Double-click:

```text
INSTALL.bat
```

The installer prepares the local application environment.

No global Python installation should be required.

The installer can automatically configure:

```text
Portable Python
        │
        ▼
Python virtual environment
        │
        ▼
Gradio dependencies
        │
        ▼
stable-diffusion.cpp
        │
        ▼
CUDA runtime
```

---

## Step 2 — Start the Application

After installation, run:

```text
START.bat
```

The application will launch the local Gradio server.

Open:

```text
http://127.0.0.1:7860
```

Normally the browser will open automatically.

---

# Model Downloads

The application can automatically download the required models.

Typical model set:

| Component           | Purpose                     |
| ------------------- | --------------------------- |
| FLUX Kontext Q3_K_S | Diffusion transformer       |
| T5-XXL              | Text encoder                |
| CLIP-L              | Text/image representation   |
| FLUX VAE            | Image encoding and decoding |

Approximate total model storage:

```text
15-16+ GB
```

depending on model versions and formats.

---

# Hugging Face Access

Some upstream model repositories may require accepting their license terms on Hugging Face.

If a model download returns an authorization error:

```text
401 Unauthorized
```

or:

```text
403 Forbidden
```

visit the corresponding Hugging Face repository and accept the model terms.

Then authenticate locally if necessary.

The application should never require your Hugging Face password.

Use an access token when authentication is required.

---

# Usage

## 1. Upload an Image

Use:

```text
Source Image
```

Supported formats normally include:

```text
PNG
JPEG
WEBP
```

---

## 2. Enter an Edit Instruction

FLUX Kontext performs best with clear, direct instructions.

Good:

```text
Replace the background with a modern laboratory while keeping the person unchanged.
```

Good:

```text
Change the black jacket into a white medical laboratory coat.
```

Good:

```text
Extend the image vertically so the person is visible down to the waist.
```

Less useful:

```text
Make it better.
```

Specific instructions generally produce more predictable results.

---

# Prompting Tips

## Preserve the Subject

Use phrases such as:

```text
Keep the person's face unchanged.
```

```text
Preserve the identity of the subject.
```

```text
Keep the original pose and facial features.
```

---

## Background Replacement

Example:

```text
Replace the background with a modern hospital reception area.
Keep the person, facial features, pose, hairstyle, and clothing unchanged.
Use realistic natural lighting.
```

---

## Clothing Change

Example:

```text
Replace the current jacket with a white laboratory coat.
Keep the person's identity, face, body position, and background unchanged.
Make the clothing photorealistic.
```

---

## Lighting Change

Example:

```text
Change the lighting to soft natural daylight.
Preserve the face, clothing, composition, and background.
```

---

## Image Extension

Example:

```text
Extend the image downward so the person is visible from the head to the waist.
Preserve the original body proportions, clothing, lighting, and background.
```

---

# Seed

The seed controls the random generation state.

Using the same:

```text
image
prompt
resolution
steps
seed
```

may produce a similar or reproducible result.

Use:

```text
Random Seed
```

when exploring different variations.

Use a fixed seed when refining a specific result.

---

# Inference Steps

More steps may improve detail but also increase generation time.

Suggested range:

```text
8-20 steps
```

Recommended starting point:

```text
12 steps
```

For quick testing:

```text
6-8 steps
```

For higher-quality experiments:

```text
15-20 steps
```

Increasing steps does not always produce a better edit.

---

# Guidance

The interface exposes guidance control for prompt adherence.

Recommended starting value:

```text
2.5
```

Too much guidance may cause:

* excessive image changes;
* unnatural contrast;
* reduced subject preservation;
* artifacts.

---

# CFG Scale

FLUX Kontext behaves differently from older Stable Diffusion pipelines.

Recommended:

```text
CFG Scale = 1.0
```

Changing CFG unnecessarily may reduce output quality.

---

# Output Files

Generated images are automatically stored in:

```text
outputs/
```

Example:

```text
outputs/
└── flux_kontext_2026-08-28_174530_seed_349274.png
```

This allows generated images to remain available even after closing the browser.

---

# Logs

Runtime information is written to:

```text
logs/
```

Logs are useful for diagnosing:

* CUDA errors;
* missing models;
* corrupted downloads;
* invalid paths;
* VRAM exhaustion;
* stable-diffusion.cpp startup problems.

When reporting a bug, include the relevant log file.

---

# Configuration

Application settings are stored in:

```text
config.json
```

Typical configuration categories include:

```json
{
  "server": {
    "host": "127.0.0.1",
    "port": 7860
  },
  "generation": {
    "default_resolution": "512x512",
    "default_steps": 12,
    "default_guidance": 2.5,
    "default_cfg_scale": 1.0
  },
  "memory": {
    "default_mode": "balanced",
    "auto_low_vram_fallback": true
  }
}
```

The actual available settings may depend on the application version.

---

# GPU Memory Strategy

A simplified memory model looks like this:

```mermaid
flowchart TB

    RAM[System RAM]

    GPU[GPU VRAM]

    T5[T5-XXL]
    CLIP[CLIP]
    VAE[VAE]

    GGUF[FLUX Kontext Q3_K_S]

    T5 --> RAM
    CLIP --> RAM
    VAE --> RAM

    GGUF --> GPU

    RAM <--> GPU
```

The goal is to reserve GPU memory primarily for the components that benefit most from CUDA acceleration.

---

# GTX 1070 Performance Expectations

The GTX 1070 is a Pascal-generation GPU and is significantly slower than modern RTX hardware.

FLUX Kontext inference is computationally expensive.

Generation speed depends heavily on:

```text
resolution
number of steps
memory mode
available RAM
GPU clock
driver version
model quantization
```

A GTX 1070 should therefore be considered a **compatibility target**, not a high-performance target.

Expect higher resolutions to take significantly longer.

---

# Recommended Workflow

For a new edit:

```mermaid
flowchart TD

    A[Upload image]

    B[512 × 512]

    C[8-12 steps]

    D[Generate]

    E{Good composition?}

    F[Increase resolution]

    G[Refine prompt]

    H[Final generation]

    A --> B
    B --> C
    C --> D

    D --> E

    E -->|No| G
    G --> D

    E -->|Yes| F
    F --> H
```

This prevents wasting long inference runs on a prompt that has not yet been validated.

---

# Troubleshooting

## CUDA Out of Memory

Example:

```text
CUDA out of memory
```

Solutions:

1. switch to:

```text
Ultra Low VRAM / Streaming
```

2. reduce resolution;

3. close other GPU applications;

4. reduce inference steps if necessary;

5. restart the application to clear GPU memory.

Try:

```text
512 × 512
```

before attempting larger resolutions.

---

## NVIDIA Driver Not Detected

Run:

```bat
nvidia-smi
```

If Windows cannot find the command or the GPU is missing, install or update the NVIDIA driver.

---

## Browser Does Not Open

Open manually:

```text
http://127.0.0.1:7860
```

---

## Port 7860 Is Already Used

Another Gradio application may already be running.

Close it or change the port in:

```text
config.json
```

---

## Model Download Failed

Possible causes:

* unstable network connection;
* Hugging Face authorization;
* insufficient disk space;
* antivirus blocking temporary files.

Run the download again.

Most Hugging Face downloads support resuming partially downloaded files.

---

## Generation Is Extremely Slow

Possible reasons:

* streaming mode enabled;
* high resolution;
* insufficient system RAM;
* GPU thermal throttling;
* other applications using GPU resources.

Check:

```bat
nvidia-smi
```

and Windows Task Manager.

---

## Black or Corrupted Output

Try:

```text
512 × 512
12 steps
CFG 1.0
Guidance 2.5
```

Then restart the application.

Also confirm that all model files were completely downloaded.

---

# Security

The Gradio server binds by default to:

```text
127.0.0.1
```

This means it is accessible only from the local computer.

Do not change the host to:

```text
0.0.0.0
```

unless you understand the security implications of exposing the application to your local network.

---

# Privacy

All inference is performed locally once the required models have been downloaded.

Your source images and generated images are not intentionally uploaded to an external inference API by this project.

Network access is normally required only for:

* downloading application dependencies;
* downloading model files;
* checking remote resources.

---

# Updating

Because the project uses a portable runtime, upgrading can be performed without modifying your system-wide Python installation.

Recommended update procedure:

```text
Backup:
outputs/
config.json
```

Then replace the application files with the newer release.

Model files usually do not need to be downloaded again unless the required model version changes.

---

# Development

## Running from Source

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/FLUX-Kontext-GTX1070.git
cd FLUX-Kontext-GTX1070
```

Install the environment:

```bat
INSTALL.bat
```

Launch:

```bat
START.bat
```

---

# Development Architecture

```mermaid
flowchart LR

    Gradio[Gradio UI]

    Python[Python Controller]

    Models[Model Manager]

    Engine[Inference Engine]

    SDCPP[stable-diffusion.cpp]

    CUDA[CUDA]

    Files[Output Manager]

    Gradio --> Python

    Python --> Models
    Python --> Engine

    Engine --> SDCPP
    SDCPP --> CUDA

    Python --> Files
```

---

# Component Responsibilities

## `app.py`

Main application controller.

Responsibilities:

* build Gradio interface;
* validate user input;
* manage generation parameters;
* invoke inference backend;
* handle low-VRAM fallback;
* save generated images;
* expose status information.

---

## `INSTALL.bat`

Portable environment bootstrapper.

Responsibilities:

* create runtime directories;
* install portable Python;
* install Python packages;
* obtain inference backend;
* prepare CUDA runtime;
* verify installation.

---

## `START.bat`

Application launcher.

Responsibilities:

* activate local environment;
* configure runtime paths;
* launch `app.py`.

---

## `check_env.py`

Environment diagnostics.

Checks may include:

```text
Python runtime
Gradio installation
GPU detection
CUDA backend
model paths
disk space
runtime directories
```

---

## `config.json`

Central configuration file.

Allows application defaults to be changed without modifying source code.

---

# Planned Features

Potential future development includes:

* automatic model quantization selector;
* Q2 / Q3 / Q4 model profiles;
* multiple FLUX Kontext models;
* image comparison slider;
* before/after gallery;
* prompt history;
* generation history;
* batch processing;
* drag-and-drop multi-image workflows;
* automatic resolution detection;
* VRAM benchmark;
* GPU auto-profile system;
* automatic optimal memory mode detection;
* tiled decoding controls;
* multiple CUDA device selection;
* Intel CPU optimization;
* model integrity verification;
* resumable installation;
* one-click updater;
* multilingual interface;
* REST API;
* local network mode;
* Windows portable release builder.

---

# Future GPU Profiles

Planned automatic profiles:

```text
4 GB VRAM
6 GB VRAM
8 GB VRAM
12 GB VRAM
16 GB VRAM
24 GB VRAM
```

Example:

```mermaid
flowchart LR

    DETECT[Detect GPU VRAM]

    V4[4-6 GB]
    V8[8 GB]
    V12[12 GB]
    V16[16+ GB]

    STREAM[Streaming]
    BALANCED[Balanced]
    FAST[GPU Optimized]
    FULL[High Performance]

    DETECT --> V4
    DETECT --> V8
    DETECT --> V12
    DETECT --> V16

    V4 --> STREAM
    V8 --> BALANCED
    V12 --> FAST
    V16 --> FULL
```

---

# Design Goals

The project follows several principles.

## Simple

The user should not need to understand:

```text
PyTorch
Diffusers
CUDA memory management
GGUF internals
ComfyUI nodes
model component loading
```

to edit an image.

---

## Portable

The application should avoid modifying the host system whenever practical.

Everything should remain inside the project directory.

---

## Low-VRAM Friendly

Older GPUs should remain useful for modern local AI workloads whenever technically possible.

---

## Transparent

Generation logs and model paths should remain accessible to the user.

No hidden cloud inference.

---

## Offline-Friendly

After installation and model download, normal generation should be possible locally.

---

# Known Limitations

FLUX Kontext is a large generative model.

Quantization and memory offloading make it possible to run on limited hardware, but they do not make the workload computationally inexpensive.

Expected limitations include:

* slower inference on Pascal GPUs;
* high system RAM usage;
* long generation times at 1024×1024;
* possible quality differences caused by aggressive quantization;
* some edit prompts may require several attempts;
* GGUF/backend compatibility depends on upstream projects.

---

# Model Licensing

This repository does **not** claim ownership of FLUX.1 Kontext or any associated model weights.

Users are responsible for reviewing and complying with the license terms of every model they download.

Model files should not be redistributed through this repository unless their respective licenses explicitly allow redistribution.

---

# Third-Party Projects

This application is built around several excellent open-source technologies.

Notable dependencies include:

### FLUX.1 Kontext

Developed by **Black Forest Labs**.

Provides the underlying image-editing model architecture.

---

### stable-diffusion.cpp

A C/C++ inference implementation supporting several diffusion architectures and GGUF-based model execution.

Used as the primary inference backend.

---

### Gradio

Provides the local browser-based user interface.

---

### Hugging Face

Used as a distribution platform for model files and related resources.

---

# Disclaimer

This project is an independent community project.

It is not affiliated with, endorsed by, or officially supported by:

* Black Forest Labs;
* Hugging Face;
* Gradio;
* NVIDIA;
* stable-diffusion.cpp maintainers.

Product and project names belong to their respective owners.

---

# Contributing

Contributions are welcome.

Useful contribution areas include:

* GTX 10-series optimization;
* memory profiling;
* additional GGUF quantizations;
* installer reliability;
* UI improvements;
* GPU compatibility testing;
* documentation;
* Windows packaging;
* bug fixes.

Suggested workflow:

```bash
git checkout -b feature/my-feature
```

Commit:

```bash
git commit -m "Add: my feature"
```

Push:

```bash
git push origin feature/my-feature
```

Then open a pull request.

---

# Bug Reports

When reporting a problem, include:

```text
Windows version:
GPU:
VRAM:
NVIDIA driver:
System RAM:
Resolution:
Steps:
Memory mode:
Application version:
```

Also include the relevant file from:

```text
logs/
```

Please remove personal information from logs before publishing them.

---

# Example Bug Report

```text
GPU:
GTX 1070 8 GB

System RAM:
32 GB

Windows:
Windows 11 64-bit

Resolution:
768 × 768

Steps:
12

Memory Mode:
GTX 1070 Balanced

Problem:
CUDA out of memory after text encoding.

Fallback:
Streaming mode successfully generated the image.
```

---

# Repository Philosophy

Modern AI software frequently assumes access to expensive hardware.

This project explores a different idea:

> **Useful local AI should remain accessible on hardware people already own.**

A GTX 1070 is no longer a modern AI accelerator, but with quantization, CPU offloading, GGUF, and careful memory management, it can still run workloads that would otherwise appear impossible for an 8 GB Pascal GPU.

That is the purpose of this project.

---

# Quick Start

```text
Download repository
        ↓
Run INSTALL.bat
        ↓
Run START.bat
        ↓
Open http://127.0.0.1:7860
        ↓
Upload image
        ↓
Enter edit instruction
        ↓
Generate
```

---

# Recommended First Test

Use:

```text
Resolution: 512 × 512
Steps: 12
Guidance: 2.5
CFG: 1.0
Memory Mode: GTX 1070 Balanced
```

Prompt:

```text
Change the background to a modern professional photography studio.
Keep the person, facial features, hairstyle, pose, and clothing unchanged.
Use realistic natural lighting.
```

If generation succeeds, gradually increase resolution.

---

# License

The source code of this repository may be distributed under the license included in:

```text
LICENSE
```

Third-party software and AI models retain their own licenses.

Always review upstream licenses before redistributing binaries or model files.

---

<p align="center">
  <strong>FLUX Kontext GTX 1070</strong>
</p>

<p align="center">
  Local AI image editing for hardware that refuses to retire.
</p>

<p align="center">
  ⚡ FLUX · GGUF · CUDA · Gradio · Low VRAM
</p>
# FLUX-Kontext-GTX-1070
