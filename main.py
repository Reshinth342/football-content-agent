"""Local editor for the football content agent."""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated
from src.agent.generator import FootballAIAgent
from src.data.models import Goals, League, Match, MatchStatus, Team, Venue

app = FastAPI(title="FootyTracker")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=32)]


class Result(BaseModel):
    home: Name
    away: Name
    league: Name
    ground: Name
    h: int = Field(ge=0, le=99)
    a: int = Field(ge=0, le=99)
    ai: bool = False


@app.get("/")
def index():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/status")
def status():
    return {"ai": bool(os.getenv("GEMINI_API_KEY"))}


@app.post("/draft")
def draft(r: Result, request: Request):
    if request.headers.get("origin", str(request.base_url).rstrip("/")) != str(request.base_url).rstrip("/"):
        raise HTTPException(403)
    if r.home.casefold() == r.away.casefold():
        raise HTTPException(422, "Enter two different clubs.")
    match = Match(fixture_id=1, league=League(id=1, name=r.league),
                  home_team=Team(id=1, name=r.home), away_team=Team(id=2, name=r.away),
                  goals=Goals(home=r.h, away=r.a), status=MatchStatus(short="FT", long="Full Time"),
                  venue=Venue(name=r.ground))
    return FootballAIAgent(api_key=None if r.ai else "").generate_fulltime_recap(match)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8060)
