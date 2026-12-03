
# Multi-Domain AI Chatbot

An LLM-powered conversational AI platform built using
FastAPI and Groq Cloud, supporting five specialized
business domains through prompt engineering,
multi-turn conversation memory, and resilient
asynchronous API integration.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM-orange)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Generative AI](https://img.shields.io/badge/Generative_AI-LLM-blue)

## Overview

This project demonstrates how a single Large Language
Model can be adapted to multiple business domains
using configurable system prompts, conversation
context management, and domain-specific constraints.

The application combines backend engineering
principles with practical Generative AI techniques
to deliver context-aware conversational experiences.

## AI Assistants

| Assistant | Capabilities |
|---|---|
| Restaurant Ordering | Food preferences, dietary guidance and order customization |
| Movie Booking | Movie selection and ticket booking guidance |
| IT Helpdesk | Technical troubleshooting and escalation guidance |
| Credit Card Assistant | General banking and credit card information |
| College Course Advisor | Course recommendations and academic guidance |

## Key Features

- Five specialized AI assistants.
- Domain-specific system prompts and personas.
- Multi-turn conversation buffer memory.
- Independent UUID-based conversation sessions.
- Asynchronous LLM integration using Groq Cloud.
- Role-based and few-shot prompting.
- Prompt-based hallucination mitigation.
- Input and response validation.
- Retry mechanisms with exponential backoff.
- Timeout and rate-limit error handling.
- Concurrent LLM request management.
- Responsive ChatGPT-style user interface.

## System Architecture

```mermaid
flowchart TD
    A[Chatbot UI] <-->|REST API| B[FastAPI Backend]
    B --> C[Pydantic Validation]
    C --> D[Prompt Manager]
    C --> E[Conversation Manager]
    D --> F[Async LLM Service]
    E --> F
    F --> G[Retry and Error Handling]
    G <-->|API Request and Response| H[Groq Cloud LLM]
    G --> I[Response Validation]
    I --> J[Update Conversation Memory]
    J --> B
```

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| LLM Inference | Groq Cloud |
| LLM Integration | Groq Python SDK |
| Validation | Pydantic |
| Async Processing | Asyncio |
| Frontend | HTML, CSS, JavaScript |
| Session Management | UUID and In-Memory Storage |
| Configuration | Python-dotenv |
| Server | Uvicorn |

## Engineering Challenges and Solutions

| Challenge | Implementation |
|---|---|
| Maintaining conversational context | Conversation buffer memory |
| Supporting multiple domains | Configurable system prompts |
| Preventing cross-domain context mixing | Independent chatbot sessions |
| Handling temporary API failures | Retry and exponential backoff |
| Managing concurrent requests | Asyncio semaphore and session locks |
| Reducing hallucinations | Domain constraints and clarification rules |
| Preventing invalid input | Pydantic schema validation |
| Protecting API credentials | Environment variables |

## Project Structure

```text
multi-domain-ai-chatbot/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── llm_service.py
│   ├── conversation_manager.py
│   ├── prompt_manager.py
│   └── reliability.py
├── static/
├── templates/
├── usecase_1_restaurant/
├── usecase_2_movie_booking/
├── usecase_3_it_helpdesk/
├── usecase_4_credit_card/
├── usecase_5_course_advisor/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/varunmamidi/multi-domain-ai-chatbot.git
cd multi-domain-ai-chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Generate an API key from:

https://console.groq.com/keys

Create a `.env` file using `.env.example` as a reference.

```env
GROQ_API_KEY=your_groq_api_key_here
```

Ensure that the model configured in `app/config.py`
is available through your Groq Cloud account.

Never commit actual API credentials.

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

### 6. Access the Application

- Chat Interface: http://localhost:8000
- Swagger Documentation: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Chatbot interface |
| GET | /health | Health check |
| GET | /bots | Available AI assistants |
| POST | /chat | Generate AI response |
| DELETE | /conversations/{conversation_id} | Clear conversation |

## Sample API Request

```json
{
  "bot_id": "it_helpdesk",
  "message": "My VPN is not connecting.",
  "conversation_id": null
}
```

Reuse the returned conversation ID to continue
the same conversation.

## Conversation Memory

The application maintains conversation history
using the OpenAI-style message format:

- System: Domain-specific instructions.
- User: User messages.
- Assistant: Generated responses.

The system prompt and previous conversation
messages are passed to the LLM to maintain context.

Conversation history is stored in application memory
and is reset when the server restarts.

## Prompt Engineering

The project demonstrates:

- Role prompting.
- Instruction prompting.
- Few-shot prompting.
- Contextual prompting.
- Constraint-based prompting.
- Output format control.

Each assistant has its own system prompt defining
its role, purpose, persona, rules, behaviour,
conversation flow, examples and output format.

## Reliability and Safety

- Empty and invalid message rejection.
- API authentication error handling.
- Rate-limit handling.
- Exponential backoff with jitter.
- Request timeout management.
- Invalid LLM response handling.
- Failed conversation cleanup.
- Prompt-based confidential information protection.

## Testing

Each chatbot includes a separate `test_log.md`
containing actual generated responses.

The core test scenarios include:

- Normal multi-turn conversation.
- Off-topic queries.
- Ambiguous or incomplete queries.
- Unknown or unsupported information.

To test an assistant, select it from the sidebar,
enter the relevant test messages and verify its
responses against the expected behaviour.

## Current Limitations

- Conversation history is stored in RAM.
- No persistent database integration.
- No authenticated conversation ownership.
- No dedicated sensitive-data redaction.
- No real-world booking or banking transactions.
- Responses depend on LLM availability and API limits.
- Prompt-based guardrails cannot guarantee accuracy.

The application is intended for educational
and portfolio demonstration purposes.

## Future Enhancements

- Retrieval-Augmented Generation (RAG).
- Persistent conversation memory.
- LangChain and LangGraph integration.
- Agentic AI workflows and tool calling.
- Streaming responses.
- User authentication.
- Per-user rate limiting.
- LLM evaluation and observability.

## Author

**Mamidi Varun**

Software Engineer | Backend Development | Generative AI

GitHub: https://github.com/varunmamidi
