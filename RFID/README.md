# RFID Reader Scripts

Script to monitor one or more Sycreader RFID readers.  
Each time a tag is scanned, it prints the **time**, **RFID tag #**, and **RFID reader**.  
Each reader runs in its own thread.

Information on additional functions can be found [here](docs/RFID_Reader_Scripts.md)  

-----------
### Table of Contents

- [Setup](#setup)
- [Quick Start](#quick-start)
- [Requirements](#requirements)
- [Files](#files)
- [Notes](#notes)

-----------


## Setup

**Note: Instructions for Ubuntu only*

1. Open a terminal
2. Navigate to the directory you want to store these files
   ```bash
   cd <folder_you_want>
   ```
3. Clone this repository & navigate into that folder
   ```bash
   git clone https://github.com/tooles01/Mar_lab-RFID_gate.git
   cd Mar_lab-RFID_gate/RFID
   ```

    **Note:** If git is not installed:
    - Click the green "<>Code" button above
    - Click "Download ZIP"
    - Extract the files. Copy the extracted folder into the desired directory
    - Rename the folder "Mar_lab-RFID_gate"
    - Go back to the open terminal and type in:
        ```bash
        cd Mar_lab-RFID_gate/RFID
        ```

4. Create a virtual environment.
    ```bash
    python3 -m venv .venv
    ```

5. Activate the virtual environment
    ```bash
    source .venv/bin/activate
    ```
6. Install the required packages.
    ```bash
    sudo pip install evdev pyqt5
    ```
    
    If `error: externally-managed-environment`, try this:
    ```bash
    sudo apt install python3-evdev
    pip install evdev
    ```

    If `Command 'pip' not found`, install pip by running:
    ```bash
    sudo apt install python3-pip
    ```
<br>

---

## Quick Start
1. Open the terminal and navigate to the directory this folder is stored in.
2. Activate the virtual environment
    ```bash
    source .venv/bin/activate
    ```
3. Pull most recent commits from Github
    ```bash
    git pull
    ```

4. Run the GUI:
    ```bash
    python3 RFID_reader_GUI_2.py
    ```
<br>

---
---

## Requirements

- Linux (reads from `/proc/bus/input/devices`)
- Python 3
- [`evdev`](https://python-evdev.readthedocs.io/en/latest/)

**Note:** Root privileges are required to read from `/dev/input/eventX` devices.

<br>

---

## Files

### Current

| File | Description |
|---|---|
| `RFID_reader_GUI_2.py` | **Main script** - GUI for monitoring multiple connected RFID readers |
| `list_RFID_readers.py` | **Module** - Detects connected Sycreader RFID devices |
| `config.py` | **Config file** - Maps raw USB port identifiers to human-readable labels |

<br>

### Outdated

|||
|---|---|
| `RFID_reader_GUI.py` (outdated - replaced by `RFID_reader_GUI_2.py`) | **Main script** - GUI for monitoring connected RFID readers |
| `read_RFID.py` (outdated - replaced by `RFID_reader_GUI.py`) | **Main script** — Monitors devices and prints scans |


<br>

---

## Notes

- Each reader runs in its own thread, so multiple readers can be monitored
  simultaneously without blocking each other.
- If a reader is unplugged, its thread exits cleanly and monitoring continues
  on any remaining readers.
- USB port labels come from `config.py`. If a port is not listed there,
  `port_name` will display as `"unknown"`.