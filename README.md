# LDN Keyboard Linux Freeze Fix

**Fixes keyboard freezing/locking up on Linux when the `Fn` key is used for keyboards with the LDN Chipset (e.g., JRIS65 and other custom mechanical boards).**

## The Issue
Keyboards using the LDN Chipset have a firmware bug where they attempt a **blocking write** to a specific Vendor Configuration Interface (usually Interface 2) when the layer changes (e.g., pressing `Fn`).

Because Linux drivers do not bind to this specific interface, the USB buffer fills up. The firmware then deadlocks waiting for the host to read the data, causing the entire keyboard to freeze until physically replugged.

**The Solution:** This user-space daemon runs in the background and continuously "drains" (reads) the data from that interface, preventing the buffer overflow.

---

## Prerequisites

1.  **Install `hidapi` (System Library):**
    * **Bazzite / SteamOS:** `brew install hidapi` (Recommended) or `rpm-ostree install hidapi`.
    * **Arch:** `sudo pacman -S hidapi`
    * **Ubuntu/Debian:** `sudo apt install libhidapi-hidraw0`
    * **Fedora:** `sudo dnf install hidapi`

2.  **Find your Vendor (VID) and Product (PID) IDs:**
    Run `lsusb` in a terminal. Look for a line like:
    `Bus 003 Device 023: ID 0483:2020 STMicroelectronics...`
    * **VID:** `0x0483`
    * **PID:** `0x2020` (Yours might be different, e.g. `0x8601`)

---

## Part 1: Environment Setup

We will create a hidden folder in your home directory to host the script and a clean Python virtual environment. This handles the Python dependencies without touching your system packages.

```bash
# Create the directory
mkdir -p ~/.local/share/ldn-fix

# Copy the scripts from this repo to the install location
cp diag.py ~/.local/share/ldn-fix/
cp ldn_daemon.py ~/.local/share/ldn-fix/

# Create a virtual environment and install the 'hid' library
python3 -m venv ~/.local/share/ldn-fix/venv
~/.local/share/ldn-fix/venv/bin/pip install hid
```

---

## Part 2: Diagnostic (Find your Interface)

Your keyboard may not use "Interface 2" for this traffic. You must confirm which interface is the culprit. We will use the virtual environment we just created to run this check.

1. Open `diag.py` (now in `~/.local/share/ldn-fix/`) and edit the VID and PID variables to match your keyboard.
2. Run the diagnostic script using your new venv (use sudo temporarily to ensure access to USB devices): `sudo ~/.local/share/ldn-fix/venv/bin/python3 ~/.local/share/ldn-fix/diag.py`
3. Look for the interface with Usage Page `0xff` (or 255).
	* *Example:* `Interface 2 ... Usage Page: 0xff`
	* This number (e.g., **2**) is your `TARGET_IFACE`.
	
---

## Part 3: Installation

1. **Configure the Daemon:** Open `ldn_daemon.py` (in `~/.local/share/ldn-fix/`) and update the Configuration section at the top with your specific VID, PID, and TARGET_IFACE found in Part 2.
2. **Install the Udev Rule:** This grants your user permission to access the raw USB device without needing `sudo`. Replace the `idVendor` and `idProduct` attribute values with your VID and PID.
```bash
echo 'SUBSYSTEM=="hidraw", ATTRS{idVendor}=="0483", ATTRS{idProduct}=="2020", MODE="0666"' | sudo tee /etc/udev/rules.d/99-ldn-keyboard.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```
3. **Install the Service File:** This tells Systemd to run the fix automatically when you log in.
```bash
# Create the systemd user directory if it doesn't exist
mkdir -p ~/.config/systemd/user

# Copy the service file
cp ldn-fix.service ~/.config/systemd/user/
```
4. **Fix SELinux Contexts & Permissions (Critical):** If you are on a distro with SELinux, simply copying files can sometimes result in incorrect SELinux security labels, causing Systemd to fail with `203/EXEC` errors. Run these commands to ensure the system allows the service to execute your script:
```bash
# Restore default SELinux security contexts for the files you just created
restorecon -Rv ~/.local/share/ldn-fix
restorecon -Rv ~/.config/systemd/user

# Ensure the script is executable
chmod +x ~/.local/share/ldn-fix/ldn_daemon.py
```
5. **Enable and Start**
```bash
# Reload systemd to see the new service
systemctl --user daemon-reload

# Enable it to start at login, and start it right now
systemctl --user enable --now ldn-fix.service
```

---

## Verification

1. Check the service status, it should say `Active: active (running)`.
```bash
systemctl --user status ldn-fix
```
2. Check the logs to confirm it connected. You should see `LDN Fix: Service Started` and `Draining...`.
```bash
journalctl --user -u ldn-fix -n 20
```
3. **The Real Test:** Press your `Fn` key. Your keyboard should no longer freeze!