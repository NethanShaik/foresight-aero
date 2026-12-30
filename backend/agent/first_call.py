import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=root.parent / ".env")
start = time.time()
response = requests.post(url="https://openrouter.ai/api/v1/chat/completions",
                         headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                                "Content-Type": "application/json",},
                         data=json.dumps({
                             "model":os.getenv("OPENROUTER_MODEL"),
                             "messages":[
                                 {
                                     "role":"user",
                                     "content":"What is a drag coefficient? in 2 sentences"
                                 }
                             ],
                            "reasoning": {"enabled":False}
                           })
                         )
print(time.time()-start)
print(response.status_code)
response = response.json()
print(response['choices'][0]['message']['content'])