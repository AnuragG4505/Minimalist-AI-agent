import faulthandler
import logging
import os
import signal
import time
import json 
from typing import ClassVar

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv() 

client = genai.Client()

#DEBUGGING SECTION OF CODE!!! 
# print("GOOGLE:", bool(os.getenv("GOOGLE_API_KEY")), "| GEMINI:", bool(os.getenv("GEMINI_API_KEY")))

#Isolating API from the actual agent (debugging_slience_1)
# t = time.time()
# r = client.models.generate_content(model="gemini-3.5-flash-lite", contents="hi...")
# print(r.text, f"\n{time.time() - t:.2f}s")  

#SDK level logging (debugging_slience_1)
# logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(message)s")

#For better traceback calls
# faulthandler.dump_traceback_later(15, repeat=True) 

#Hard time limit around API calls
class CallTimeout(BaseException):
    pass

def _on_alarm(signum, frame):
    raise CallTimeout()

def call_with_deadline(fn, seconds=20, **kwargs):
    signal.signal(signal.SIGALRM, _on_alarm)
    signal.alarm(seconds)
    try:
        return fn(**kwargs)
    finally:
        signal.alarm(0)

class CalculatorTool():
    """A tool for performing mathematical calculations."""

    def get_schema(self):
        return {
            "name": "calculator", 
            "description":"performs basic mathematical calculations, use also for simple additions.",
            "input_schema": {
                "type":"object", 
                "properties":{
                    "expression":{
                        "type":"string", 
                        "description":"mathematical expression to evaluate"
                    }
                },
                "required":["expression"]
            }
        }
    def execute(self, expression):
        """Evaluate mathematical expressions.
        Args:
            expression (str): the mathematical expression to evaluate
        Returns:
            float: The result of the evaluation
        """
        return expression

class Agent:
    """A simple AI agent that can answer questions."""

    MODELS: ClassVar[list[str]] = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

# The one deals with API's and all other things 
    def __init__(self, tools):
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
        if reply is None:
            return ""
        return getattr(reply, "output_text", "")

    def _get_tool_schema(self):
        """Get tool schemas for all registed tools."""
        return [tool.get_schema() for tool in self.tools]


def run_agent(user_input, max_turns=10):
  calculator_tool = CalculatorTool()
  agent = Agent(tools=[calculator_tool])

  i = 0

  while i < max_turns: # It's safer to use max_turns rather than while True
    i += 1
    print(f"\nIteration {i}:")

    print(f"User input: {user_input}")
    response = agent.chat(user_input)
    print(f"Agent output: {response}")

    # Handle tool use if present
    if response == "tool_use":

        # Process all tool uses in the response
        tool_results = []
        for content_block in response:
            if getattr(content_block, "type", None) == "tool_use":
                tool_name = content_block.name
                tool_input = content_block.input

                print(f"Using tool {tool_name} with input {tool_input}")

                # Execute the tool
                tool = agent.tool_map[tool_name]
                tool_result = tool.execute(**tool_input)

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": content_block.id,
                    "content": json.dumps(tool_result)
                })
                print(f"Tool result: {tool_result}")

        # Add tool results to conversation
        user_input = tool_results
    else:
      return response

  return

response = run_agent("If my brother is 32 years younger than my mother and my mother is 30 years older than me and I am 20, how old is my brother?")