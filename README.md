# Ecommerce Support Agent
A small multi-agent support bot: a Streamlit chat UI talks to a FastAPI backend, where a Managing Agent routes each message to an Order Agent (cart + order lookups) or a Support Agent (FAQ answers + Gmail escalation).
# NexaShop – AI-Powered Ecommerce Support Multi-Agent System

<p align="center">

**An intelligent ecommerce customer support platform powered by CrewAI, DeepSeek, FastMCP, RAG, FastAPI, Streamlit and Gmail API.**

</p>

<p align="center">

![Python](https://img.shields.io/badge/Python-3.13-blue)
![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-purple)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B)
![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek-blue)
![MCP](https://img.shields.io/badge/MCP-FastMCP-orange)
![Gmail API](https://img.shields.io/badge/Email-Gmail%20API-red)

</p>

---

## 1. Project Overview

**NexaShop** is an AI-powered ecommerce customer support system that uses multiple specialized AI agents to automate customer service operations.

The application allows customers to interact with an intelligent support assistant through a Streamlit web interface.

CrewAI coordinates specialized agents, DeepSeek provides language intelligence, and FastMCP connects the agents to existing ecommerce business tools.

The system supports:

- Customer order enquiries.
- Order and delivery information lookup.
- Shopping cart management.
- Return and refund policy enquiries.
- FAQ and knowledge-base retrieval using RAG-oriented tools.
- Automatic escalation of unresolved customer issues through Gmail API.
- Human support notification.
- Customer-facing responses through a web-based chat interface.

The primary objective is to combine AI reasoning, multi-agent collaboration, knowledge retrieval and business automation into one ecommerce customer support application.

## 2. Key Features

### Multi-Agent AI System

Three specialized CrewAI agents collaborate using a sequential workflow.

### DeepSeek Integration

Uses the DeepSeek API through an OpenAI-compatible Python client.

### MCP Tool Integration

Uses FastMCP to expose existing ecommerce business functions to the AI system.

### RAG / Knowledge Retrieval

Uses the existing FAQ retrieval tool to obtain documented ecommerce information and policies.

### Gmail API Automation

Uses OAuth 2.0 and Gmail API to send customer escalation emails.

### FastAPI Backend

Provides REST API endpoints for communication between the frontend and AI workflow.

### Streamlit Customer Portal

Provides an interactive customer support interface with:

- Chat history.
- Customer support categories.
- Order enquiries.
- Shopping cart requests.
- Return and refund queries.
- Support escalation requests.
- API connection status.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Main programming language |
| CrewAI | Multi-agent orchestration |
| DeepSeek | Large language model |
| OpenAI-compatible SDK | DeepSeek API communication |
| FastMCP | MCP server and tool integration |
| FastAPI | Backend REST API |
| Streamlit | Customer-facing web interface |
| RAG | Knowledge retrieval |
| Gmail API | Email escalation |
| Google OAuth 2.0 | Gmail authentication |
| Pandas | Data processing |
| PyPDF | PDF document extraction |
| Requests | HTTP communication |
| Python Dotenv | Environment configuration |

---

## 4. System Architecture

```text
                    CUSTOMER
                       |
                       v
             STREAMLIT CUSTOMER UI
                       |
                       v
                 FASTAPI BACKEND
                       |
                       v
             CREWAI ORCHESTRATION
                       |
          +------------+------------+
          |            |            |
          v            v            v
      ORDER        CUSTOMER      OPERATIONS
      AGENT         SUPPORT       MANAGER
                     AGENT
                       |
                       v
                  DEEPSEEK LLM
                       |
                       v
                  FASTMCP SERVER
                       |
          +------------+------------+
          |            |            |
          v            v            v
     LOOKUP_ORDER  ADD_TO_CART  SEARCH_FAQ
                       |
                       v
              ESCALATE_TO_SUPPORT
                       |
                       v
                   GMAIL API
                       |
                       v
                HUMAN SUPPORT
```

### Workflow Explanation

1. The customer submits a question through Streamlit.
2. Streamlit sends the message to FastAPI.
3. FastAPI invokes the CrewAI customer support workflow.
4. CrewAI coordinates the three specialized agents.
5. The agents use DeepSeek for reasoning.
6. FastMCP exposes the ecommerce business tools.
7. The relevant agent executes the required tool.
8. FAQ retrieval provides documented policy information when relevant.
9. Unresolved issues can be escalated through Gmail API.
10. The Operations Manager reviews the results.
11. FastAPI returns the final response to Streamlit.

---

## 5. CrewAI Multi-Agent Architecture

NexaShop implements three specialized CrewAI agents.

### Agent 1 – Ecommerce Order Management Specialist

**Role:** Investigate customer order-related questions.

Responsibilities:

- Retrieve actual order information.
- Investigate shipment and delivery enquiries.
- Handle order-related investigations.
- Identify missing order information.
- Avoid inventing order details or tracking information.

Assigned MCP tool:

`lookup_order`

### Agent 2 – Ecommerce Customer Support Specialist

**Role:** Resolve customer support enquiries.

Responsibilities:

- Answer store policy questions.
- Retrieve return and refund information.
- Manage customer cart requests.
- Use FAQ knowledge retrieval.
- Identify unresolved customer issues.
- Escalate appropriate cases through Gmail.

Assigned MCP tools:

- `add_to_cart`
- `search_faq`
- `escalate_to_support`

### Agent 3 – Ecommerce Operations Manager

**Role:** Review agent findings and prepare the final customer response.

Responsibilities:

- Review order investigation results.
- Review customer support findings.
- Validate the final response.
- Prevent unsupported claims.
- Confirm email escalation only when the actual Gmail tool result indicates success.
- Produce concise and professional customer-facing answers.

### CrewAI Execution Process

The workflow uses:

`Process.sequential`

Execution order:

1. Order investigation.
2. Customer support investigation.
3. Operations Manager review.
4. Final customer response.

---

## 6. FastMCP Tools

NexaShop uses four existing MCP tools.

| MCP Tool | Description |
|---|---|
| `lookup_order` | Retrieves actual order information |
| `add_to_cart` | Adds products to the ecommerce shopping cart |
| `search_faq` | Retrieves FAQ and ecommerce policy information |
| `escalate_to_support` | Sends unresolved issues to human support using Gmail API |

MCP server location:

`ecommerce_mcp/server.py`

The CrewAI workflow connects to this existing server through the CrewAI MCP adapter.

This avoids duplicating business logic across different agents.

---

## 7. RAG and Knowledge Retrieval

NexaShop uses FAQ-based knowledge retrieval to provide information grounded in documented ecommerce policies.

The `search_faq` MCP tool supports customer enquiries involving:

- Return policies.
- Refund procedures.
- Ecommerce FAQs.
- Store policies.
- Relevant support documentation.

The customer support agent uses retrieved information to answer relevant questions.

The system should not invent policies, refund decisions, delivery dates or unsupported customer commitments.

**Note:** The documented implementation uses the existing FAQ retrieval tool. Additional vector-store or document-indexing infrastructure should only be listed once implemented and verified.

---

## 8. Gmail API Integration

NexaShop integrates Gmail using the Gmail API and Google OAuth 2.0.

### Features

- OAuth 2.0 browser authorization.
- Gmail API authentication.
- Access-token management.
- Refresh-token support.
- Automatic token refresh.
- Structured customer escalation emails.
- Gmail API message sending.
- Message ID returned after successful API submission.

### Email Escalation Architecture

```text
Customer Issue
      |
      v
Support Agent
      |
      v
Investigation
      |
      v
Issue Unresolved
      |
      v
FastMCP Escalation Tool
      |
      v
Gmail API
      |
      v
Human Support
      |
      v
Actual Delivery Result
```

### Gmail Configuration

The application loads OAuth configuration from `.env`.

The locally generated `token.json` stores the OAuth authorization information.

The Gmail sending function is implemented in:

`backend/tools/gmail_tools.py`

The escalation function is implemented in:

`backend/agents/agents.py`

The MCP wrapper is implemented in:

`ecommerce_mcp/server.py`

The application must only report a successful escalation when Gmail returns:

`ESCALATION_SUCCESS`

A failed email operation must be reported as:

`ESCALATION_FAILED`

The Gmail API test and the complete MCP-to-Gmail escalation workflow must be treated as separate tests.

---

## 9. Project Folder Structure

```text
Ecommerce-Support-Agent/
│
├── backend/
│   │
│   ├── agents/
│   │   └── agents.py
│   │
│   ├── api/
│   │   └── main.py
│   │
│   ├── crew/
│   │   ├── __init__.py
│   │   └── workflow.py
│   │
│   └── tools/
│       └── gmail_tools.py
│
├── ecommerce_mcp/
│   ├── server.py
│   ├── gemini_mcp_agent.py
│   └── client_test.py
│
├── frontend/
│   ├── app.py
│   └── ecommerce_support_app.py
│
├── data/
│   └── Ecommerce knowledge and order data
│
├── gmail_oauth_setup.py
├── test_gmail_send.py
├── test_crewai_mcp.py
├── requirements.txt
├── .env
├── .gitignore
├── .dockerignore
└── README.md
```

Some files in this structure are optional or legacy development files. The main application entry points are:

- Backend: `backend/api/main.py`
- CrewAI workflow: `backend/crew/workflow.py`
- MCP server: `ecommerce_mcp/server.py`
- Gmail integration: `backend/tools/gmail_tools.py`
- Frontend: `frontend/ecommerce_support_app.py`

---

## 10. Installation and Setup

### Prerequisites

- Python 3.13.
- Git.
- DeepSeek API credentials.
- Google Cloud project.
- Gmail account.
- OAuth Desktop application credentials.

### Step 1 – Clone the Repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project:

```powershell
cd Ecommerce-Support-Agent
```

### Step 2 – Create a Python Virtual Environment

Use Python 3.13:

```powershell
py -3.13 -m venv .venv313
```

Activate the environment:

```powershell
.\.venv313\Scripts\Activate.ps1
```

Verify:

```powershell
python --version
```

Expected:

```text
Python 3.13.x
```

**Important:** Use this same Python environment to run CrewAI, FastAPI and Streamlit.

### Step 3 – Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project requirements:

```powershell
python -m pip install -r requirements.txt
```

Install the CrewAI MCP adapter:

```powershell
python -m pip install "crewai-tools[mcp]"
```

### Step 4 – Verify Dependencies

```powershell
python -c "import crewai, fastapi, streamlit, fastmcp, openai; print('NexaShop dependencies verified')"
```

Expected:

```text
NexaShop dependencies verified
```

---

## 11. Environment Configuration

Create a `.env` file in the project root.

Use the following template:

```env
# ==========================================
# DEEPSEEK CONFIGURATION
# ==========================================

DEEPSEEK_API_KEY=YOUR_DEEPSEEK_API_KEY

DEEPSEEK_MODEL=deepseek-flash

DEEPSEEK_BASE_URL=https://api.deepseek.com


# ==========================================
# GMAIL OAUTH CONFIGURATION
# ==========================================

GMAIL_OAUTH_CLIENT_ID=YOUR_DESKTOP_CLIENT_ID

GMAIL_OAUTH_CLIENT_SECRET=YOUR_DESKTOP_CLIENT_SECRET

GMAIL_OAUTH_AUTH_URI=https://accounts.google.com/o/oauth2/auth

GMAIL_OAUTH_TOKEN_URI=https://oauth2.googleapis.com/token

GMAIL_OAUTH_REDIRECT_URI=http://localhost

GMAIL_OAUTH_SCOPES=https://www.googleapis.com/auth/gmail.send

GMAIL_OAUTH_TOKEN_FILE=token.json


# ==========================================
# GMAIL CONFIGURATION
# ==========================================

GMAIL_ADDRESS=YOUR_GMAIL_ADDRESS

ESCALATION_TO=YOUR_SUPPORT_EMAIL


# ==========================================
# FRONTEND CONFIGURATION
# ==========================================

API_BASE_URL=http://127.0.0.1:8766
```

Replace the placeholder values with your own credentials.

Never commit `.env`, `token.json`, OAuth secrets or API keys to GitHub.

### Google OAuth Setup

1. Open Google Cloud Console.
2. Select the correct project.
3. Configure the OAuth consent screen.
4. Create an OAuth client with application type Desktop app.
5. Configure the Gmail sending scope.
6. Add the authorized Google account under Test users when using Testing mode.
7. Save the Client ID and Client Secret in `.env`.

Run the OAuth setup:

```powershell
python .\gmail_oauth_setup.py
```

Complete the authorization in your browser.

The OAuth token should be stored locally in `token.json`.

**Security:** Keep the token file private. For production deployment, use a properly secured server-side OAuth flow or securely migrate the existing authorized credentials.

---

## 12. Running the Application

Run FastAPI and Streamlit in separate PowerShell terminals.

Both must use the same `.venv313` environment.

### Terminal 1 – FastAPI Backend

Activate Python 3.13:

```powershell
.\.venv313\Scripts\Activate.ps1
```

Start the API:

```powershell
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8766
```

Backend URL:

`http://127.0.0.1:8766`

Swagger documentation:

`http://127.0.0.1:8766/docs`

ReDoc documentation:

`http://127.0.0.1:8766/redoc`

Health endpoint:

`http://127.0.0.1:8766/health`

Keep this terminal open.

### Terminal 2 – Streamlit Frontend

Activate the same environment:

```powershell
.\.venv313\Scripts\Activate.ps1
```

Set the backend URL:

```powershell
$env:API_BASE_URL="http://127.0.0.1:8766"
```

Start Streamlit:

```powershell
python -m streamlit run frontend/ecommerce_support_app.py --server.port 8504
```

Frontend URL:

`http://localhost:8504`

The selected ports can be changed if another application is already using them.

**Important:** When changing the backend port, update `API_BASE_URL` in `.env` or in the Streamlit process environment.

---

## 13. API Endpoints

FastAPI exposes the following endpoints.

| HTTP Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Backend health check |
| POST | `/chat` | Customer support conversation |

### Root Endpoint

```http
GET /
```

Returns application information and running status.

### Health Endpoint

```http
GET /health
```

Checks backend availability and reports configured application components.

### Chat Endpoint

```http
POST /chat
```

Request:

```json
{
  "message": "What is your general return policy?"
}
```

Example response structure:

```json
{
  "reply": "Your verified return policy...",
  "route": "CREWAI_DEEPSEEK_MCP"
}
```

The reply is produced by the CrewAI workflow.

---

## 14. Testing

### Test 1 – Python Syntax

```powershell
python -m py_compile .\backend\api\main.py
```

```powershell
python -m py_compile .\backend\crew\workflow.py
```

```powershell
python -m py_compile .\backend\tools\gmail_tools.py
```

### Test 2 – CrewAI Import

```powershell
python -c "from backend.crew.workflow import run_customer_support; print('CrewAI workflow READY')"
```

### Test 3 – FastMCP Tool Discovery

```powershell
python .\test_crewai_mcp.py
```

Expected tools:

```text
lookup_order
add_to_cart
search_faq
escalate_to_support
```

### Test 4 – FastAPI Health

```powershell
Invoke-RestMethod http://127.0.0.1:8766/health
```

### Test 5 – Chat API

```powershell
$body = @{
    message = "What is your general return policy?"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8766/chat" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

### Test 6 – Gmail Standalone Test

Before running the email test, check the recipient in `test_gmail_send.py`.

Run:

```powershell
python .\test_gmail_send.py
```

This sends a real test email.

Do not repeatedly execute the test unless additional emails are intended.

### Test 7 – Full Customer Workflow

Open:

`http://localhost:8504`

Test the following customer questions:

**General return policy**

```text
What is your general return policy?
```

**Order tracking**

```text
Please check the delivery status of order ORD-1001.
```

Use an actual order ID present in your dataset.

**Shopping cart**

```text
Add 2 wireless headphones to my cart.
```

Provide the actual product SKU, marketplace, quantity and price if required.

**Human support escalation**

Use a controlled test issue and verify the actual Gmail tool response and resulting email.

---

## 15. Security Considerations

For safe application operation:

- Never expose DeepSeek API keys.
- Never commit `.env` to GitHub.
- Never commit `token.json`.
- Never commit `credentials.json`.
- Keep OAuth credentials outside public source code.
- Validate customer messages and cart inputs.
- Protect order information and customer details.
- Restrict CORS origins in production.
- Add proper customer authentication before public access.
- Use HTTPS for public deployment.
- Protect backend endpoints from unauthorized use.
- Do not claim that an email was sent unless Gmail API returns a successful result.
- Avoid duplicate escalation attempts.

The local Desktop OAuth setup is intended for development. A production server requires secure server-side authorization and credential management.

---

## 16. GitHub Configuration

Recommended `.gitignore`:

```gitignore
# Virtual environments
.venv/
.venv313/
venv/

# Python generated files
__pycache__/
*.py[cod]
*.log

# Secrets
.env
.env.*
!.env.example

# Google OAuth
credentials.json
token.json

# Streamlit secrets
.streamlit/secrets.toml

# IDE files
.vscode/
.idea/

# OS files
.DS_Store
Thumbs.db

# Test output
.pytest_cache/
.coverage
```

Before committing, check:

```powershell
git status
```

Confirm that `.env`, `token.json` and `credentials.json` are not listed as files to upload.

Recommended commit:

```powershell
git add README.md requirements.txt .gitignore .dockerignore backend ecommerce_mcp frontend
git commit -m "Build NexaShop CrewAI ecommerce support system"
git push origin main
```

Do not add your environment files or secrets to Git.

---

## 17. Project Implementation Status

The following summarizes the development and testing completed so far.

| Feature | Development status |
|---|---|
| DeepSeek API integration | Tested successfully |
| Python 3.13 environment | Created |
| CrewAI installation | Verified |
| CrewAI three-agent workflow | Direct workflow test passed |
| FastMCP integration | Four tools discovered |
| FAQ knowledge retrieval | Tested |
| Gmail OAuth authentication | Successful |
| Standalone Gmail API sending | Successful |
| FastAPI Swagger documentation | Working |
| FastAPI health check | Working |
| Streamlit frontend | Loaded locally |
| Streamlit to CrewAI chat | Customer policy response received |
| Full MCP-to-Gmail escalation through Streamlit | Pending end-to-end verification |
| Production security hardening | Pending |
| Public VPS deployment | Pending |

The API must be started using the Python 3.13 `.venv313` environment because CrewAI is installed there. Running FastAPI using the previous Python 3.15 `.venv` causes `ModuleNotFoundError: No module named 'crewai'`.

This distinction is important for reproducing the working development setup.

---

## 18. Future Enhancements

Potential improvements include:

- Persistent chat memory.
- Customer authentication.
- Customer order history dashboard.
- Enhanced cart management UI.
- Advanced product RAG.
- Vector database integration where required.
- Human support ticket dashboard.
- Gmail escalation tracking.
- Conversation analytics.
- Multi-marketplace integration.
- Docker-based deployment.
- HTTPS and reverse proxy configuration.
- Automated integration testing.
- Production monitoring.

These are planned improvements and should not be considered implemented features until tested.

---

## 19. Project Conclusion

**NexaShop – AI-Powered Ecommerce Support Multi-Agent System**

NexaShop demonstrates the use of modern AI technologies to automate ecommerce customer support.

By combining CrewAI, DeepSeek, FastMCP, RAG, FastAPI, Streamlit and Gmail API, the project brings together multi-agent reasoning, knowledge retrieval, business-tool execution and human escalation within a unified application.

The system aims to provide accurate, context-aware and actionable customer service while allowing unresolved issues to be referred to human support.

**Built with Python | CrewAI | DeepSeek | FastMCP | FastAPI | Streamlit | RAG | Gmail API**

---

<p align="center">

**NexaShop – Smarter Support. Better Customer Experience.**

</p>
