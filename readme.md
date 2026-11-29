# Voice-Driven Language Learning Agent

A Python prototype for practicing beginner Spanish through spoken, scenario-based lessons. The application listens to a learner, transcribes their speech, presents short phrases with meanings and pronunciation guidance, and speaks its replies aloud.

The project explores how speech technologies, structured lesson content, learner state, and dialogue orchestration can work together in a language-learning experience. It is a work in progress, and some planned capabilities remain experimental.

## What it can do

- Capture microphone audio and use voice activity detection to identify speech.
- Transcribe speech locally with `pywhispercpp` and its Whisper.cpp model.
- Teach Spanish phrases from JSON-based travel scenarios.
- Track lesson progress and conversation state in a structured JSON file.
- Compare a learner's spoken attempt with the expected phrase using fuzzy text matching.
- Speak responses aloud using offline `pyttsx3` text-to-speech.
- Experiment with local LLM-generated role-play through Ollama.

## A typical interaction

1. The application listens through the microphone.
2. Voice activity detection identifies speech and groups audio into an utterance.
3. Whisper transcribes the utterance.
4. The lesson orchestrator chooses the next action, such as introducing the scenario, teaching a phrase, or waiting for the learner to repeat it.
5. The response is displayed in the terminal and spoken through text-to-speech.

## Architecture

```mermaid
flowchart TD
    Learner[Learner speaks] --> Mic[Microphone audio]
    Mic --> VAD[WebRTC voice activity detection]
    VAD --> STT[Whisper.cpp via pywhispercpp]
    STT --> Brain[LLMBrain]
    Brain --> Orchestrator[Lesson orchestrator and runtime state]
    Orchestrator --> Scenario[Scenario and task data]
    Orchestrator --> Curriculum[Spanish phrase graph]
    Orchestrator --> Memory[Structured learner memory]
    Brain --> Check[Phrase attempt comparison]
    Brain -. Experimental role-play .-> Ollama[Local Ollama API]
    Check --> Response[Text response]
    Ollama -.-> Response
    Orchestrator --> Response
    Response --> TTS[pyttsx3 text-to-speech]
    TTS --> Learner
```

### Main components

| Component | Responsibility |
|---|---|
| `script.py` | Captures microphone audio, detects speech, transcribes it, and connects the learning loop to speech output. |
| `llmbrain.py` | Connects learner input to lesson actions, evaluates phrase attempts, and contains the experimental Ollama role-play path. |
| `orchestration/` | Defines runtime states and selects lesson actions based on the saved session state. |
| `curriculum/` | Loads scenario and task flows, and provides a directed graph of phrase chunks and prerequisites. |
| `memory/` | Loads and saves learner profile, learning progress, and runtime state in JSON. |
| `tts.py` | Converts response text to speech offline with `pyttsx3`. |

## Lesson design

The curriculum is organized around practical travel situations for now. Scenario data defines scenes, tasks, and conversation steps; phrase data includes the Spanish text, English meaning, pronunciation guide, topic, difficulty, and prerequisites.

The orchestration layer represents lesson progress with runtime states, including scenario introduction, phrase teaching, learner repetition, and scene completion. This makes the lesson flow more explicit than an open-ended chat. The phrase graph also represents prerequisite relationships between curriculum items.

## Technology

- **Python** for the application and lesson logic
- **sounddevice** and **WebRTC VAD** for microphone capture and speech detection
- **pywhispercpp / Whisper.cpp** for speech recognition
- **NetworkX** for the directed curriculum graph
- **Ollama** for local LLM experimentation
- **pyttsx3** for offline speech synthesis
- **JSON** for scenario, curriculum, and learner-state data

## Run locally

### Requirements

- Python and a working microphone
- The audio dependencies listed in [`requirements.txt`](./requirements.txt)
- Ollama with the `qwen` model available for the experimental LLM path

The current speech-recognition code loads the Whisper `small` model. Model download and inference speed depend on your computer. The Ollama role-play code expects the Ollama API at `http://localhost:11434` and requests a model named `qwen`.

### Setup

From the project directory, create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project's listed Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install and start Ollama separately if you want to experiment with its role-play integration. Make sure the configured `qwen` model is available and the local API is running.

### Start the application

Run the entry point from the project root so its relative data paths resolve:

```powershell
python script.py
```

Speak into the microphone when prompted. The current loop exits when the recognized transcription contains the word `exit`.

## Current status and limitations

This is a prototype intended for local experimentation:

- The configured lesson content and scenario manager currently focus on Spanish.
- Speech recognition can mis-transcribe speech, especially with language mixing, pronunciation variation, or limited hardware.
- Phrase evaluation is a basic fuzzy comparison against the expected text; it is not a robust assessment of pronunciation or meaning.
- Speech synthesis is offline, but voice quality and language-specific pronunciation may be limited by the installed system voices.
- Lesson flow and learner memory are still being developed; the current design should not be described as a fully adaptive tutor.
- Ollama-based role-play is experimental and depends on a locally running Ollama service and the configured model.
- `requirements.txt` also includes packages for model experiments that are not part of the active Whisper-based speech path and may make installation resource-intensive.

## Future directions

Next steps include improving multilingual transcription and phrase assessment, strengthening learner-profile updates, comparing speech models on measurable criteria. Making the curriculum extensive and flexib;e according to user's learning choices.

## Project structure

```text
.
├── curriculum/
│   ├── data/spanish/       # Phrase chunks and scenario definitions
│   └── graph/              # Curriculum prerequisite graph
├── memory/                 # Learner profile and saved runtime state
├── nlu/                    # Language-learning and intent-related components
├── orchestration/          # Runtime states and lesson flow
├── prompt/                 # Prompt-building helpers
├── llmbrain.py             # Response and learning-action coordination
├── script.py               # Microphone-to-response application loop
├── tts.py                  # Offline speech output
└── requirements.txt
```
