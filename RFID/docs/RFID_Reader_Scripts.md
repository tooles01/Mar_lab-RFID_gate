# RFID Reader Scripts

Functions used within main RFID reader GUI


---

[Scanning RFID tags](#scanning-rfid-tags)  
[Identifying Connected RFID readers](#identifying-connected-rfid-readers)  

---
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