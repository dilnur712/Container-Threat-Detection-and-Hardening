import subprocess
from datetime import datetime

containers = ["attack-lab", "hardened-lab"]

for name in containers:

    print("\nScanning container:", name)

    result = subprocess.run(
        ["docker", "diff", name],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("[ERROR]", result.stderr.strip())
        continue

    changes = result.stdout.strip().splitlines()

    if changes:
        for change in changes:
            print("[FILESYSTEM ALERT]")
            print("Scan time:", datetime.now().astimezone().isoformat())
            print("Container:", name)
            print("Change:", change)
            print("Severity: REVIEW")
    else:
        print("[OK] No filesystem changes detected")
