# Agent setup

## Tools
- Agent and model: Claude (Claude Opus 5.6), in the Claude app. I copied code from the chat into my files by hand. Claude did not edit files on my computer.
- Editor and extensions: VS Code. Extensions: [LIST THEM, OR WRITE "none added"]
- Python version: 3.15.3, on a Mac

## Recreate the environment
Exact commands, from a fresh clone:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python smoke_test.py
```

## Agent instructions and config
I did not write any system instructions, rules files or config files for the agent. My instructions are my messages in the chat log.

## Logs
The full chat is in `agent/logs/`, up to 07:23 (India time) on 28 December. Later messages were about making the video, exporting this log and submitting. Personal details are replaced with [REDACTED].

## Screen recording
(https://youtu.be/GQNV2Wy8xFY)
