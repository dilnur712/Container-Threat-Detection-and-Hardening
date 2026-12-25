# Container Threat Detection and Hardening Lab

**Author:** Ainiwa Dilinuer  
**Experiment date:** December 24, 2026

## Overview

This independent cybersecurity lab demonstrates Docker runtime monitoring, suspicious behavior detection, and container hardening in a controlled Ubuntu VM. It compares a default Alpine container with a hardened container and uses two Python tools to collect security evidence.

The exercises simulate unexpected shell execution and unexpected filesystem changes in an authorized laboratory. They do not reproduce or demonstrate a container escape.

## Environment

- Windows host with VirtualBox
- Ubuntu guest VM
- Docker Engine and Alpine Linux container image
- Python 3 (standard library only)
- Container network mode: none

## Repository structure

```text
container-threat-detection/
├── README.md
├── shell_detector.py
├── filesystem_detector.py
├── logs/
│   ├── security_alerts.log
│   └── filesystem_alerts.log
└── screenshots/
```

The screenshots directory is intended for selected, privacy-reviewed experiment evidence.

## Lab setup

Create the original and hardened test containers:

```bash
sudo docker run -d --name attack-lab --network none alpine sleep 3600
sudo docker run -d --name hardened-lab --network none --user 1000:1000 --read-only --cap-drop ALL --security-opt no-new-privileges:true alpine sleep 3600
sudo docker ps
```

If the containers stop after one hour, restart them with `sudo docker start attack-lab hardened-lab`. Use unique names if these names already belong to other containers.

## Experiment 1: Shell execution detection

The normal workload is the `sleep 3600` process. During the controlled test, an administrator launched an interactive shell through Docker. The Docker event monitor reported `exec_create: sh` and `exec_start: sh`. Process inspection confirmed that the shell ran as UID 0 inside the original container.

The Python detector parses Docker events as JSON, filters execution-start events for selected shell names, and prints a warning with the container name, action, and event timestamp.

```bash
mkdir -p logs
sudo python3 -u shell_detector.py | tee -a logs/security_alerts.log
```

Representative observed alert:

```text
[SECURITY ALERT]
Timestamp: 2026-12-24T20:40:43-05:00
Container: attack-lab
Action: exec_start: sh
Severity: WARNING
Reason: Unexpected shell execution
```

### Detection validation

| Test | Expected | Observed |
|---|---|---|
| File listing | No alert | No alert |
| User identification | No alert | No alert |
| Interactive shell execution | Alert | Alert |

All three controlled tests passed (3/3). This is not an estimate of production detection accuracy. Authorized shell activity may also trigger alerts.

## Experiment 2: Filesystem change detection

A harmless test file was created in the original container. The hardened container rejected the same operation with a read-only filesystem error. Docker's filesystem comparison revealed additions and changed directories in the original container.

```bash
sudo docker diff attack-lab
sudo docker diff hardened-lab
sudo python3 filesystem_detector.py | tee -a logs/filesystem_alerts.log
```

Observed findings from the Python scan at 21:11:48 local time:

| Container | Change | Interpretation |
|---|---|---|
| attack-lab | C /root | Directory changed |
| attack-lab | A /root/.ash_history | Shell history added |
| attack-lab | C /tmp | Directory changed |
| attack-lab | A /tmp/security-test.txt | Harmless test file added |
| hardened-lab | No changes reported | No differences reported in the tested filesystem layer |

The detector reports the scan time and flags each change for review. The four entries describe filesystem differences, not four distinct attacks.

## Security control validation

| Control | Original container | Hardened container | Evidence |
|---|---|---|---|
| Default execution user | UID 0 | UID 1000 | docker exec ... id |
| Root filesystem | Writable | Read-only | File creation blocked; ReadonlyRootfs=true |
| Linux capabilities | Default Docker set | All dropped | CapDrop=[ALL] |
| No-new-privileges | Not explicitly enabled | Enabled | SecurityOpt=[no-new-privileges:true] |
| Network mode | none | none | Lab configuration |

Read-only protection was validated through an attempted file creation. Capability removal and no-new-privileges were verified by configuration inspection, not by an exploit test.

## Investigation and response

1. Determine whether shell execution or filesystem changes were authorized.
2. Preserve logs and process evidence.
3. Review Docker and host access controls.
4. Investigate unexpected changes against the application's expected behavior.
5. Contain affected workloads if compromise is suspected.
6. Apply least privilege, appropriate filesystem restrictions, capability reduction, and monitoring.
7. Retest the controls.

## Limitations

- The shell detector monitors Docker exec events for the selected container, not every process spawned inside it.
- The rule cannot establish malicious intent or identify the initiating human account by itself.
- Filesystem scans are point-in-time comparisons against the container image, not a continuous forensic audit. They do not cover mounted volumes, establish who made a change, or reliably detect reverted or short-lived changes.
- A scan timestamp is not a file modification timestamp.
- Root inside a container is not evidence of host root access. No host compromise or container escape was established.
- The test results apply only to the controlled scenarios used in this lab.

## Skills demonstrated

Docker runtime security · Python security automation · JSON event parsing · Process and filesystem analysis · Security alert generation · Evidence collection · Container hardening · Security control validation

## Responsible use

Run the exercises only in your own authorized, isolated laboratory. Review logs and screenshots for sensitive data before publishing them.
