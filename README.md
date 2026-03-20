# MQCOM-software

Web-based tool to read, edit, backup and restore Sabvoton (MQCOM) controller registers without the official desktop software.

## Features

- Connect to controller through Modbus serial (RTU).
- Read grouped controller registers in a browser UI.
- Edit writable registers from the UI.
- Block dangerous register writes (for example factory calibration).
- Create JSON backups and restore them later.
- Live telemetry view (battery, RPM, temperatures, throttle, etc.).
- CSV data logging for live register analysis.

## Project Structure

- `server.py`: Flask API + Modbus communication logic.
- `ui.html`: Frontend dashboard.
- `MQCOM_configuration.bat`: Quick launcher for Windows.

## Requirements

- Windows (launcher is a `.bat` file).
- Python 3.9+ required (earlier Python 3 versions are not supported or tested).
- Google Chrome installed (launcher uses `chrome.exe`).
- USB-to-serial connection to the controller.

Python dependencies are listed in `requirements.txt`.

## Installation

From the `MQCOM-software` folder:

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
.venv\\Scripts\\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Before first run, set your correct serial port in `server.py`:

```python
ctrl = minimalmodbus.Instrument('COM5', 1)
```

Replace `COM5` with your adapter port (for example `COM3`, `COM7`, etc.).

If needed, also adjust:

- baudrate
- parity
- timeout

to match your controller setup.

## Run

Option 1 (recommended on Windows):

1. Double-click `MQCOM_configuration.bat`.
2. A browser window opens at `http://localhost:5000`.

Option 2 (manual):

```bash
python server.py
```

Then open `http://localhost:5000` in your browser.

## Backup and Logs

- Backups are saved to: `Desktop/Sabvoton Backups`
- Logs are saved to: `Desktop/Sabvoton Logs`

## API Endpoints (summary)

- `POST /api/connect`: handshake/connect.
- `GET /api/live`: read live telemetry registers.
- `GET /api/registers`: read configured register map.
- `POST /api/write`: write single register value.
- `POST /api/backup`: save backup file.
- `POST /api/restore`: restore from backup file.
- `GET /api/backups`: list backup files.
- `POST /api/stop`: stop the server process.

## Safety Notes

- Some register descriptions are still guessed and may be inaccurate.
- Writing incorrect values can make the controller unstable or unsafe.
- Dangerous/factory registers should not be changed.
- Always create a backup before editing values.

## Known Limitations

- Not all registers are fully verified.
- Read/write reliability depends on cable quality, COM settings and controller state.
- This is a community reverse-engineering project in active development.

## Credits

- Inspired by Slothorpe's `SabvotonCommandLineInterface`.
