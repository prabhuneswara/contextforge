
import time
import asyncio
import logging
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from langchain_core.messages import ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

from agent import create_contextforge_agent

import sys

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("contextforge")

agent = None
available_tools = []
activity = []

request_lock = asyncio.Lock()


@asynccontextmanager
async def lifespan(app: FastAPI):

    global agent, available_tools

    agent = await create_contextforge_agent()

    client = MultiServerMCPClient({
        "contextforge": {
            "command": sys.executable,
            "args": [str(BASE_DIR / "server.py")],
            "transport": "stdio"
        }
    })

    tools = await client.get_tools()

    available_tools = [
        {
            "name": tool.name,
            "description": tool.description
        }
        for tool in tools
    ]

    print("ContextForge backend is ready.")

    yield

    agent = None


app = FastAPI(
    title="ContextForge",
    description="MCP-Powered AI Developer Agent",
    version="1.0.0",
    lifespan=lifespan
)


app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=4000
    )


@app.get("/")
async def home():

    return FileResponse(
        BASE_DIR / "static" / "index.html"
    )


@app.get("/api/health")
async def health():

    return {
        "status": "online" if agent else "offline",
        "project": "ContextForge",
        "tools": len(available_tools),
        "integrations": [
            "GitHub",
            "Local Workspace",
            "SQLite"
        ]
    }


@app.get("/api/tools")
async def get_tools():

    return {
        "total": len(available_tools),
        "tools": available_tools
    }


@app.get("/api/activity")
async def get_activity():

    return {
        "total": len(activity),
        "activity": list(reversed(activity))
    }


@app.post("/api/chat")
async def chat(request: ChatRequest):

    if agent is None:
        raise HTTPException(
            status_code=503,
            detail="AI agent is not ready."
        )

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    async with request_lock:

        start_time = time.perf_counter()

        try:

            result = await asyncio.wait_for(
                agent.ainvoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": question
                            }
                        ]
                    },
                    config={"recursion_limit": 12}
                ),
                timeout=120
            )

            tool_calls = []
            tool_results = []

            for message in result["messages"]:

                for call in getattr(
                    message, "tool_calls", []
                ):

                    tool_calls.append({
                        "name": call["name"],
                        "arguments": call["args"],
                        "id": call.get("id")
                    })

                if isinstance(message, ToolMessage):

                    tool_results.append({
                        "name": message.name,
                        "tool_call_id": message.tool_call_id,
                        "result": message.content,
                        "status": getattr(
                            message, "status", "success"
                        )
                    })

            latency = round(
                time.perf_counter() - start_time,
                2
            )

            answer = result["messages"][-1].content

            response = {
                "question": question,
                "answer": answer,
                "tool_calls": tool_calls,
                "tool_results": tool_results,
                "tools_used": len(tool_calls),
                "execution_time": latency
            }

            activity.append({
                "question": question,
                "tools_used": len(tool_calls),
                "tools": [
                    call["name"]
                    for call in tool_calls
                ],
                "execution_time": latency,
                "status": "completed",
                "timestamp": time.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            })

            if len(activity) > 50:
                activity.pop(0)

            return response

        except asyncio.TimeoutError:

            raise HTTPException(
                status_code=504,
                detail="Agent execution timed out."
            )

        except Exception:

            logger.exception("Agent execution failed")

            raise HTTPException(
                status_code=502,
                detail="Agent execution failed. Check the terminal."
            )
