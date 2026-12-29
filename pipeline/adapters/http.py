"""One remote create attempt. Never expose response bodies, headers or URLs in errors."""
import os
import re
import time

import requests
from requests_oauthlib import OAuth1

from pipeline.adapters.base import PublishResult


def request(method, url, **kwargs):
    response = requests.request(method, url, timeout=(10, 35), allow_redirects=False, **kwargs)
    if not 200 <= response.status_code < 300:
        raise ValueError("Remote request rejected")
    return response


def bearer(token):
    return {"Authorization": "Bearer " + os.environ[token]}


def graph(path, **data):
    method = "POST" if data else "GET"
    version = os.getenv("META_GRAPH_VERSION") or "v27.0"
    if not re.fullmatch(r"v\d+\.\d+", version):
        raise ValueError("Invalid Graph version")
    result = request(method, f"https://graph.facebook.com/{version}/{path}",
                     headers=bearer("META_PAGE_ACCESS_TOKEN"), data=data).json()
    if "error" in result:
        raise ValueError("Graph error")
    return result


def container(user, **data):
    cid = graph(user + "/media", **data)["id"]
    for _ in range(24):
        status = graph(cid + "?fields=status_code")["status_code"]
        if status == "FINISHED":
            return cid
        if status != "IN_PROGRESS":
            raise ValueError("Container unavailable")
        time.sleep(5)
    raise TimeoutError()


def create(platform, text, assets):
    env = os.environ
    if platform == "x":
        auth = OAuth1(env["X_API_KEY"], env["X_API_SECRET"],
                      env["X_ACCESS_TOKEN"], env["X_ACCESS_SECRET"])
        response = request("POST", "https://api.x.com/2/tweets", auth=auth, json={"text": text})
        pid = response.json()["data"]["id"]
        url = f"https://x.com/i/web/status/{pid}"
    elif platform == "linkedin":
        headers = bearer("LINKEDIN_ACCESS_TOKEN")
        headers.update({"LinkedIn-Version": env.get("LINKEDIN_VERSION") or "202604",
                        "X-Restli-Protocol-Version": "2.0.0"})
        commentary = re.sub(r"([\\|{}@\[\]()<>#*~_])", r"\\\1", text)
        response = request("POST", "https://api.linkedin.com/rest/posts", headers=headers,
                           json={"author": env["LINKEDIN_AUTHOR_URN"], "commentary": commentary,
                                 "visibility": "PUBLIC", "distribution": {"feedDistribution": "MAIN_FEED",
                                 "targetEntities": [], "thirdPartyDistributionChannels": []},
                                 "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False})
        pid = response.headers["x-restli-id"]
        url = f"https://www.linkedin.com/feed/update/{pid}/"
    elif platform == "facebook":
        pid = graph(env["FB_PAGE_ID"] + "/feed", message=text)["id"]
        url = "https://www.facebook.com/" + pid.replace("_", "/posts/")
    elif platform == "instagram":
        if len(assets or []) != 5 or any(not a.startswith("https://") for a in assets):
            raise ValueError("Five public slides required")
        user = env["IG_USER_ID"]
        children = [container(user, image_url=a, is_carousel_item="true") for a in assets]
        parent = container(user, media_type="CAROUSEL", children=",".join(children), caption=text)
        pid = graph(user + "/media_publish", creation_id=parent)["id"]
        try:
            url = graph(pid + "?fields=permalink")["permalink"]
        except Exception:
            url = None  # The published media ID is already definitive.
    else:
        raise ValueError("Unknown platform")
    if not isinstance(pid, str) or not pid.strip():
        raise ValueError("Missing post id")
    return PublishResult("published", pid, url)


def send(platform, text, assets):
    try:
        return create(platform, text, assets)
    except Exception:
        return PublishResult("uncertain", error="No confirmed post ID. Verify on platform before retry.")
