"""Approval-only social delivery. Queued posts live for one server session."""
import os
import re
import time
import threading
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

router = APIRouter(prefix="/publish")
lock = threading.Lock()
queue = {}


class Post(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    id: UUID
    network: Literal["X", "Instagram"]
    account: str = Field(min_length=1, max_length=60)
    text: str = Field(min_length=1, max_length=2200)
    image: str = Field(default="", max_length=2048)
    due: float
    approved: Literal[True]
    live: bool


def account(network):
    if os.getenv("FOOTY_LIVE") != "1":
        return ""
    if network == "X":
        name = os.getenv("X_USERNAME", "").lstrip("@")
        if os.getenv("X_USER_TOKEN") and re.fullmatch(r"[A-Za-z0-9_]{1,15}", name):
            return "@" + name
    elif (os.getenv("IG_ACCESS_TOKEN") and os.getenv("IG_USER_ID", "").isdigit()
          and re.fullmatch(r"v\d+\.\d+", os.getenv("META_GRAPH_VERSION", ""))):
        return os.environ["IG_USER_ID"]
    return ""


def deliver(post):
    """Never retry a publishing request. A timeout may mean a successful post."""
    if not post.live:
        return "Simulation complete"
    if post.account != account(post.network) or not post.account:
        raise ValueError("Account changed")
    with httpx.Client(timeout=15, follow_redirects=False, trust_env=False) as client:
        if post.network == "X":
            headers = {"Authorization": "Bearer " + os.environ["X_USER_TOKEN"]}
            user = client.get("https://api.x.com/2/users/me", headers=headers).raise_for_status().json()
            if "@" + user["data"]["username"].lower() != post.account.lower():
                raise ValueError("Account mismatch")
            result = client.post("https://api.x.com/2/tweets", headers=headers,
                                 json={"text":post.text}).raise_for_status().json()
            return "Published · " + str(result["data"]["id"])
        base = "https://graph.facebook.com/" + os.environ["META_GRAPH_VERSION"]
        headers = {"Authorization": "Bearer " + os.environ["IG_ACCESS_TOKEN"]}
        path = base + "/" + post.account
        container = client.post(path + "/media", headers=headers, data={
            "image_url":post.image, "caption":post.text
        }).raise_for_status().json()["id"]
        if not str(container).isdigit():
            raise ValueError("Invalid container")
        for _ in range(6):
            state = client.get(base + "/" + str(container), headers=headers,
                               params={"fields":"status_code"}).raise_for_status().json()["status_code"]
            if state == "FINISHED":
                break
            if state != "IN_PROGRESS":
                raise ValueError("Media unavailable")
            time.sleep(5)
        else:
            raise TimeoutError()
        result = client.post(path + "/media_publish", headers=headers,
                             data={"creation_id":container}).raise_for_status().json()
        return "Published · " + str(result["id"])


def run_once(key):
    with lock:
        row = queue[key]
        post = row["post"]
        if row["state"] != "Scheduled":
            return
        if time.time() < post.due:
            arm(key, post.due - time.time())
            return
        if time.time() - post.due > 120:
            row["state"] = "Expired · review again"
            return
        row["state"] = "Sending" if post.live else "Simulating"
    try:
        status = deliver(post)
    except Exception:
        status = "Unconfirmed · check your account before trying again"
    with lock:
        row["state"] = status


def arm(key, delay):
    timer = threading.Timer(max(0, delay), run_once, args=[key])
    timer.daemon = True
    queue[key]["timer"] = timer
    timer.start()


def same_origin(request):
    if request.headers.get("origin") != str(request.base_url).rstrip("/"):
        raise HTTPException(403, "Use the local match desk.")


@router.post("/status")
def status(request: Request):
    same_origin(request)
    with lock:
        return {"accounts":{n:account(n) for n in ["X","Instagram"]},
                "items":[{**row["post"].model_dump(), "state":row["state"]}
                         for row in reversed(list(queue.values()))]}


@router.post("/schedule")
def schedule(post: Post, request: Request):
    same_origin(request)
    delay = post.due - time.time()
    if not -10 <= delay <= 7 * 86400:
        raise HTTPException(422, "Choose a time within the next seven days.")
    if not post.text.strip() or (post.network == "X" and (len(post.text) > 280 or post.image)):
        raise HTTPException(422, "Enter a caption. X supports text only, up to 280 characters here.")
    if post.network == "Instagram":
        try:
            url = urlsplit(post.image)
            valid = url.scheme == "https" and url.hostname and not url.username and not url.password
        except ValueError:
            valid = False
        if not valid:
            raise HTTPException(422, "Supply a public HTTPS JPEG URL for Instagram.")
    expected = account(post.network) if post.live else "Practice"
    if not expected or post.account != expected:
        raise HTTPException(403, "Account unavailable or changed. Review again.")
    key = str(post.id)
    with lock:
        if len(queue) >= 200:
            raise HTTPException(409, "This session has reached its queue limit.")
        if key in queue or any(
            row["state"] not in ("Cancelled", "Expired · review again")
            and (p.network, p.live, p.text, p.image) == (post.network, post.live, post.text, post.image)
            and abs(post.due - p.due) < 120 for row in queue.values() for p in [row["post"]]
        ):
            raise HTTPException(409, "This post is already queued. Check its status.")
        queue[key] = {"post":post, "state":"Scheduled"}
        arm(key, delay)
    return {"id":key}


@router.post("/cancel/{key}")
def cancel(key: UUID, request: Request):
    same_origin(request)
    with lock:
        row = queue.get(str(key))
        if not row or row["state"] != "Scheduled":
            raise HTTPException(409, "This item is no longer pending.")
        row["timer"].cancel()
        row["state"] = "Cancelled"
    return {"cancelled":True}
