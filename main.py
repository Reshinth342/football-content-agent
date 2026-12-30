"""Local editor for the football content agent."""
import os
import json
import time
import threading
from urllib.request import Request as FeedRequest, urlopen
from typing import Literal
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated
from src.agent.generator import FootballAIAgent
from src.data.models import Goals, League, Match, MatchStatus, Team, Venue

from publisher import router

app = FastAPI(title="FootyTracker", version="1.2.0")
app.include_router(router)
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
    language: Literal["en", "ta"] = "en"


@app.get("/")
def index():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/status")
def status():
    return {"ai": bool(os.getenv("GEMINI_API_KEY")), "feed": bool(os.getenv("FOOTBALL_API_KEY"))}


_feed_lock = threading.Lock()
_feed_cache = {}


def read_scores(key):
    request = FeedRequest("https://v3.football.api-sports.io/fixtures?live=all",
                          headers={"x-apisports-key": key})
    with urlopen(request, timeout=8) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise ValueError("Feed unavailable")
    scores = []
    for item in payload["response"][:100]:
        teams, goals, status = item["teams"], item["goals"], item["fixture"]["status"]
        scores.append({"home":teams["home"]["name"], "away":teams["away"]["name"],
                       "h":goals["home"], "a":goals["away"], "status":status["short"],
                       "minute":status.get("elapsed"), "league":item["league"]["name"]})
    return scores


@app.post("/live")
def live(request: Request):
    if request.headers.get("origin") != str(request.base_url).rstrip("/"):
        raise HTTPException(403)
    key = os.getenv("FOOTBALL_API_KEY")
    if not key:
        raise HTTPException(503, "Configure FOOTBALL_API_KEY and restart.")
    with _feed_lock:
        if time.monotonic() >= _feed_cache.get("until", 0):
            try:
                rows = read_scores(key)
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                raise HTTPException(502, "Check your feed subscription and connection.") from exc
            _feed_cache.update(rows=rows, fetched=time.time(), until=time.monotonic()+60)
        return {"rows":_feed_cache["rows"], "fetched":_feed_cache["fetched"]}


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
    if r.language == "ta" and r.ai:
        raise HTTPException(422, "Tamil drafts use local templates.")
    post = FootballAIAgent(api_key=None if r.ai else "").generate_fulltime_recap(match)
    score = f"{r.home} {r.h}–{r.a} {r.away}"
    if r.language == "ta":
        result = "ஆட்டம் சமனில் முடிந்தது." if r.h == r.a else f"{r.home if r.h > r.a else r.away} அணி வெற்றி பெற்றது."
        post.headline = f"முழு நேர முடிவு | {score}"
        post.content_x = f"{post.headline}\n{r.league} · {r.ground}\n{result} #கால்பந்து"
        post.content_instagram = f"{post.headline}\n\n{r.league} · {r.ground}\n{result}\n\nஇன்றைய ஆட்ட நாயகன் யார்?\n#கால்பந்து #Football"
        post.metadata["report"] = f"{r.ground} மைதானத்தில் நடைபெற்ற {r.league} போட்டியின் முடிவு {score}. {result}"
    else:
        goals = r.h + r.a
        outcome = "The sides finished level" if r.h == r.a else f"{r.home if r.h > r.a else r.away} won by {abs(r.h-r.a)} goal" + ("s" if abs(r.h-r.a)!=1 else "")
        post.metadata["report"] = f"{r.league} | {r.ground}\n\n{score}. {outcome}. " + ("Neither team scored." if not goals else f"The teams scored {goals} goal" + ("s" if goals!=1 else "") + " in total.")
    return post


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8060)
