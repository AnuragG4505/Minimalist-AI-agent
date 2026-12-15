WELCOME TO PURE PYTHON AGENT!!!!!

This is a Python AI agent build using least amount of outsourced coding libraries like langchain, etc. 

This project uses Google AI Development kit for building this agent and handling it's API. 

The goal of this project is develop an understanding of how things work inside an AI agent, how the ADK handles the queries, how it sends requests, etc. 

This is version 1.0 of this project where I build the agent using a blog as a reference. 
<https://www.leoniemonigatti.com/blog/ai-agent-from-scratch-in-python.html#component-2-conversation-memory>

I have solved a few bugs which I encountered while building this project. 
This is how I encountered them:
- when I ran the program, I used to end up with an empty terminal without any output. 
(fixed it by adding a mininal API call outside the agent and added logging)
- printed the HTTP logs showed us that request sent, but then complete silence. 
- using CTRL + C found that inside retries.py, time.sleep()
- root cause was a 429 quota error with silent terminal

This is how I solved them:
- Fix 1 
attempts=1, a timeout, and a model fallback loop. Your original except ValueError could never catch a 429.
- Fix 2
a signal.alarm deadline, a single _ask() helper for every API call, and self.model and self.last_id.

This is an ongoing project with future improvement and added capabilities. 