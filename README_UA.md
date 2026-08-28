# FLUX-Kontext-GTX1070 — коротка інструкція

Це portable-збірка **FLUX.1 Kontext dev Q3_K_S** для Windows з простим **Gradio** інтерфейсом. ComfyUI не потрібен.

## Запуск

1. Розпакуй ZIP у папку без системних обмежень, наприклад `D:\AI\FLUX-Kontext-GTX1070`.
2. Запусти **`INSTALL.bat`** один раз.
3. Після завершення запусти **`START.bat`**.
4. Відкриється `http://127.0.0.1:7860`.
5. Завантаж фото → введи команду редагування → обери Resolution / Steps / Guidance / Seed → **GENERATE EDIT**. Якщо моделей ще немає, програма автоматично почне їх завантаження (~15.6 GB).
6. Кнопка **Download / check models** дозволяє завантажити/докачати моделі окремо ще до генерації.

## Стартові параметри для GTX 1070 8 GB

- Resolution: **512×512**
- Steps: **12**
- Guidance: **2.5**
- Memory mode: **GTX 1070 Balanced**

Якщо не вистачить VRAM, програма сама спробує повторити генерацію в режимі **RAM streaming**. Можна також одразу вибрати `Ultra Low VRAM / RAM streaming` вручну.

## Що де лежить

- `models` — моделі
- `outputs` — готові картинки
- `logs` — детальні логи движка
- `cache` — кеш завантажень
- `runtime` — portable Python та CUDA-движок

## Важливо

T5-XXL навмисно працює через CPU/RAM, щоб не забивати 8 GB VRAM. Через це старт генерації/обробка prompt може бути повільною. Основний FLUX Kontext Q3_K_S працює через CUDA на NVIDIA GPU.

Модель FLUX.1 Kontext dev має власну upstream ліцензію (FLUX.1 dev non-commercial license). Ця збірка її не змінює.
