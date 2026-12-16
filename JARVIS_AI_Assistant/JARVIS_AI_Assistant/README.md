# JARVIS — Personal AI Desktop Assistant

A Windows-focused Python/PySide6 desktop assistant with a futuristic dashboard, Gemini streaming chat, configurable external streaming-agent adapter, system monitoring, quick actions, and optional voice input/output.

## Important: API provider setup

The phrase “streaming agent API” can refer to different providers. This project includes a **generic SSE/JSON adapter**, not a hard-coded integration with an unspecified provider. Update `app/agents/streaming_agent.py` to match your provider's documented request and event schema.

## 1. Requirements

- Windows 10/11
- Python 3.12 recommended
- Internet connection for Gemini and online speech recognition
- Microphone for voice input
- Speakers/headphones for voice output

## 2. Install

Open PowerShell in this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Configure Gemini

1. Create an API key at https://aistudio.google.com/
2. Copy `.env.example` to `.env`.
3. Put your key in `GEMINI_API_KEY`.
4. Keep `.env` private. Never upload it to GitHub or share screenshots containing the key.

Example:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

## 4. Configure the external agent

Set:

```env
AGENT_API_URL=https://your-provider.example/api/agent/run
AGENT_API_KEY=your_secret
AGENT_API_MODE=sse
```

The generic adapter sends `POST` JSON:

```json
{"task":"your instruction"}
```

It accepts SSE `data:` events containing JSON with `text`, `delta`, `output`, or `status` fields, or plain text data lines. It also accepts a JSON response containing `output`, `result`, or `message`.

Your provider may use a different schema, authentication method, or event format. Adapt `streaming_agent.py` to its official documentation before connecting it.

## 5. Run

```powershell
python main.py
```

## Current features

- Premium dark JARVIS desktop dashboard
- Gemini API streaming conversation
- Generic configurable SSE/JSON agent adapter
- Live CPU, RAM, disk, battery, OS, and uptime information
- Quick actions: browser, VS Code, Blender, terminal, screenshot
- Optional speech input through SpeechRecognition's Google Web Speech recognizer
- Optional local text-to-speech through pyttsx3
- Mute voice output

## Voice notes

Speech input uses the microphone through `SpeechRecognition` and Google Web Speech, so internet access is required. On Windows, microphone support may require PyAudio. If installation fails:

```powershell
pip install pipwin
pipwin install pyaudio
```

Text-to-speech uses the installed Windows voice engine via `pyttsx3`.

## Safety and limitations

- This is a functional starter application, not an unrestricted autonomous computer-control system.
- The external agent endpoint must be configured to your actual provider.
- The Stop button requests interruption; a blocking network read may not stop instantly.
- Quick actions launch known applications only. No arbitrary AI-generated shell commands are executed.
- Destructive file operations, unrestricted browser automation, wake-word detection, and persistent memory are not enabled in this starter.
- Review and test before using it with important data.

## Project structure

```text
JARVIS_AI_Assistant/
  main.py
  requirements.txt
  .env.example
  app/
    ai/gemini_client.py
    agents/streaming_agent.py
    core/config.py
    system/actions.py
    system/system_monitor.py
    voice/speech.py
    ui/main_window.py
```
