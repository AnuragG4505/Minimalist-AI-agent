import os
import signal
from typing import ClassVar

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv() 


#Hard time limit around API calls
class CallTimeout(BaseException):
    pass

def _on_alarm(signum, frame):
    print("CHECK POST : 2_TIMEOUT") 
    raise CallTimeout()

def call_with_deadline(fn, seconds=20, **kwargs):
    signal.signal(signal.SIGALRM, _on_alarm)
    signal.alarm(seconds)
    try:
        print("CHECK POST : 3 DEADLINE") 
        return fn(**kwargs)
    finally:
        print("CHECK POST : 3 DEADLINE") 
        signal.alarm(0)

# Main Agent Class 
class Agent:
    """A simple AI agent that can answer questions."""

    MODELS: ClassVar[list[str]] = ["gemini-3.5-flash-lite"]
    print("CHECK POST : 5 AGENT") 
            
# The one deals with API's and all other things 
    def __init__(self, tools):
        print("CHECK POST : 5-INIT")
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("API Key Not Found!!!")

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(attempts=1),
                timeout=30000,
            ),
        )
        self.model = None     # the model that actually works
        self.last_id = None   # id of the last interaction (server-side memory)

        # Find the first model that answers
        for model in self.MODELS:
            print(f"[trying] {model}")
            reply = self._ask(model, "Hi!!!")
            if reply is not None:
                self.model = model
                self.last_id = getattr(reply, "id", None)
                print(f"[success] {model}")
                print(self._text(reply))
                self.tools = tools
                self.tool_map = {tool.get_schema()["name"]: tool for tool in tools}
                break

        self.messages = []
        
        if self.model is None:
            raise RuntimeError("All models failed. Read the [failed]/[timeout] lines above.")

# The inner helper function, nothing to do with outside code (helps to talk safely talk with AI)
    def _ask(self, model, text, previous_id=None):
        print("CHECK POST : 5-B ASK BLOCK") 
        """One safe API call. Returns the reply, or None if it failed."""
        kwargs = {"model": model, "input": text}
        if previous_id:
            kwargs["previous_interaction_id"] = previous_id
        try:
            return call_with_deadline(self.client.interactions.create, seconds=20, **kwargs)
        except CallTimeout:
            print(f"[timeout] {model} did not answer in 20s (probably rate-limited)")
        except Exception as e:  # noqa: BLE001
            print(f"[failed] {model}: {type(e).__name__}: {e}")
        return None

# The conversation logic
    def chat(self, user_text):
        """Send a message, remember the conversation, return the answer."""
        print("CHECK POST : 5-C CHAT_BLOCK") 
        self.messages.append({"role":"user", "content":user_text})
        transcript = "\n".join(f"{m['role']}: {m['content']}" for m in self.messages)
        reply = self._ask(self.model, transcript)
        if reply is None:
            self.messages.pop() 
            return "(no answer, see the [failed]/[timeout] line above)"
        self.messages.append({"role":"assistent", "content":self._text(reply)})
        return self._text(reply)

    def _text(self, reply):
        """Safely get the answer text from a reply."""
        print("CHECK POST : 5-D TEXT_BLOCK") 
        if reply is None:
            return ""
        return getattr(reply, "output_text", "")

    def _get_tool_schema(self):
        print("CHECK POST : 5-E ASKING_TOOL_SCHEMA") 
        """Get tool schemas for all registed tools."""
        return [tool.get_schema() for tool in self.tools]
