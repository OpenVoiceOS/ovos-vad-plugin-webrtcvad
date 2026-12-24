# ovos-vad-plugin-webrtcvad
<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example
source: ovos_vad_plugin_webrtcvad/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This is a voice activity detection (VAD) plugin for [OpenVoiceOS](https://openvoiceos.org). It tells [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) if the microphone audio is speech or silence. It uses the WebRTC VAD through [webrtcvad-wheels](https://pypi.org/project/webrtcvad-wheels/). The plugin has no model file to download, and it needs no network to run.

## Install

```bash
uv pip install --prerelease=allow ovos-vad-plugin-webrtcvad
```

Run the command in the environment that runs OpenVoiceOS. Then restart the listener.

The `--prerelease=allow` option is necessary. The stable release 0.0.1 registers only the `ovos.plugin.VAD` entry point group. The stable ovos-plugin-manager 2.2.0 does not read that group.

## Configuration

Put this block in your `mycroft.conf`. The values of the plugin keys are the defaults.

```json
{
  "listener": {
    "VAD": {
      "module": "ovos-vad-plugin-webrtcvad",
      "ovos-vad-plugin-webrtcvad": {
        "vad_mode": 3,
        "padding_duration_ms": 300,
        "frame_duration_ms": 30,
        "thresh": 0.8
      }
    }
  }
}
```

These keys go in `listener.VAD.ovos-vad-plugin-webrtcvad`:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `vad_mode` | `3` | An integer from 0 to 3. A higher value makes the classifier reject more audio as non-speech. |
| `padding_duration_ms` | `300` | The length of the sliding window, in milliseconds. It must not be less than `frame_duration_ms`. |
| `frame_duration_ms` | `30` | The length of one frame, in milliseconds. Use 10, 20 or 30. |
| `thresh` | `0.8` | The fraction of the window that must be exceeded to change the state. Use a value less than 1. |

The plugin also reads `listener.sample_rate`, with a default of `16000`. The WebRTC VAD accepts 8000, 16000, 32000 and 48000 Hz.

The default configuration of [ovos-config](https://github.com/OpenVoiceOS/ovos-config) selects `ovos-vad-plugin-silero`. It names this plugin as the fallback of `ovos-vad-plugin-precise`. It also sets `fallback_module` of this plugin to `ovos-vad-plugin-noise`. When ovos-plugin-manager cannot load a VAD plugin, it logs `VAD plugin <name> could not be loaded!`. Then it loads the `fallback_module` of that plugin.

## Example

```python
from ovos_vad_plugin_webrtcvad import WebRTCVAD

vad = WebRTCVAD(config={"vad_mode": 3}, sample_rate=16000)
frame = b"\x00" * 960  # 30 ms of 16-bit mono silence at 16000 Hz
print(vad.is_silence(frame))
```

```
True
```

`is_silence` returns the state of the plugin after the chunk. With the default settings, one frame cannot change the state to speech.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [How the plugin decides](docs/how-it-works.md) | Frames, the sliding window, the delays, and the calls that the listener makes. |
| [Use from Python](docs/python.md) | The class, its methods, and a loop over a WAV file. |
| [OVOS technical manual: VAD plugins](https://openvoiceos.github.io/beta-technical-manual/vad-plugins/) | The VAD plugins of OpenVoiceOS and the `VADEngine` interface. |

## Credits

JarbasAi is the author of the plugin. The classifier is the VAD of the [WebRTC](https://webrtc.org/) project. The Python binding is [py-webrtcvad-wheels](https://github.com/daanzu/py-webrtcvad-wheels), a fork of [py-webrtcvad](https://github.com/wiseman/py-webrtcvad) by John Wiseman.

## License

[Apache-2.0](LICENSE)
