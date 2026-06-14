"""
개인 AI 클론 봇 (Slack)

채널/DM에서 봇을 멘션하면 brain.md를 시스템 프롬프트로 로드한 Claude가 응답.
스레드 컨텍스트는 같은 스레드 내 이전 메시지들을 자동으로 포함.
"""

import logging
import os
import re
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("ai-clone")

SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
BRAIN_PATH = Path(
    os.environ.get("BRAIN_PATH", str(Path(__file__).parent / "brain.md"))
)
BOT_DISPLAY_NAME = os.environ.get("BOT_DISPLAY_NAME", "AI-Clone")

BRAIN = BRAIN_PATH.read_text(encoding="utf-8")
log.info("Loaded brain: %d chars from %s", len(BRAIN), BRAIN_PATH)

anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)
app = App(token=SLACK_BOT_TOKEN)
BOT_USER_ID: str | None = None


def strip_bot_mention(text: str, bot_user_id: str) -> str:
    return re.sub(rf"<@{bot_user_id}>\s*", "", text).strip()


def fetch_thread_messages(client, channel: str, thread_ts: str) -> list[dict]:
    try:
        resp = client.conversations_replies(channel=channel, ts=thread_ts, limit=50)
        return resp.get("messages", [])
    except Exception as e:
        log.warning("Failed to fetch thread %s/%s: %s", channel, thread_ts, e)
        return []


def build_messages(thread_msgs: list[dict], current_text: str) -> list[dict]:
    """Convert Slack thread history into Anthropic message format."""
    messages: list[dict] = []
    for m in thread_msgs:
        if m.get("subtype") == "bot_message" and m.get("user") != BOT_USER_ID:
            continue
        text = (m.get("text") or "").strip()
        if not text:
            continue
        if BOT_USER_ID:
            text = strip_bot_mention(text, BOT_USER_ID)
        if not text:
            continue
        role = "assistant" if m.get("user") == BOT_USER_ID else "user"
        if messages and messages[-1]["role"] == role:
            messages[-1]["content"] += "\n\n" + text
        else:
            messages.append({"role": role, "content": text})

    if not messages or messages[-1]["role"] != "user" or messages[-1]["content"] != current_text:
        if messages and messages[-1]["role"] == "user":
            pass
        else:
            messages.append({"role": "user", "content": current_text})

    if messages[0]["role"] != "user":
        messages = messages[1:]

    return messages


def ask_claude(messages: list[dict]) -> str:
    resp = anthropic_client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=2048,
        system=[
            {
                "type": "text",
                "text": BRAIN,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=messages,
    )
    parts = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
    return "\n".join(parts).strip() or "(빈 응답)"


def handle_user_message(event: dict, say, client):
    channel = event["channel"]
    user = event.get("user")
    if not user or user == BOT_USER_ID:
        return

    text = (event.get("text") or "").strip()
    if BOT_USER_ID:
        text = strip_bot_mention(text, BOT_USER_ID)
    if not text:
        return

    thread_ts = event.get("thread_ts") or event["ts"]

    log.info("Incoming from %s in %s (thread %s): %s", user, channel, thread_ts, text[:120])

    history = fetch_thread_messages(client, channel, thread_ts)
    messages = build_messages(history, text)

    try:
        reply = ask_claude(messages)
    except Exception as e:
        log.exception("Claude API error")
        reply = f"⚠️ 답변 생성 중 오류: `{e}`"

    say(text=reply, thread_ts=thread_ts, channel=channel)


@app.event("app_mention")
def on_mention(event, say, client):
    handle_user_message(event, say, client)


@app.event("message")
def on_message(event, say, client):
    if event.get("channel_type") != "im":
        return
    if event.get("subtype"):
        return
    handle_user_message(event, say, client)


def main():
    global BOT_USER_ID
    auth = app.client.auth_test()
    BOT_USER_ID = auth["user_id"]
    log.info("%s online as %s (%s)", BOT_DISPLAY_NAME, auth.get("user"), BOT_USER_ID)
    SocketModeHandler(app, SLACK_APP_TOKEN).start()


if __name__ == "__main__":
    main()
