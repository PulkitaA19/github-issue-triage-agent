<div align="center">

# 🤖 GitHub Issue Triage & Labeling Agent

### Let AI read, classify, and respond to your GitHub issues in under a second ⚡

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq-F55036)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)

**Built by [Pulkita Agrawal](https://github.com/your-username)**

[Features](#-features) · [How It Works](#-how-it-works) · [Quick Start](#-quick-start) · [API](#-api-endpoints) · [Tests](#-running-tests) · [Docker](#-run-with-docker)

</div>

---

## 📌 About the Project

In busy repositories, new issues pile up fast: bug reports, security problems, feature requests, vague questions. Maintainers spend hours reading, labeling, and replying to each one.

This project is a **webhook-driven triage service** that acts as a first responder. When a new issue is opened, it:

1. 📥 **Receives** the issue through a GitHub webhook (or a manual web console)
2. 🧠 **Analyzes** the title and body using an LLM (`qwen/qwen3.8-27b` on Groq)
3. 🏷️ **Outputs structured data**: type, severity, component, labels, urgency flag, reasoning, and a polite draft reply
4. 🚀 **Dispatches actions**: applies labels and posts the first comment (simulated in this version)

> 💡 **Result:** triage in roughly **0.5 to 0.8 seconds** per issue.

---

## ✨ Features

| | Feature | Description |
|---|---|---|
| ⚡ | **Fast inference** | Groq keeps responses well within GitHub's webhook timeout |
| 🔐 | **Secure webhooks** | HMAC SHA-256 signature check with timing-attack-safe comparison |
| 🧱 | **Structured output** | Strict Pydantic v2 schemas with enums for severity, component, and type |
| 🛡️ | **Resilient parsing** | Handles markdown fences, extra text, and LLM synonyms (e.g. `db` → `database`) |
| 🖥️ | **Built-in web console** | Dark-themed UI with one-click presets, severity badges, and latency display |
| 🧪 | **Tested** | Parameterized pytest suite covering 4 real-world scenarios |
| 🐳 | **Docker ready** | One command to run in a container |

---

## 🔄 How It Works

```mermaid
flowchart TD
    A[GitHub Webhook / Web UI] --> B[Verify HMAC Signature<br/>Filter action == opened]
    B --> C[Groq LLM<br/>qwen/qwen3.8-27b, temp 0.0]
    C --> D[Extract JSON +<br/>Pydantic Validation]
    D --> E[Apply Labels +<br/>Post Draft Comment]
    E --> F[JSON Response + Latency]
```

<details>
<summary><b>🔍 Click to see the 4 stages in detail</b></summary>

<br>

**1. Ingestion & Security** (`main.py`, `triage/webhook_handler.py`)
Verifies the `X-Hub-Signature-256` header using HMAC SHA-256 and only processes issues where `action == "opened"`.

**2. LLM Inference** (`triage/groq_triage.py`)
Sends a system prompt, one example pair (1-shot), and the issue to Groq at `temperature=0.0` so results are deterministic.

**3. Defensive Parsing & Validation** (`triage/groq_triage.py`, `triage/schemas.py`)
Strips code fences, pulls out the outermost JSON object, and validates it with Pydantic. Pre-validators map synonyms to valid enum values.

**4. Action Dispatch & UI** (`triage/webhook_handler.py`, `static/`)
Simulates applying labels and posting the comment, then returns JSON and latency metrics to the browser.

</details>

---

## 📤 Sample Output

For a critical SQL injection report, the agent returns something like this:

```json
{
  "issue_type": "security",
  "severity": "critical",
  "component": "database",
  "labels": ["security", "critical", "database"],
  "needs_immediate_attention": true,
  "reasoning": "User input is concatenated into a SQL query, enabling injection.",
  "draft_response": "Thanks for reporting this. We're treating it as high priority and will investigate right away."
}
```

---

## 🗂️ Project Structure

```text
.
├── main.py                  # FastAPI app and routes
├── triage/
│   ├── config.py            # Settings from .env (pydantic-settings)
│   ├── schemas.py           # Enums + Pydantic models + synonym validators
│   ├── groq_triage.py       # LLM call, 1-shot prompt, JSON extraction
│   └── webhook_handler.py   # Signature check + mock action dispatch
├── static/
│   ├── index.html           # Web console
│   ├── style.css
│   └── app.js
├── tests/
│   ├── test_payloads.json   # Sample issues
│   └── test_triage.py       # Pytest suite
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.11, FastAPI, Uvicorn
- **Validation & Config:** Pydantic v2, pydantic-settings
- **LLM:** Groq SDK with `qwen/qwen3.8-27b`
- **Frontend:** Vanilla HTML, CSS, JavaScript (no build step)
- **Testing:** pytest
- **Deployment:** Docker, Docker Compose

---

## 🚀 Quick Start

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/github-issue-triage-agent.git
cd github-issue-triage-agent
```

### 2️⃣ Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3️⃣ Set up environment variables

```bash
cp .env.example .env
```

Then open `.env` and fill in your values:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=qwen/qwen3.8-27b
GITHUB_WEBHOOK_SECRET=your_webhook_secret_here
APP_ENV=development
PORT=8000
```

> 🔑 Get a free API key from the [Groq Console](https://console.groq.com/). Never commit your `.env` file.

### 4️⃣ Start the server

```bash
python3 main.py
```

| What | Where |
|---|---|
| 🖥️ Web console | http://localhost:8000 |
| 📖 Swagger docs | http://localhost:8000/docs |

---

## 🎮 Try It in the Web Console

Open http://localhost:8000 and click a preset to see the agent in action:

- 🔒 **Security Bug**: SQL injection report
- 💥 **API 500**: server error bug
- ❓ **Vague Question**: unclear user report

You'll see the severity badge, label pills, draft reply, and how many milliseconds it took.

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Service status, environment, and active model |
| `POST` | `/api/v1/triage` | Manual triage; returns a validated `TriageOutput` |
| `POST` | `/api/v1/webhook` | Receives GitHub webhooks, verifies signature, runs triage |

<details>
<summary><b>📋 Example: call the triage endpoint with curl</b></summary>

<br>

```bash
curl -X POST http://localhost:8000/api/v1/triage \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Login page returns 500 error",
    "body": "After entering valid credentials the API responds with a 500 Internal Server Error."
  }'
```

</details>

<details>
<summary><b>🔗 How to connect a real GitHub webhook</b></summary>

<br>

1. Expose your local server with a tunnel tool such as [ngrok](https://ngrok.com/): `ngrok http 8000`
2. In your GitHub repo, go to **Settings → Webhooks → Add webhook**
3. Set **Payload URL** to `https://<your-tunnel-url>/api/v1/webhook`
4. Set **Content type** to `application/json`
5. Set **Secret** to the same value as `GITHUB_WEBHOOK_SECRET` in your `.env`
6. Choose **Let me select individual events** and tick **Issues**

</details>

---

## 🧪 Running Tests

```bash
python3 -m pytest tests/test_triage.py -v
```

The tests call the live Groq API, so make sure your `.env` is set up. They cover:

| Scenario | Expected |
|---|---|
| 🔒 SQL injection vulnerability | Critical security issue |
| 💥 500 internal server error | Bug in API |
| 📝 README typo | Low-severity documentation |
| ❓ Ambiguous user report | Handled gracefully |

---

## 🐳 Run with Docker

```bash
docker compose up --build -d
```

The app will be available at http://localhost:8000.

---

## 🧠 Design Decisions

<details>
<summary><b>Why parse JSON on the client side instead of using strict JSON mode?</b></summary>

<br>

Some open-weight models on Groq throw `400 json_validate_failed` errors when strict grammar constraints clash with reasoning tokens. Instead, this project uses 1-shot prompt anchoring, a helper (`_extract_json`) that slices out the JSON, and Pydantic validation. This gives reliable output without API-level crashes.

</details>

<details>
<summary><b>Why normalize synonyms in the schema?</b></summary>

<br>

LLMs sometimes return `"oauth"` or `"login"` instead of `"auth"`, or `"db"` instead of `"database"`. Without handling this, Pydantic raises a `ValidationError` and the endpoint returns a 500. Pre-validators (`mode="before"`) map common synonyms to valid values and fall back to `"unknown"` or `"medium"` for anything unrecognized.

</details>

<details>
<summary><b>Why is speed important?</b></summary>

<br>

GitHub expects webhooks to respond quickly. Slow inference can cause timeouts and retries. Groq keeps the full triage around 0.5 to 0.8 seconds.

</details>

<details>
<summary><b>How are secrets handled?</b></summary>

<br>

Real keys stay in `.env`, which is excluded through `.gitignore` and `.dockerignore`. The `.env.example` file documents the required variables safely. Webhook signatures are compared with `hmac.compare_digest()` to prevent timing attacks.

</details>

---

## 🔮 Future Improvements

- [ ] Call the real GitHub REST API to apply labels and post comments
- [ ] Detect duplicate issues
- [ ] Support `edited` and `reopened` events
- [ ] Add a queue for high-volume repositories
- [ ] Add more components and custom label mapping per repo

---

## 🤝 Contributing

Contributions are welcome! Fork the repo, create a branch, make your changes, and open a pull request.

---

## 👩‍💻 Author

**Pulkita Agrawal**

[GitHub](https://github.com/PulkitaA19) |
[LinkedIn](www.linkedin.com/in/pulkitaagrawal319)

If you found this project useful, consider giving it a ⭐ on GitHub!

---

<div align="center">

Made with ❤️ and a lot of ☕ by Pulkita Agrawal

</div>