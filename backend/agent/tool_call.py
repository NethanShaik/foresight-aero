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


tools=[
        {
            "type":"function",
            "function":{
            "name":"predict_drag",
            "description":"Predict Drag Coefficient of the body type and wheel type mentioned in the request",
            "parameters":{
                            "type":"object",
                            "properties":properties,
                            "required":list(properties)
                         }
                       }
        }
]

def ask_agent(message):
    response = requests.post(url="https://openrouter.ai/api/v1/chat/completions",
                            headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                               "Content-Type": "application/json"},
                             json={
                                 "model":os.getenv("OPENROUTER_MODEL"),
                                 "messages":message,
                                 "reasoning":{"enabled":False},
                                 "tools":tools,
                             })
    return response.json()

def run_agent(question):
    messages = [{"role":"user", "content":question}]
    result = ask_agent(messages)
    message = result["choices"][0]["message"]

    if not message.get("tool_calls"):
        return message["content"]

    call = message["tool_calls"][0]
    args = json.loads(call["function"]["arguments"])
    cd_result = requests.post("http://127.0.0.1:8000/api/v1/predict/", json=args).json()

    messages.append(message)
    messages.append({"role":"tool", "tool_call_id":call["id"], "content":json.dumps(cd_result)})

    final = ask_agent(messages)
    return final["choices"][0]["message"]["content"]


if __name__ == '__main__':
    print(run_agent(input("Ask Foresight Aero: ")))