
# Assignment 1 - Multi-Domain AI Chatbot

## Project Overview

A web-based multi-domain AI chatbot application
developed using FastAPI and Groq Cloud.

The application demonstrates Prompt Engineering,
conversation history management, multi-turn context
handling, input validation, failure-mode handling
and hallucination prevention.

The same Large Language Model (LLM) is used across
five different business domains through separate
domain-specific system prompts.

## Objectives

- Integrate Groq Cloud LLM with FastAPI.
- Implement domain-specific AI chatbots.
- Apply Prompt Engineering techniques.
- Maintain conversation buffer memory.
- Support multi-turn conversations.
- Implement input validation.
- Handle ambiguous and unsupported queries.
- Reduce hallucinations.
- Protect confidential information.
- Provide a user-friendly chatbot interface.

## Chatbot Use Cases

### 1. Restaurant Ordering Assistant

- Food recommendations.
- Vegetarian and non-vegetarian preferences.
- Dietary and allergy-related guidance.
- Order customization.
- Quantity and spice-level preferences.
- Order requirement summarization.

### 2. Movie Ticket Booking Assistant

- Movie selection guidance.
- City and location preferences.
- Date and showtime preferences.
- Ticket quantity and seat categories.
- Booking requirement summarization.

### 3. IT Helpdesk Assistant

- Password reset guidance.
- Login troubleshooting.
- VPN and network troubleshooting.
- Software-related issues.
- Step-by-step technical assistance.
- Escalation guidance for unresolved issues.

### 4. Bank Credit Card Assistant

- Credit card features and categories.
- Rewards and cashback information.
- General eligibility guidance.
- Fees and application procedures.
- Confidential financial information protection.

### 5. College Course Advisor

- Academic course recommendations.
- Elective selection.
- General prerequisite guidance.
- Semester planning.
- Career-oriented educational guidance.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | Backend framework |
| Groq Cloud | LLM inference provider |
| Groq SDK | LLM API integration |
| Pydantic | Request and response validation |
| Uvicorn | ASGI server |
| Python-dotenv | Environment configuration |
| HTML | Frontend structure |
| CSS | Frontend styling |
| JavaScript | Frontend functionality |
| UUID | Conversation identification |
| Asyncio | Asynchronous operations |

## Application Architecture

User Interface
    |
    v
FastAPI Backend
    |
    v
Input Validation
    |
    v
Prompt Manager
    |
    v
Conversation Manager
    |
    v
LLM Service
    |
    v
Groq Cloud API
    |
    v
LLM Response
    |
    v
Conversation History Update
    |
    v
Frontend Response

## Project Structure

```text
Assignment1_AI_Chatbot_Varun/
|
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- config.py
|   |-- schemas.py
|   |-- llm_service.py
|   |-- conversation_manager.py
|   |-- prompt_manager.py
|   |-- reliability.py
|
|-- templates/
|   |-- index.html
|
|-- static/
|   |-- style.css
|   |-- script.js
|
|-- usecase_1_restaurant/
|   |-- system_prompt.txt
|   |-- test_log.md
|
|-- usecase_2_movie_booking/
|   |-- system_prompt.txt
|   |-- test_log.md
|
|-- usecase_3_it_helpdesk/
|   |-- system_prompt.txt
|   |-- test_log.md
|
|-- usecase_4_credit_card/
|   |-- system_prompt.txt
|   |-- test_log.md
|
|-- usecase_5_course_advisor/
|   |-- system_prompt.txt
|   |-- test_log.md
|
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- README.md
```

## Installation and Setup

### Step 1: Open the Project

Extract the project ZIP file and open the
project folder in Visual Studio Code.

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Groq API

Create a Groq Cloud account at:

https://console.groq.com/

Generate an API key from:

https://console.groq.com/keys

Create a .env file in the project root
using .env.example as a reference.

```env
GROQ_API_KEY=your_groq_api_key_here
```

Replace the placeholder with your actual API key.

The actual API key must never be committed
or included in the submission ZIP.

The configured LLM model must be available
in the Groq Cloud account.

### Step 6: Run the Application

```bash
uvicorn app.main:app --reload
```

### Step 7: Access the Application

Chatbot Interface:

http://127.0.0.1:8000

Swagger API Documentation:

http://127.0.0.1:8000/docs

ReDoc API Documentation:

http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Serves chatbot interface |
| GET | /health | Application health status |
| GET | /bots | Retrieves available chatbots |
| POST | /chat | Generates chatbot response |
| DELETE | /conversations/{conversation_id} | Clears conversation |

## Chatbot Identifiers

| Chatbot | Bot ID |
|---|---|
| Restaurant Ordering | restaurant |
| Movie Ticket Booking | movie |
| IT Helpdesk | it_helpdesk |
| Bank Credit Card | credit_card |
| College Course Advisor | course_advisor |

## Sample API Request

POST /chat

```json
{
    "bot_id": "restaurant",
    "message": "Suggest vegetarian food.",
    "conversation_id": null
}
```

A new conversation is created when
conversation_id is null.

The returned conversation_id must be reused
for subsequent messages in the same conversation.

## Conversation History Management

The application follows the OpenAI-style
conversation message format.

```json
[
    {
        "role": "system",
        "content": "Domain-specific system prompt"
    },
    {
        "role": "user",
        "content": "I prefer vegetarian food."
    },
    {
        "role": "assistant",
        "content": "Illustrative assistant response"
    }
]
```

Supported roles:

- system
- user
- assistant

The system prompt remains the first message
in the conversation history.

Conversation Buffer Memory stores previous
messages in application memory.

The complete conversation history is sent
to the LLM for each successful chat request.

Each conversation is identified using a UUID
and associated with a specific chatbot.

Conversation history is cleared when a
conversation is deleted or the server restarts.

## Prompt Engineering Techniques

The application demonstrates:

- Role Prompting
- Instruction Prompting
- Zero-shot Prompting
- One-shot Prompting
- Few-shot Prompting
- Prompt Templates
- Contextual Prompting
- Constraint-based Prompting
- Task Decomposition
- Output Format Control

Each chatbot has a separate system prompt
containing the following sections:

1. Role
2. Purpose
3. Persona
4. Rules & Constraints
5. Behaviour
6. Flow of Conversation
7. Examples
8. Output Format

## Failure-Mode Handling

### Off-Topic Queries

The chatbot politely declines unrelated
requests and redirects users to its
assigned domain.

### Ambiguous or Incomplete Queries

The chatbot asks clarification questions
instead of making unsupported assumptions.

### Unknown or Unsupported Information

The chatbot acknowledges unavailable
information instead of fabricating facts.

It suggests an appropriate next step
where necessary.

## Input Validation

The application validates:

- Empty messages.
- Whitespace-only messages.
- Message length.
- Message content.
- Chatbot identifiers.
- Conversation identifiers.
- Conversation and chatbot compatibility.
- Conversation limits.

Pydantic is used for request and
response schema validation.

## Reliability and Exception Handling

The application implements:

- API connection error handling.
- Authentication error handling.
- Rate limit error handling.
- Request timeout handling.
- Retry mechanisms.
- Exponential backoff.
- Random jitter.
- Concurrent LLM request limits.
- Invalid LLM response handling.
- Failed conversation cleanup.

Failed LLM requests do not append incomplete
conversation turns to the stored history.

## Hallucination Prevention

The system prompts instruct the LLM to:

- Avoid inventing unsupported information.
- Acknowledge knowledge limitations.
- Ask clarification questions.
- Avoid unsupported guarantees.
- Avoid false transaction confirmations.
- Stay within assigned domain boundaries.

Prompt-based restrictions reduce hallucinations
but cannot guarantee complete factual accuracy.

## Testing

Each chatbot has its own test_log.md file.

The mandatory test scenarios are:

1. Normal multi-turn conversation.
2. Off-topic query.
3. Ambiguous or incomplete query.
4. Unknown or unsupported information.

To test a chatbot:

1. Start the FastAPI application.
2. Open the chatbot interface.
3. Select the required chatbot.
4. Enter the test messages.
5. Verify the generated responses.
6. Record actual responses in the corresponding
   test_log.md file.

Use the same conversation for multi-turn tests
and start a new conversation for independent tests.

Chatbot responses are generated dynamically
through the Groq Cloud LLM.

## Security

- The Groq API key is stored in an environment variable.
- The actual API key is not hardcoded.
- The frontend communicates with the FastAPI backend.
- The Groq API key is not exposed to the frontend.
- System prompts discourage sharing confidential data.
- Sensitive banking and authentication credentials
  are not required for chatbot interactions.
- User messages are rendered as plain text.

## Assumptions and Limitations

- Internet connectivity is required.
- A valid Groq API key is required.
- The configured LLM must be available.
- Groq API rate limits may affect response generation.
- Conversation memory is stored in RAM.
- Conversation history is not permanently stored.
- No database integration is implemented.
- No live restaurant menu integration is implemented.
- No real movie booking functionality is implemented.
- No actual IT ticket creation is implemented.
- No banking transaction functionality is implemented.
- No actual college course enrollment is implemented.
- No authenticated conversation ownership is implemented.
- No dedicated PII detection or redaction is implemented.
- Prompt-based guardrails cannot guarantee complete
  security or hallucination prevention.

This application is intended for educational
and demonstration purposes.

## Future Enhancements

- Persistent conversation storage.
- Retrieval-Augmented Generation (RAG).
- LangChain and LangGraph integration.
- Tool calling.
- Streaming responses.
- User authentication.
- Human-in-the-loop workflows.
- Programmatic sensitive data detection.
- Advanced response validation.

## Author

Mamidi Varun

## Assignment

Assignment 1 - AI Chatbot Application
using FastAPI and Groq Cloud.
