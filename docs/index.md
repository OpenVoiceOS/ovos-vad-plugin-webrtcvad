# ovos-vad-plugin-webrtcvad documentation
<!-- agent-hint
covers: the reading order of the pages
source: ovos_vad_plugin_webrtcvad/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This plugin tells the OpenVoiceOS listener when a person speaks.

With the default settings, the plugin needs 9 speech frames in a window of 10 frames: 270 ms of speech.

## Quickstart

The [README](../README.md) has the install command, the configuration block and a first Python example.

## Pages

| Page | What you get there |
| :--- | :--- |
| [How the plugin decides](how-it-works.md) | Why speech and silence start late, how to tune the delays, and what the listener does with the answers. |
| [Use from Python](python.md) | How to build the engine, call it, and run it over a WAV file. |
