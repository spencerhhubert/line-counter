from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

from line_counter.charts import buildChartPayload
from line_counter.config import DEFAULT_BRANCH
from line_counter.counting import buildCurrentReport
from line_counter.git_history import buildHistoryReport

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent / "templates"))


def createApp(repo_root: Path, branch: str = DEFAULT_BRANCH) -> FastAPI:
    app = FastAPI(title="line-counter")
    current_report = buildCurrentReport(repo_root)
    history_report = buildHistoryReport(repo_root, branch)
    chart_payload = buildChartPayload(current_report, history_report)

    @app.get("/")
    def index(request: Request) -> object:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "repo_root": str(repo_root),
                "branch": branch,
                "current_report": current_report,
                "history_report": history_report,
                "chart_payload": chart_payload,
            },
        )

    return app
