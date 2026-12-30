import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

root = Path(__file__).parent.parent
load_dotenv(dotenv_path=str(root.parent / ".env"))

with open(root.parent / "ml" / "models" / "min_max_values.json","r") as file:
    min_max_values = json.load(file)

properties = {name.lower():{"type":"number", "minimum":limits["min"], "maximum":limits["max"]}
              for name, limits in min_max_values.items()}

properties['body_type'] = {"type":"string", "enum":["Estateback", "Fastback", "Notchback"]}
properties['wheels_type'] = {"type":"string", "enum":["WW","WWC","WWS"]}

response = requests.post(url="https://openrouter.ai/api/v1/chat/completions",
                         headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                                  "Content-Type":"application/json"},
                         data = json.dumps({
                             "model":os.getenv("OPENROUTER_FALLBACK_MODEL"),
                             "messages":[
                                 {
                                     "role":"user",
                                     "content":"What is  the drag coefficient of a Fastback with WWC wheels and all shape parameters at 0?"
                                 }
                             ],
                             "reasoning":{"enabled":False},
                             "tools":[
                                 {
                                     "type":"function",
                                     "function":{
                                     "name":"predict_drag",
                                     "description":"Predict Drag Coefficient of the body type and wheel type mentioned in the request",
                                     "parameters":{
                                         "type":"object",
                                         "properties": properties,
                                         "required":list(properties)
                                         }
                                     }
                                }
                                ]
                         }))
print(response.status_code)
print(response.json())