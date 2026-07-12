# WhatsApp Bulk Messenger

A desktop automation tool that sends templated WhatsApp messages to contacts loaded from an Excel file. Built with a native Python GUI and browser automation — no paid API required.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-4-43B02A?logo=selenium&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

This app was built to help an organization send announcement messages to a large list of contacts (e.g. parents) without manually opening each chat. You load an Excel sheet of names and phone numbers, write one message template, and the tool drives WhatsApp Web through a browser to deliver the message to every contact automatically — with a configurable delay between sends to stay reliable.

## Features

- **Excel-driven contacts** — reads names and phone numbers straight from an `.xlsx` file with pandas.
- **Automatic phone normalization** — cleans and standardizes numbers to international format (e.g. adds the country code, strips spaces and symbols).
- **Native desktop GUI** — a clean Tkinter interface with a dark theme, live progress bar, per-contact status table, and real-time log.
- **Persistent session** — logs into WhatsApp Web once via QR code and reuses the session, so you don't re-scan every run.
- **Safe sending** — adjustable delay between messages, plus start/stop controls and duplicate filtering.
- **Threaded** — sending runs on a background thread so the interface never freezes.

## Tech Stack

| Area | Tools |
|------|-------|
| Language | Python 3.12 |
| GUI | Tkinter / ttk |
| Browser automation | Selenium, webdriver-manager |
| Data | pandas, openpyxl |
| Imaging | Pillow |

## How It Works

1. The user selects an Excel file. Contacts are parsed (column B = name, column C = phone, starting at row 3) and normalized.
2. Selenium launches Chrome with a persistent user profile and opens WhatsApp Web.
3. The user scans the QR code once to authenticate.
4. For each contact, the app opens a pre-filled chat URL, waits for the message box, and sends the message — updating the progress bar, status table, and log as it goes.

## Installation

```bash
git clone https://github.com/YOUR-USERNAME/whatsapp-bulk-messenger.git
cd whatsapp-bulk-messenger
pip install -r requirements.txt
```

Requires **Google Chrome** installed on the machine.

## Usage

```bash
python whatsapp_gonderici_1.py
```

1. Click **Excel seç** and choose your contacts file (column B = name, column C = phone, data from row 3).
2. Type your message.
3. Set the delay between messages (8–10 seconds recommended).
4. Click **Başlat** and scan the QR code on first run.

## Excel Format

| | A | B (Name) | C (Phone) |
|---|---|----------|-----------|
| Row 1 | | *(header)* | *(header)* |
| Row 2 | | *(header)* | *(header)* |
| Row 3 | | John Smith | 0501234567 |
| Row 4 | | Jane Doe | +994559876543 |

## Notes

- This project uses WhatsApp Web automation for legitimate, opt-in organizational messaging. Respect WhatsApp's terms of service and anti-spam rules, and only message people who expect to hear from you.
- Personal data (`yoxlama.xlsx`) and the login session folder are excluded from version control via `.gitignore`.

## License

MIT
