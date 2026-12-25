import subprocess
import json
from datetime import datetime

print("[*] Container security monitoring started", flush=True)

command = [
    "docker", "events",
    "--filter", "container=attack-lab",
    "--format", "{{json .}}"
]

process = subprocess.Popen(
    command,
    stdout=subprocess.PIPE,
    text=True
)

for line in process.stdout:
    try:
        event = json.loads(line)
        action = event.get("Action", "")
        attributes = event.get("Actor", {}).get("Attributes", {})
        name = attributes.get("name", "unknown")

        if action.startswith("exec_start:"):
            cmd = action.split(":", 1)[1].strip()
            shell = cmd.split()[0].split("/")[-1] if cmd else ""

            if shell in ["sh", "bash", "ash", "zsh", "dash"]:
                print("\n[SECURITY ALERT]", flush=True)
                timestemp = datetime.fromtimestamp(event["time"]).astimezone().isoformat()
                print("Timestemp:", timestemp)
                print("Container:", name)
                print("Action:", action)
                print("Severity: WARNING")
                print("Reason: Unexpected shell execution")

    except json.JSONDecodeError:
        continue
