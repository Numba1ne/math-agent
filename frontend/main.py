from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from langchain_core.messages import HumanMessage
from agent import initialize_agent

app = FastAPI()

agent_executor, system_message, _ = initialize_agent()

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend/templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("welcome.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def read_dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/topic-selection", response_class=HTMLResponse)
async def read_topic_selection(request: Request):
    return templates.TemplateResponse("topic-selection.html", {"request": request})


@app.get("/performance-analytics", response_class=HTMLResponse)
async def read_performance_analytics(request: Request):
    return templates.TemplateResponse("performance-analytics.html", {"request": request})


@app.get("/math-practice", response_class=HTMLResponse)
async def read_math_practice(request: Request):
    return templates.TemplateResponse("math-practice.html", {"request": request})


@app.get("/exam-simulation", response_class=HTMLResponse)
async def read_exam_simulation(request: Request):
    return templates.TemplateResponse("exam-simulation.html", {"request": request})


async def stream_agent_response(messages):
    async for chunk in agent_executor.astream({"messages": messages}):
        if "agent" in chunk and "messages" in chunk["agent"]:
            for message in chunk["agent"]["messages"]:
                if hasattr(message, 'content') and message.content:
                    yield message.content

@app.post("/chat")
async def chat(request: Request):
    form = await request.form()
    user_input = form["message"]

    messages = [
        system_message,
        HumanMessage(content=user_input)
    ]

    return StreamingResponse(stream_agent_response(messages), media_type="text/event-stream")
