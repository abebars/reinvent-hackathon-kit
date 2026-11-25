"""Classic Alexa custom skill that forwards what the user says to our agent.

No SDK needed: plain Alexa request/response JSON. Deploy as a Lambda (Python 3.13), set
HACKKIT_API_URL, and point the skill's endpoint at it. Interaction model: interaction_model.json.

Alexa waits about 8 seconds for a reply, so the agent must answer fast. Keep the system prompt
asking for short spoken replies, and do slow work through device_send afterwards.
"""

from __future__ import annotations

import json
import os
import urllib.request

API_URL = os.environ.get("HACKKIT_API_URL", "").rstrip("/")
TIMEOUT_SECONDS = 7
INVOCATION_HINT = "Ask me anything."


def speak(text: str, end_session: bool = False, reprompt: str | None = None) -> dict:
    response: dict = {
        "outputSpeech": {"type": "PlainText", "text": text[:7900]},
        "shouldEndSession": end_session,
    }
    if reprompt and not end_session:
        response["reprompt"] = {"outputSpeech": {"type": "PlainText", "text": reprompt}}
    return {"version": "1.0", "response": response}


def ask_agent(utterance: str, user_id: str, session_id: str) -> str:
    body = json.dumps({"prompt": utterance, "actorId": user_id[-40:], "sessionId": session_id}).encode()
    if not API_URL.startswith("https://"):
        raise RuntimeError("HACKKIT_API_URL must be an https:// URL")
    req = urllib.request.Request(f"{API_URL}/ask", data=body, headers={"content-type": "application/json"})  # noqa: S310
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:  # noqa: S310 - our own API
        return json.loads(resp.read()).get("reply") or "Done."


def lambda_handler(event: dict, _context) -> dict:
    request = event.get("request", {})
    rtype = request.get("type")
    session = event.get("session", {})
    user_id = (session.get("user") or {}).get("userId", "alexa-user")
    session_id = session.get("sessionId", "alexa-session")

    if rtype == "LaunchRequest":
        return speak(f"Hi, I'm Kit. {INVOCATION_HINT}", reprompt=INVOCATION_HINT)
    if rtype == "SessionEndedRequest":
        return {"version": "1.0", "response": {}}
    if rtype != "IntentRequest":
        return speak("Sorry, I didn't get that.", reprompt=INVOCATION_HINT)

    intent = request.get("intent", {})
    name = intent.get("name")
    if name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
        return speak("Bye!", end_session=True)
    if name == "AMAZON.HelpIntent":
        return speak(INVOCATION_HINT, reprompt=INVOCATION_HINT)

    utterance = ((intent.get("slots") or {}).get("query") or {}).get("value")
    if not utterance:
        return speak("What would you like me to do?", reprompt=INVOCATION_HINT)
    try:
        reply = ask_agent(utterance, user_id, session_id)
    except Exception:  # noqa: BLE001 - always say something on stage
        return speak("Give me a second, I'm still thinking. Ask me again.", reprompt=INVOCATION_HINT)
    return speak(reply, reprompt="Anything else?")
