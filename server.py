import minimalmodbus
import serial
import json
import os
import time
from datetime import datetime
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ── Setup ──────────────────────────────────────────────────────────────
ctrl = minimalmodbus.Instrument('COM5', 1)
ctrl.serial.baudrate = 19200
ctrl.serial.bytesize = 8
ctrl.serial.parity   = serial.PARITY_ODD
ctrl.serial.stopbits = 1
ctrl.serial.timeout  = 2
ctrl.close_port_after_each_call = False

SINGLE_FLOAT = 54.6
DOUBLE_FLOAT = 6553.0
BLOCKED = [2555]

REGISTERS = {
    2548: ("Dc Current Limited Volt",        "raw",    "confirmed", "Voltage at which DC current is limited"),
    2549: ("Lack Volt",                      "raw",    "confirmed", "Low battery cutoff voltage"),
    2550: ("Over Volt",                      "raw",    "confirmed", "Overvoltage protection threshold"),
    2551: ("Rated DC Current",               "raw",    "confirmed", "Rated DC current limit"),
    2552: ("Max DC Current",                 "raw",    "confirmed", "Maximum DC current allowed"),
    2553: ("Max Phase Current",              "raw",    "confirmed", "Maximum motor phase current"),
    2554: ("Protected Phase Current",        "raw",    "confirmed", "Phase current protection threshold"),
    2555: ("Factory Calibration Offset",     "raw",    "danger",    "DO NOT CHANGE - factory set"),
    2556: ("Limit DC Current",               "raw",    "confirmed", "DC current limit"),
    2557: ("Current Ramp Rate",              "raw",    "guessed",   "How fast current ramps up"),
    2558: ("Max Electrical Frequency",       "raw",    "guessed",   "Max motor electrical frequency"),
    2559: ("Rate Phase Current",             "raw",    "confirmed", "Rated phase current"),
    2560: ("Limit DC Current 2",             "raw",    "confirmed", "Secondary DC current limit"),
    2561: ("Nominal Battery Voltage",        "float",  "guessed",   "Nominal voltage of battery pack"),
    2562: ("Controller Temp Limit",          "raw",    "confirmed", "Temperature at which controller limits power"),
    2568: ("Underwork Temperature",          "raw",    "confirmed", "Temperature to resume full power"),
    2569: ("Rework Temperature",             "raw",    "confirmed", "Temperature to return to normal operation"),
    2570: ("Limited Current Temperature",    "raw",    "confirmed", "Temperature at which current is limited"),
    2571: ("M Underwork Temperature",        "raw",    "confirmed", "Motor underwork temperature"),
    2572: ("M Rework Temperature",           "raw",    "confirmed", "Motor rework temperature"),
    2573: ("M Limited Current Temperature",  "raw",    "confirmed", "Motor limited current temperature"),
    2574: ("Motor Temp Sensor Enable",       "raw",    "confirmed", "0=disabled 1=enabled"),
    2588: ("Motor Direction",                "raw",    "guessed",   "0=forward 1=reverse"),
    2589: ("Cruise Control Enable",          "raw",    "guessed",   "0=disabled 1=enabled"),
    2590: ("EBS Enable",                     "raw",    "guessed",   "Electronic Brake System 0=off 1=on"),
    2591: ("3-Speed Switch Enable",          "raw",    "guessed",   "0=disabled 1=enabled"),
    2592: ("Speed Mode Selection",           "raw",    "guessed",   "1=low 2=mid 3=high"),
    2593: ("Anti-Theft Enable",              "raw",    "guessed",   "0=disabled 1=enabled"),
    2594: ("Reverse Enable",                 "raw",    "guessed",   "0=disabled 1=enabled"),
    2595: ("Current Unlock Flag",            "raw",    "confirmed", "Unlocks higher current limits"),
    2596: ("Reverse Current Limit",          "raw",    "confirmed", "Current limit when reversing"),
    2597: ("Flux Weakening Enable",          "raw",    "confirmed", "0=disabled 1=enabled"),
    2598: ("Flux Weaken Current",            "raw",    "confirmed", "Current used for flux weakening"),
    2599: ("Electric Brake Phase Current",   "raw",    "confirmed", "Phase current during electric braking"),
    2600: ("Slide Recharge Enable",          "raw",    "confirmed", "0=disabled 1=enabled"),
    2601: ("Slide Recharge Phase Current",   "raw",    "confirmed", "Phase current during slide recharge"),
    2602: ("Slide Recharge Speed",           "raw",    "confirmed", "Speed threshold to start slide recharge"),
    2603: ("PAS Enable",                     "raw",    "guessed",   "Pedal Assist 0=disabled 1=enabled"),
    2608: ("Throttle Min Volt",              "dfloat", "confirmed", "Minimum throttle voltage (V)"),
    2609: ("Throttle Max Volt",              "dfloat", "confirmed", "Maximum throttle voltage (V)"),
    2610: ("Accelerate Time",                "raw",    "confirmed", "Acceleration ramp time (ms)"),
    2611: ("Decelerate Time",                "raw",    "confirmed", "Deceleration ramp time (ms)"),
    2612: ("Throttle Middle Volt",           "dfloat", "confirmed", "Middle throttle voltage (V)"),
    2613: ("Throttle Middle Phase Current",  "raw",    "confirmed", "Phase current at middle throttle"),
    2614: ("Throttle Type",                  "raw",    "guessed",   "0=hall throttle 1=potentiometer"),
    2628: ("Motor Type",                     "raw",    "guessed",   "0=hub motor 1=mid drive"),
    2629: ("Encoder Type",                   "raw",    "guessed",   "Sensor type selection"),
    2630: ("Brake Input Type",               "raw",    "guessed",   "Brake signal input type"),
    2631: ("Motor Pn",                       "raw",    "confirmed", "Number of motor pole pairs"),
    2632: ("Motor Resistance Rs",            "raw",    "guessed",   "Motor stator resistance (mOhm)"),
    2633: ("Motor Inductance Ls",            "raw",    "guessed",   "Motor stator inductance (uH)"),
    2634: ("Motor Lmd",                      "raw",    "confirmed", "Motor d-axis inductance"),
    2635: ("Speed Limit Mode",               "raw",    "confirmed", "0=no limit 1=limit enabled"),
    2636: ("Motor Limit Speed",              "raw",    "confirmed", "Maximum allowed motor speed"),
    2637: ("Low Speed Set",                  "raw",    "confirmed", "Low speed mode limit (%)"),
    2638: ("Middle Speed Set",               "raw",    "confirmed", "Middle speed mode limit (%)"),
    2639: ("High Speed Set",                 "raw",    "guessed",   "High speed mode limit (%)"),
    2640: ("Max PWM Duty Cycle",             "raw",    "guessed",   "Maximum PWM duty cycle 0-2047"),
    2648: ("Current Loop Kp",                "raw",    "confirmed", "Current loop proportional gain"),
    2649: ("Current Loop Ki",                "raw",    "confirmed", "Current loop integral gain"),
    2650: ("Hall Angle Test Switch",         "raw",    "confirmed", "0=normal 1=test mode"),
    2651: ("Control Mode",                   "raw",    "confirmed", "0=normal 1=hall angle test"),
    2652: ("Test Given Current",             "raw",    "confirmed", "Current used during angle test"),
    2653: ("Hall Angle",                     "raw",    "confirmed", "Hall sensor angle offset"),
    2654: ("Speed Loop Kp",                  "raw",    "guessed",   "Speed loop proportional gain"),
    2655: ("Speed Loop Ki",                  "raw",    "guessed",   "Speed loop integral gain"),
    2656: ("Speed Loop Kd",                  "raw",    "guessed",   "Speed loop derivative gain"),
    2657: ("PWM Frequency",                  "raw",    "guessed",   "PWM switching frequency setting"),
    2658: ("Reserved 1",                     "raw",    "guessed",   "Unknown reserved"),
    2659: ("Reserved 2",                     "raw",    "guessed",   "Unknown reserved"),
    2660: ("Reserved 3",                     "raw",    "guessed",   "Unknown reserved"),
    4038: ("Firmware Version",               "raw",    "guessed",   "Controller firmware version"),
    4039: ("Initial Register",               "raw",    "confirmed", "Startup handshake register"),
}

GROUPS = {
    "Current and Voltage":   [2548,2549,2550,2551,2552,2553,2554,2556,2557,2558,2559,2560],
    "Temperature":           [2562,2568,2569,2570,2571,2572,2573,2574],
    "Throttle":              [2608,2609,2610,2611,2612,2613,2614],
    "Motor Parameters":      [2631,2632,2633,2634,2561],
    "Speed and Performance": [2635,2636,2637,2638,2639,2640,2597,2598],
    "Braking and Recharge":  [2599,2600,2601,2602,2596],
    "Control Loop PID":      [2648,2649,2654,2655,2656],
    "Features and Switches": [2588,2589,2590,2591,2592,2593,2594,2595,2603],
    "Debug and Advanced":    [2650,2651,2652,2653,2657,2658,2659,2660,4038,4039,2555],
}

def cvt(raw, t):
    if t == "float":  return round(raw / SINGLE_FLOAT, 2)
    if t == "dfloat": return round(raw / DOUBLE_FLOAT, 2)
    return raw

def read_one(reg):
    raw = ctrl.read_register(reg)
    time.sleep(0.05)
    return raw

# ── Routes ─────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_file("ui.html")

@app.route("/api/connect", methods=["POST"])
def api_connect():
    try:
        ctrl.write_register(4039, 13345)
        time.sleep(0.1)
        ctrl.write_register(4039, 13345)
        time.sleep(0.1)
        ctrl.write_register(4039, 13345)
        time.sleep(0.3)
        # Test read to confirm
        ctrl.read_register(2748)
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Connect error: {e}")
        return jsonify({"ok": False, "error": str(e)})

@app.route("/api/live")
def api_live():
    out = {}
    live_regs = [2748, 2749, 2754, 2755, 2757, 2759, 2752, 2753, 2632, 2633]
    for reg in live_regs:
        try:
            raw = read_one(reg)
            conv = "float" if reg == 2749 else "dfloat" if reg == 2759 else "raw"
            out[reg] = {"raw": raw, "value": cvt(raw, conv)}
        except Exception as e:
            print(f"Live error {reg}: {e}")
            out[reg] = {"raw": None, "value": None}
    return jsonify(out)

@app.route("/api/registers")
def api_registers():
    out = {}
    for reg, (name, conv, status, desc) in REGISTERS.items():
        try:
            raw = read_one(reg)
            val = cvt(raw, conv)
        except:
            raw = None
            val = None
        out[reg] = {"name": name, "raw": raw, "value": val,
                    "conv": conv, "status": status, "desc": desc,
                    "blocked": reg in BLOCKED or status == "danger"}
    return jsonify({"regs": out, "groups": GROUPS})

@app.route("/api/write", methods=["POST"])
def api_write():
    d = request.json
    reg = int(d["reg"])
    val = int(d["val"])
    if reg in BLOCKED:
        return jsonify({"ok": False, "error": "Blocked register"})
    try:
        old = ctrl.read_register(reg)
        time.sleep(0.05)
        ctrl.write_register(reg, val)
        return jsonify({"ok": True, "old": old, "new": val})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)})

@app.route("/api/backup", methods=["POST"])
def api_backup():
    data = {}
    for reg, (name, conv, status, desc) in REGISTERS.items():
        try:
            raw = read_one(reg)
            data[reg] = {"name": name, "raw": raw, "value": cvt(raw, conv)}
        except:
            pass
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"backup_{ts}.json"
    folder = os.path.join(os.path.expanduser("~"), "Desktop", "Sabvoton Backups")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, fname), "w") as f:
        json.dump(data, f, indent=2)
    return jsonify({"ok": True, "filename": fname})

@app.route("/api/restore", methods=["POST"])
def api_restore():
    fname = request.json["filename"]
    folder = os.path.join(os.path.expanduser("~"), "Desktop", "Sabvoton Backups")
    path = os.path.join(folder, fname)
    if not os.path.exists(path):
        return jsonify({"ok": False, "error": "File not found"})
    with open(path) as f:
        data = json.load(f)
    ok, fail = 0, 0
    for reg_str, info in data.items():
        reg = int(reg_str)
        if reg in BLOCKED: continue
        try:
            ctrl.write_register(reg, info["raw"])
            time.sleep(0.05)
            ok += 1
        except:
            fail += 1
    return jsonify({"ok": True, "restored": ok, "failed": fail})

@app.route("/api/backups")
def api_backups():
    folder = os.path.join(os.path.expanduser("~"), "Desktop", "Sabvoton Backups")
    if not os.path.exists(folder):
        return jsonify({"files": []})
    files = sorted([f for f in os.listdir(folder) if f.endswith(".json")], reverse=True)
    return jsonify({"files": files})

@app.route("/api/stop", methods=["POST"])
def api_stop():
    import threading
    t = threading.Timer(0.5, lambda: os._exit(0))
    t.start()
    return jsonify({"ok": True})

# ── Logging ────────────────────────────────────────────────────────────
logging_active = False
log_file_path = None
log_registers = [2748,2749,2750,2751,2752,2753,2754,2755,2756,2757,2758,2759,
                 2760,2761,2762,2763,2764,2765,2766,2767,2768,2769,2770,2771,2772,2773]

@app.route("/api/log/start", methods=["POST"])
def log_start():
    global logging_active, log_file_path
    folder = os.path.join(os.path.expanduser("~"), "Desktop", "Sabvoton Logs")
    os.makedirs(folder, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file_path = os.path.join(folder, f"log_{ts}.csv")
    # Write header
    with open(log_file_path, "w") as f:
        header = "timestamp," + ",".join([
            "2748_status","2749_battery_v","2750_weaken_cmd","2751_weaken_fbk",
            "2752_torque_cmd","2753_torque_fbk","2754_ctrl_temp","2755_motor_temp",
            "2756_motor_angle","2757_speed_rpm","2758_hall_status","2759_throttle_v",
            "2760","2761","2762","2763","2764","2765","2766","2767",
            "2768","2769","2770","2771","2772","2773"
        ])
        f.write(header + "\n")
    logging_active = True
    return jsonify({"ok": True, "filename": os.path.basename(log_file_path)})

@app.route("/api/log/sample", methods=["POST"])
def log_sample():
    global logging_active, log_file_path
    if not logging_active or not log_file_path:
        return jsonify({"ok": False, "error": "Not logging"})
    try:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        values = []
        for reg in log_registers:
            try:
                raw = ctrl.read_register(reg)
                time.sleep(0.03)
                # Convert known ones
                if reg == 2749: values.append(str(round(raw / SINGLE_FLOAT, 2)))
                elif reg == 2759: values.append(str(round(raw / DOUBLE_FLOAT, 2)))
                else: values.append(str(raw))
            except:
                values.append("")
        with open(log_file_path, "a") as f:
            f.write(ts + "," + ",".join(values) + "\n")
        return jsonify({"ok": True, "values": values})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)})

@app.route("/api/log/stop", methods=["POST"])
def log_stop():
    global logging_active
    logging_active = False
    return jsonify({"ok": True, "path": log_file_path})

if __name__ == "__main__":
    print("\n" + "="*45)
    print("  SABVOTON INTERFACE - Open in browser:")
    print("  http://localhost:5000")
    print("="*45 + "\n")
    app.run(port=5000, debug=False, threaded=False)
