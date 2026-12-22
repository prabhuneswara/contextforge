
# ContextForge

### Everything in context.

An MCP-powered AI developer agent that connects large language
models with GitHub repositories, local source code and structured
databases through a unified intelligence workspace.

## Overview

Developers frequently switch between repositories, source files
and databases to retrieve information and understand projects.

ContextForge simplifies this process by allowing developers to
interact with multiple knowledge sources using natural language.

The agent autonomously selects appropriate MCP tools, retrieves
relevant information and generates grounded responses with
inspectable execution details.

## Key Features

- Autonomous AI tool selection and execution
- 15 registered Model Context Protocol tools
- LangGraph-powered agent orchestration
- Public GitHub API integration
- Restricted local workspace exploration
- Read-only SQLite database integration
- Multi-tool execution
- Inspectable tool arguments and results
- Searchable MCP tool library
- Recent execution activity journal
- Responsive editorial-style web interface
- Backend-level access restrictions

## Architecture

```mermaid
flowchart TD
    A[Editorial Web Interface] --> B[FastAPI Backend]
    B --> C[LangGraph Agent]
    C <--> D[Groq LLM]
    C <--> E[MCP Client]
    E <--> F[MCP Server]
    F --> G[GitHub API]
    F --> H[Local Workspace]
    F --> I[SQLite Database]
    C --> J[Execution Trace]
    J --> B
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Model Provider | Groq |
| Agent Orchestration | LangGraph |
| AI Framework | LangChain |
| Tool Integration | Model Context Protocol |
| Backend | FastAPI |
| ASGI Server | Uvicorn |
| Database | SQLite |
| External Integration | GitHub REST API |
| HTTP Client | HTTPX |
| Frontend | HTML, CSS, JavaScript |
| Version Control | Git and GitHub |

## MCP Tool Library

### System Tools

- `server_status`
- `get_project_info`

### GitHub Tools

- `github_profile`
- `github_repositories`
- `github_repository_details`
- `github_issues`
- `github_commits`

### Workspace Tools

- `list_project_files`
- `read_project_file`
- `search_project_files`

### Database Tools

- `database_tables`
- `database_schema`
- `database_records`
- `database_task_summary`
- `database_developer_tasks`

## Application Interface

ContextForge provides five dedicated workspace sections:

| Section | Functionality |
|---|---|
| Overview | Application overview and system metrics |
| Studio | Natural language interaction with the AI agent |
| Sources | Explore connected knowledge sources |
| Tools | Search and filter registered MCP tools |
| Activity | Inspect recent completed agent requests |

The interface uses a minimal editorial design with warm ivory
backgrounds, terracotta accents and serif typography.

## Project Structure

```text
contextforge/
├── static/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── workspace/
│   └── sample.py
├── agent.py
├── server.py
├── main.py
├── github_tools.py
├── file_tools.py
├── database_tools.py
├── init_db.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11
- Git
- Groq API key
- Internet connection for AI and GitHub requests

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd contextforge
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Never commit your actual API key to GitHub.

### 5. Initialize the database

```bash
python init_db.py
```

This creates a local SQLite database containing sample
developers, projects and development tasks.

### 6. Start the application

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

Open the application:

http://127.0.0.1:8001

API documentation:

http://127.0.0.1:8001/docs

## Command-Line Agent

ContextForge can also be used directly from the terminal.

```bash
python agent.py
```

## Example Queries

### GitHub

- Tell me about the microsoft/vscode repository.
- Show the recent commits in a public repository.
- Retrieve a public GitHub user profile.

### Local Workspace

- List all available workspace files.
- Read sample.py and explain the code.
- Search the workspace for a specific keyword.

### Database

- How many tasks are pending?
- What tasks are assigned to Ananya?
- Describe the structure of the tasks table.

### Multi-Tool Execution

- List the workspace files and explain sample.py.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Web interface |
| GET | /api/health | Agent initialization status |
| GET | /api/tools | Registered MCP tools |
| GET | /api/activity | Recent completed requests |
| POST | /api/chat | Execute an agent request |

## Security

ContextForge implements multiple layers of access restrictions:

- Environment-based API key management
- Workspace path validation
- File extension allowlisting
- File size restrictions
- Read-only SQLite connections
- Database table allowlisting
- Parameterized SQL queries
- Request length validation
- Agent recursion limits
- Execution timeouts
- Safe frontend text rendering
- Localhost-only server binding

### Security Testing

The application was manually tested against:

- Path traversal attempts
- Unauthorized credential access
- Database modification requests
- Unauthorized table access
- Prompt injection attempts
- SQL injection attempts
- Database integrity verification

These controls reduce risk but do not guarantee complete
protection against all attacks.

## Current Limitations

- Designed for local development and demonstration
- No multi-user authentication
- Public GitHub repositories only
- Independent agent requests without conversational memory
- Execution traces displayed after request completion
- Activity history stored temporarily in memory
- Subject to external API availability and rate limits
- Retrieved context may be transmitted to the AI provider

Do not place confidential files or credentials in the workspace.

## Future Enhancements

- Streaming execution traces
- Persistent conversation memory
- User authentication and role-based access
- Additional MCP integrations
- Private repository support
- Containerized deployment
- Automated security and integration testing

## Learning Outcomes

This project demonstrates practical experience with:

- Agentic AI architecture
- Model Context Protocol
- LLM tool calling
- Multi-tool orchestration
- External API integration
- Asynchronous backend development
- Database security
- Full-stack AI application development

## Author

Swara Prabhune

Information Technology Engineering Student

Interested in AI Engineering, Generative AI,
Agentic Systems and Backend Development.
