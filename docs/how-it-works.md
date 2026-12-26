# How the plugin decides
<!-- agent-hint
covers: frames, the sliding window, the state delays, the listener calls
source: ovos_vad_plugin_webrtcvad/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: python.md, ../README.md
-->

This page tells you how the plugin changes between silence and speech. Use it to tune the [configuration keys](../README.md#configuration).

## Frames

`is_silence` cuts each chunk of audio into frames of `frame_duration_ms`. The audio is 16-bit mono PCM. The WebRTC VAD classifies each frame as speech or non-speech.

The plugin examines only whole frames. It does not keep the other bytes for the next call. A chunk that is shorter than one frame does not change the state.

A microphone plugin can keep the default chunk size of ovos-plugin-manager, which is 4096 bytes. At 16000 Hz, such a chunk holds 4 frames of 30 ms. The plugin does not examine the remaining 256 bytes.

## Window and state

The window holds the classes of the last frames. Its size is `padding_duration_ms` divided by `frame_duration_ms`, rounded down.

```mermaid
stateDiagram-v2
    [*] --> Silence
    Silence --> Speech: speech frames in the window exceed thresh x window size
    Speech --> Silence: non-speech frames in the window exceed thresh x window size
    Speech --> Silence: reset()
```

The plugin empties the window at each change of state. `is_silence` returns `True` in the silence state and `False` in the speech state.

These are the values for the default settings at 16000 Hz:

| Quantity | Value |
| :--- | :--- |
| Frame size | 960 bytes |
| Window size | 10 frames |
| Frames of one class that change the state | 9 frames |
| Shortest time to change the state | 270 ms |

So the classifier must mark at least 9 frames, which is 270 ms, before the state changes. This applies to speech and to a pause.

To change the delays:

- Increase `thresh` or `padding_duration_ms`. The plugin then needs more speech to start and more silence to stop.
- Decrease them. The plugin then reacts sooner, and a short noise can start the speech state.

The delays change in steps of one frame. The plugin needs the smallest whole number of frames that is more than `thresh` x window size. So a small change of a value can have no effect. With the default window of 10 frames, a `thresh` of 0.85 gives the same delay as 0.8. A `thresh` of 0.9 needs all 10 frames.

Two settings stop all detection, and the plugin reports silence for all audio:

- `thresh` of 1 or more.
- `padding_duration_ms` less than `frame_duration_ms`.

## Calls from the listener

[ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) uses the plugin at these points:

| When | Call | Condition |
| :--- | :--- | :--- |
| Before the wake word | `is_silence`. Speech starts the wake word detection. | `listener.vad_pre_wake_enabled` is true. |
| When no wake word follows the speech for 5 seconds | `reset` | `listener.vad_pre_wake_enabled` is true. The listener is the prerelease 0.11.3a1 or later. |
| While the listener waits for a command without a wake word | `is_silence`, to find the start of the command. | `listener.continuous_listen` or `listener.hybrid_listen` is true. |
| During a command | `is_silence`, to find the start and the end of the command. | Always. |
| After a command | `extract_speech` cuts silence before speech-to-text. | `listener.remove_silence` is true. The STT plugin does not stream. The recording is over 1 second. |
| After a command | `reset` | Always. |
| In recording mode | `is_silence`, to stop the recording after a long silence. The limit is `listener.recording_mode_max_silence_seconds`, with a default of 30 seconds. | Always. |

The default configuration of ovos-config sets `remove_silence` to true. The prereleases of ovos-config from 2.1.4a2 also set `vad_pre_wake_enabled` to true. The stable release 2.1.1 does not set it.

The listener also has its own timers for speech and silence. Those times add to the delays of the plugin.

## Trimmed audio starts late

`extract_speech` comes from the `VADEngine` base class. It puts a second window over the answers of `is_silence`. The two windows add their delays.

This example uses the default settings. The plugin starts in the silence state. The classifier marks each frame of speech as speech, and each other frame as non-speech. Then:

- The result starts 210 ms after the start of the speech.
- `extract_speech` needs 510 ms of non-speech after the speech. If the audio ends before that, it returns `None`.

When the result is `None` or shorter than 1 second, the listener sends the complete recording. To send the complete recording each time, set `listener.remove_silence` to false.

---

[Home](index.md) · [Next →](python.md)
