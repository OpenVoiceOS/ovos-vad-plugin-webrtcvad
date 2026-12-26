# Use from Python
<!-- agent-hint
covers: how to build the engine, its members, a loop over a WAV file
source: ovos_vad_plugin_webrtcvad/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: how-it-works.md, ../README.md
-->

This page is for a program that calls the engine without the listener.

## Build the engine

The class is `WebRTCVAD(config=None, sample_rate=None)`.

- `config` is a dictionary with the [configuration keys](../README.md#configuration) of the plugin.
- `sample_rate` is in Hz. Without it, the engine reads `listener.sample_rate` from the OpenVoiceOS configuration, or uses 16000.

You can also build it through ovos-plugin-manager, with the entry point name:

```python
from ovos_plugin_manager.vad import OVOSVADFactory

vad = OVOSVADFactory.create({
    "module": "ovos-vad-plugin-webrtcvad",
    "ovos-vad-plugin-webrtcvad": {"vad_mode": 1},
})
```

## Members

| Member | What it is |
| :--- | :--- |
| `is_silence(chunk)` | Processes a chunk of bytes. Returns `True` in the silence state and `False` in the speech state. |
| `reset()` | Empties the window and sets the silence state. |
| `extract_speech(audio)` | A method of the base class. Returns the bytes of the first speech segment, or `None`. |
| `is_speech` | The class of the last frame, from the WebRTC VAD. |
| `triggered` | `True` in the speech state. |

The engine keeps its state between calls. Call `reset()` before you give it audio from another recording.

`extract_speech` returns `None` when it finds no speech. It also returns `None` when the audio ends before the method detects the end of the speech. Its result [starts after the start of the speech](how-it-works.md#trimmed-audio-starts-late).

## Read a WAV file

The file must be 16-bit mono PCM, at 8000, 16000, 32000 or 48000 Hz. The repository has such a file in `test/fixtures/command.wav`. The program prints the time of each frame at which the state changes.

```python
import wave

from ovos_vad_plugin_webrtcvad import WebRTCVAD

with wave.open("test/fixtures/command.wav", "rb") as wav:
    rate = wav.getframerate()
    vad = WebRTCVAD(sample_rate=rate)
    samples = rate * 30 // 1000  # samples in one 30 ms frame
    position_ms = 0
    silent = True
    while chunk := wav.readframes(samples):
        if vad.is_silence(chunk) != silent:
            silent = not silent
            print(position_ms, "silence" if silent else "speech")
        position_ms += 30
```

---

[← Prev](how-it-works.md) · [Home](index.md)
