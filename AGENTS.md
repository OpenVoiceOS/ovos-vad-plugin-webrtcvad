# AGENTS.md

This repository holds one OpenVoiceOS VAD plugin. `WebRTCVAD` wraps the WebRTC VAD in a sliding window.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_vad_plugin_webrtcvad/__init__.py` | `WebRTCVAD`, `Frame`, `frame_generator` |
| `ovos_vad_plugin_webrtcvad/version.py` | The version block that the release workflows write |
| `pyproject.toml` | Metadata, dependencies and the `opm.VAD` entry point |
| `test/test_e2e_listener.py` | Engine tests and listener tests with ovoscope |
| `test/fixtures/command.wav` | 16000 Hz, 16-bit mono speech for the tests |
| `scripts/` | Version bump scripts |
| `docs/` | User pages, and `check_examples.py` |
| `.github/workflows/` | Calls to the shared workflows of `OpenVoiceOS/gh-automations` |

## Test

`build_tests.yml` builds a wheel, installs it with the `test` extra, and runs `pytest test -v`. The local equivalent is:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test -v
```

Check the pages against the source. No workflow runs this command.

```bash
python3 docs/check_examples.py
```

## Rules

- Open pull requests against `dev`. `build_tests.yml` and `license_check.yml` run on them.
- Do not edit `version.py`. `release_workflow.yml` and `publish_stable.yml` own it.
- The labels of a merged pull request select the version part. `conventional-label.yml` adds labels from the title.
- `license_check.yml` checks the licenses of the dependencies.
- The entry point name `ovos-vad-plugin-webrtcvad` is the `module` value in the configuration of users. Do not change it.

The tests require these results:

- A silent frame of 30 ms is silence.
- 15 frames of speech start the speech state.
- `reset()` returns the engine to silence.
- The listener loop emits `recognizer_loop:utterance` for `command.wav`.
