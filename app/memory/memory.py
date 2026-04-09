import json
import os

FILE = "memory.json"

def load_memory(session_id):
    if not os.path.exists(FILE):
        return []

    with open(FILE, "r") as f:
        data = json.load(f)

    return data.get(session_id, [])


def save_memory(session_id, messages):
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            data = json.load(f)
    else:
        data = {}
        
    data[session_id] = [
        {"type": m.__class__.__name__, "content": m.content}
        for m in messages
    ]

    with open(FILE, "w") as f:
        json.dump(data, f)
    
def get_all_session_id():
    if not os.path.exists(FILE):
        return []

    with open(FILE, "r") as f:
        data = json.load(f)

    return list(data.keys())
