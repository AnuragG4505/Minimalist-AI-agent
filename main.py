import json
import os 
import logging
import time 
from google import genai
from google.genai import types
from agent import Agent 
from tools import CalculatorTool 


client = genai.Client()
print("CHECK POST : 1_START")

#DEBUGGING SECTION OF CODE!!! 
print("GOOGLE:", bool(os.getenv("GOOGLE_API_KEY")), "| GEMINI:", bool(os.getenv("GEMINI_API_KEY")))

#Isolating API from the actual agent (debugging_slience_1)
t = time.time()
r = client.models.generate_content(model="gemini-3.5-flash-lite", contents="hi...")
print(r.text, f"\n{time.time() - t:.2f}s")  

#SDK level logging (debugging_slience_1)
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(name)s %(message)s")

#For better traceback calls
# faulthandler.dump_traceback_later(15, repeat=True) 

def run_agent(user_input):
    agent = Agent(tools=[CalculatorTool()])
    answer = agent.chat(user_input)
    return {"answer": answer}

print(run_agent("What is 4738 * 921?"))

print("CHECK POST : 7_RESPONSE") 

print(run_agent("write a cimpliment for chuuby women!!!"))