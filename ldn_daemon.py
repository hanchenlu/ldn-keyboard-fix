import hid
import time

# --- CONFIGURATION ---
VID = 0x0483
PID = 0x2020       # <--- UPDATE THIS TO YOUR PID
TARGET_IFACE = 2   # Usually 2. Run diagnostic script if unsure.
# ---------------------

def get_device_path(vid, pid, interface_num):
    for d in hid.enumerate(vid, pid):
        if d['interface_number'] == interface_num:
            return d['path']
    return None

def main():
    print("LDN Fix: Service Started", flush=True)
    while True:
        try:
            path = get_device_path(VID, PID, TARGET_IFACE)
            if not path:
                time.sleep(3)
                continue
            
            print(f"LDN Fix: Draining {path}...", flush=True)
            h = hid.Device(path=path)
            h.nonblocking = True
            
            while True:
                h.read(65)
                time.sleep(0.05)
        except Exception as e:
            print(f"Error: {e}", flush=True)
            time.sleep(3)
        finally:
            try: h.close()
            except: pass

if __name__ == "__main__":
    main()
