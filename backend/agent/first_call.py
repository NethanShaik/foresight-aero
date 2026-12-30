import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=root.parent / ".env")

def ask(model):
    return requests.post(url="https://openrouter.ai/api/v1/chat/completions",
                             headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                                    "Content-Type": "application/json",},
                             data=json.dumps({
                                 "model":model,
                                 "messages":[
                                     {
                                         "role":"user",
                                         "content":"What is a drag coefficient? in 2 sentences"
                                     }
                                 ],
                                "reasoning": {"enabled":False}
                               })
                             )

start = time.time()
response = ask(os.getenv("OPENROUTER_MODEL"))
print(response)
end = time.time()
if response.status_code != 200:
    print(f"main model failed ({response.status_code}), trying backup model")
    response = ask(os.getenv("OPENROUTER_FALLBACK_MODEL"))
print(time.time() - start)
print(response.status_code)
result = response.json()
print(result["model"])
print(result['choices'][0]['message']['content'])