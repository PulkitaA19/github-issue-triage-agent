# 🏷️ GitHub Issue Triage & Labeling Agent

An autonomous backend service that reads a newly created GitHub issue, figures out how urgent it is, tags it with the right labels, and drafts a polite first reply for the maintainers, all in well under a second.

Built with **FastAPI**, **Groq (open-weight LLM)**, **Pydantic v2**, and **HMAC-secured webhooks**.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-e92063)
![Groq](https://img.shields.io/badge/LLM-Groq-orange)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED)
![Tests](https://img.shields.io/badge/Tests-pytest-green)

---

## 📌 Table of Contents

- [What This Project Does](#-what-this-project-does)
- [Why I Built It](#-why-i-built-it)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [How Each Component Works](#-how-each-component-works)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Running with Docker](#-running-with-docker)
- [Running the Tests](#-running-the-tests)
- [Example Output](#-example-output)
- [What I Learned](#-what-i-learned)
- [Future Improvements](#-future-improvements)

---

## 🚀 What This Project Does

When someone opens an issue on a repository, a maintainer usually has to:

1. Read the bug report
2. Decide how urgent it is
3. Add labels like `auth`, `bug` or `database`
4. Write a friendly reply asking for reproduction steps

This service automates that whole sequence. It receives the issue (from a GitHub webhook or a manual form), sends it to an LLM, validates the response, and returns a structured result:

- **Severity:** `critical`, `high`, `medium` or `low`
- **Component:** `auth`, `database`, `api`, `ui`, `documentation`, `infrastructure`, `performance` or `unknown`
- **Issue type** (bug, feature request, question, etc.)
- **Labels** to apply
- **A draft comment** for the contributor
- **Short reasoning** for the maintainers

---

## 💡 Why I Built It

- **Maintainer fatigue and slow responses:** Issues pile up faster than people can read them, and contributors often wait days for a first acknowledgement.
- **Instant threat flagging:** A report like an exposed production secret or a SQL injection should be marked `critical` right away, not after someone happens to open the tracker.
- **Going beyond a "toy" AI wrapper:** Many beginner AI projects just pass raw text to an API. I wanted to practice real production problems:
    - Getting **deterministic JSON** out of a non-deterministic model
    - Handling **hallucinations and synonym drift** without crashing (no 500 errors)
    - Protecting webhook endpoints from **spoofed requests** using HMAC signatures
    - Keeping **latency low** enough for real-time webhooks

---

## ✨ Key Features

- ⚡ **Fast inference** using Groq's LPU hardware (roughly 500–700 ms per classification)
- 🧠 **Few-shot prompt anchoring** so the model replies with JSON instead of chatty text
- 🧹 **Defensive JSON extraction** that strips markdown fences and slices out the outermost `{ ... }`
- 🛡️ **Strict Pydantic v2 validation** with enums for severity, component and issue type
- 🔁 **Synonym aliasing** (for example `oauth` or `login` becomes `auth`, `frontend` becomes `ui`) with a safe fallback to `unknown`
- 🔐 **HMAC SHA-256 webhook verification** with `hmac.compare_digest` to prevent timing attacks
- 🖥️ **Built-in developer console** (plain HTML/CSS/JS, no Node or npm needed)
- 🧪 **Parameterized pytest suite** covering edge cases from SQL injection reports to vague questions
- 🐳 **Dockerized** with a multi-stage Dockerfile and docker-compose

---

## 🏗️ Architecture

```
                      [GitHub Event / Manual Form]
                                   │
                                   ▼
             ┌───────────────────────────────────────────┐
             │            FastAPI Service                │
             │           (main.py / Port 8000)           │
             └─────────────────────┬─────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │ Webhook Verification Check  │
                    │   (HMAC SHA-256 Digest)     │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
             ┌───────────────────────────────────────────┐
             │             Inference Layer               │
             │        (triage/groq_triage.py)            │
             │                                           │
             │ • Model: qwen/qwen3.8-27b on Groq LPU     │
             │ • Few-Shot Anchored Context               │
             │ • Regex & Balanced Bracket JSON Slicing   │
             └─────────────────────┬─────────────────────┘
                                   │
                                   ▼
             ┌───────────────────────────────────────────┐
             │       Validation & Normalization          │
             │          (triage/schemas.py)              │
             │                                           │
             │ • Pydantic v2 Schema Enforcement          │
             │ • mode='before' Field Validators          │
             │ • Synonym Aliasing ('oauth' -> 'auth')    │
             └─────────────────────┬─────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                             ▼
       ┌────────────────────────┐   ┌────────────────────────┐
       │ Mock Dispatcher Engine │   │   Developer Console    │
       │ (triage/webhook_handler│   │     (static/ UI)       │
       │                        │   │                        │
       │ • Labels Applied       │   │ • Severity Badges      │
       │ • Draft Comment Posted │   │ • Latency Metrics      │
       └────────────────────────┘   └────────────────────────┘
```

---

## 🔍 How Each Component Works

### 1. Configuration & Security (`triage/config.py`, `triage/webhook_handler.py`)

- **Dynamic root resolution:** `pathlib.Path` is used to find the root `.env` file, so the app and the tests work no matter which folder they are run from.
- **Cryptographic guard:** GitHub sends an `X-Hub-Signature-256` header, which is an HMAC SHA-256 digest of the request body made with a shared secret. `is_valid_signature()` recomputes the digest on the raw payload bytes and compares it using `hmac.compare_digest`, which protects against timing attacks.

### 2. Inference & Parsing Pipeline (`triage/groq_triage.py`)

- **High-speed hardware:** Groq Cloud runs the model and returns a full structured classification in about 500–700 ms.
- **Few-shot prompt anchoring:** Open-weight models sometimes start with things like "Here is your analysis:". To prevent this, the prompt includes an example user/assistant turn so the model is nudged to answer with valid JSON straight away.
- **Defensive JSON extraction:** `_extract_json()` does not trust the output blindly. It removes markdown code fences with regex, then slices the text between the outermost `{` and `}`.

### 3. Defensive Validation Layer (`triage/schemas.py`)

- **Strict type contracts:** Enums define the allowed values for `Severity`, `Component` and `IssueType`.
- **Synonym remapping:** An LLM might say `"oauth"`, `"login"` or `"frontend"`, and a normal Pydantic enum would raise a validation error. A `@field_validator(mode="before")` catches the raw string first, maps it through an alias dictionary, and falls back to `"unknown"` instead of crashing.

### 4. Developer Console (`static/`)

- Served directly by FastAPI using `StaticFiles` at `/static`, with the root route returning `index.html`. No Node, npm or build step required.
- Dark-themed UI with scenario chips (**Security Bug**, **API 500**, **Vague Question**) that fill in realistic sample payloads.
- Measures live request latency with `performance.now()` and shows severity-coloured badges, tag pills and the maintainer reasoning.

### 5. Testing & Containerization (`tests/`, `Dockerfile`)

- `tests/test_triage.py` runs every case in `tests/test_payloads.json` using pytest parameterization.
- The multi-stage `Dockerfile` and `docker-compose.yml` make the app run the same way on macOS and Linux.

---

## 🧰 Tech Stack

| Area | Tools |
|------|-------|
| Backend | Python, FastAPI, Uvicorn |
| LLM Inference | Groq Cloud (`qwen/qwen3.8-27b`) |
| Validation | Pydantic v2 |
| Security | HMAC SHA-256 (`hmac`, `hashlib`) |
| Frontend | HTML, CSS, vanilla JavaScript |
| Testing | pytest |
| DevOps | Docker, docker-compose |

---

## 📁 Project Structure

```
github-issue-triage-agent/
├── main.py                  # FastAPI app entry point
├── triage/
│   ├── config.py            # Loads .env and settings
│   ├── groq_triage.py       # LLM call, few-shot prompt, JSON extraction
│   ├── schemas.py           # Pydantic models, enums, synonym aliasing
│   └── webhook_handler.py   # HMAC verification and mock dispatcher
├── static/
│   ├── index.html           # Developer console
│   ├── style.css
│   └── app.js
├── tests/
│   ├── test_triage.py       # Parameterized pytest suite
│   └── test_payloads.json   # Sample issues and expected results
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

- Python 3.11 or higher
- A free [Groq API key](https://console.groq.com/)
- Git

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/github-issue-triage-agent.git
cd github-issue-triage-agent

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root (you can copy `.env.example`):

```env
GROQ_API_KEY=your_groq_api_key_here
GITHUB_WEBHOOK_SECRET=your_shared_webhook_secret_here
```

### Run the App

```bash
uvicorn main:app --reload --port 8000
```

Then open **http://localhost:8000** in your browser to use the developer console.
FastAPI's auto-generated API docs are available at **http://localhost:8000/docs**.

---

## 🐳 Running with Docker

```bash
docker-compose up --build
```

The service will be available at **http://localhost:8000**.

---

## 🧪 Running the Tests

```bash
pytest -v
```

The tests loop through every payload in `tests/test_payloads.json`, including critical SQL injection reports and vague bug reports, and check that the output is valid and correctly classified.

---

## 📤 Example Output

**Input issue**

> *"Our production database password is visible in the public config file. Anyone can log in and read user data!"*

**Triage result**

```json
{
  "severity": "critical",
  "component": "database",
  "issue_type": "security",
  "labels": ["critical", "database", "security"],
  "draft_comment": "Thanks for reporting this. We're treating it as a high priority and will look into it right away. Please avoid sharing more details publicly while we investigate.",
  "reasoning": "Exposed production credentials can lead to immediate data compromise."
}
```

> Field names and values above are for illustration. The actual output follows the schemas defined in `triage/schemas.py`.

---

## 📚 What I Learned

- How to make LLM output **reliable** using few-shot prompts, defensive parsing and schema validation
- Why **validation should never trust model output**, and how `mode="before"` validators in Pydantic v2 help
- How **HMAC signatures** secure webhooks and why constant-time comparison matters
- Writing **parameterized tests** with pytest to cover many edge cases quickly
- Packaging a Python service with a **multi-stage Docker build**
- Serving a frontend from FastAPI without any JavaScript build tools

---

## 🔮 Future Improvements

- [ ] Replace the mock dispatcher with real GitHub API calls (apply labels and post comments)
- [ ] Add duplicate issue detection
- [ ] Add rate limiting and retry logic for LLM calls
- [ ] Set up CI with GitHub Actions to run tests on every push
- [ ] Support custom label sets per repository
- [ ] Add logging and a simple metrics dashboard

---

## 🤝 Contributing

Suggestions and pull requests are welcome. Feel free to open an issue first to discuss what you'd like to change.

---

⭐ If you found this project useful, consider giving it a star!