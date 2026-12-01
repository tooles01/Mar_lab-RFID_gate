# RFID Reader Scripts

Script to monitor one or more Sycreader RFID readers.  
Each time a tag is scanned, it prints the **time**, **RFID tag #**, and **RFID reader**.  
Each reader runs in its own thread.

---

[Setup](#setup)  
[Quick Start](#quick-start)  
[Scanning RFID tags](#scanning-rfid-tags)  
[Identifying Connected RFID readers](#identifying-connected-rfid-readers)  
[Requirements](#requirements)  
[Files](#files)  
[Notes](#notes)  

---
---

# Setup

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
    - Rename the folder "Mar_lab-Food_delivery"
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
6. Install the required packages by entering
    ```bash
    sudo pip install evdev pyqt5
    ```
    
    If `error: externally-managed-environment`, try this
    ```bash
    sudo apt install python3-evdev
    pip install evdev
    ```

    If `Command 'pip' not found`, install pip by running
    ```bash
    sudo apt install python3-pip
    ```
<br>

---

# Quick Start
1. Open the terminal and navigate to the directory this folder is stored in.
2. Activate the virtual environment
    ```bash
    source .venv/bin/activate
    ```

3. *Optional:* Check for connected RFID readers
    ```bash
    python3 list_RFID_readers.py
    ```

4. Run the program:
    ```bash
    python3 read_RFID.py
    ```
5. To end the program: `Ctrl + C`

<br>

---

# Scanning RFID tags
### Usage
```bash
python3 read_RFID.py
```

**On launch:**
1. Scans for connected Sycreader RFID readers & print a summary of detected readers
2. Begin monitoring all readers simultaneously
3. Print a timestamped line to the console each time an RFID tag is scanned

**Note**: Gate numbers are mapped to USB ports via config.py**

### Example Output

```
============================================================
Scanning for connected RFID readers...

Identified 2 RFID reader(s), Connected to ports:
  -->  RFID_Gate_2
  -->  RFID_Gate_4
============================================================

Monitoring for keyboard events... (Ctrl+C to stop)


0621221024
2026-04-15 18:48:00.409 | Location: RFID_Gate_2 | Animal: 0621221024

0621221024
2026-04-15 18:48:01.889 | Location: RFID_Gate_4 | Animal: 0621221024
```
<br>

---

# Identifying Connected RFID readers
### Usage
```bash
python3 list_RFID_readers.py
```

<!--
### Import as a module

```python
from list_RFID_readers import get_RFID_devices

devices = get_RFID_devices()
for d in devices:
    print(d['physical_port'], d['dev_path'])
```
-->

### Example Output
```
List of connected RFID readers:
============================================================
  dev_path: /dev/input/event16
  dev_name: Sycreader RFID Technology Co., Ltd SYC ID&IC USB Reader
  physical_port: usb-0000:05:00.3-3.3/input0
  port_name: RFID_Gate_2
============================================================
  dev_path: /dev/input/event17
  dev_name: Sycreader RFID Technology Co., Ltd SYC ID&IC USB Reader
  physical_port: usb-0000:05:00.3-3.1.4/input0
  port_name: RFID_Gate_4
============================================================
```
<br>

---
---

# Requirements

- Linux (reads from `/proc/bus/input/devices`)
- Python 3
- [`evdev`](https://python-evdev.readthedocs.io/en/latest/)

**Note:** Root privileges are required to read from `/dev/input/eventX` devices.

<br>

---

# Files

| File | Description |
|---|---|
| `read_RFID.py` | Main script — monitors devices and prints scans |
| `list_RFID_readers.py` | Module: Detects connected Sycreader RFID devices |
| `config.py` | Maps raw USB port identifiers to human-readable labels |

<br>

---

# Notes

- Each reader runs in its own thread, so multiple readers can be monitored
  simultaneously without blocking each other.
- If a reader is unplugged, its thread exits cleanly and monitoring continues
  on any remaining readers.
- USB port labels come from `config.py`. If a port is not listed there,
  `port_name` will display as `"unknown"`.

<!--
### Detect connected RFID devices
```bash
sudo python3 list_RFID_readers.py
```
Prints a list of all connected Sycreader RFID readers and their USB port locations.

**Example output:**
```
List of connected RFID readers:
============================================================
  dev_path:       /dev/input/event3
  dev_name:       Sycreader RFID Technology
  physical_port:  usb-0000:05:00.4-1.1.3/input0
  port_name:      front USB port, Hub position #5
============================================================
```

---

## Configuration

Edit `config.py` to add or update USB port labels for your specific machine. Each entry maps a raw USB port string to a descriptive name:

```python
known_ports.append({"usb-0000:05:00.4-1.1.3/input0": "front USB port, Hub position #5"})
```

To find the raw USB port string for a connected device, run `list_RFID_readers.py` and check the `physical_port` field. If a port is not found in `config.py`, `port_name` will be reported as `"unknown"`.
-->