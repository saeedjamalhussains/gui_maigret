# Maigret GUI

A PyQt6 desktop front-end for [Maigret](https://github.com/soxoj/maigret), imported as a Python library rather than shelled out to via subprocess, so results stream in live as structured data.

## Features

- Search one or more usernames at once
- Choose top 500 popular sites, all 3000+, or a custom count
- Filter by Maigret tags, for example `photo` or `dating`
- Optional profile-page parsing for extra linked IDs
- Live progress bar plus results table, with double-click to open the profile URL
- Export results to CSV or JSON
- Dark mode toggle

## Setup

```bash
pip install -r requirements.txt
python main.py
```

## Architecture

- `maigret_gui/worker.py` — `QThread` that runs Maigret's async `maigret()` search coroutine in its own event loop, forwarding each per-site result to the UI thread via Qt signals (`_GuiQueryNotify` replaces Maigret's console notifier).
- `maigret_gui/main_window.py` — PyQt6 UI: inputs, options, progress, results table.
- `maigret_gui/export.py` — CSV/JSON export of collected results.

## Notes

- Only "Claimed" (found) results are added to the visible table; all results, including not-found and errors, are still kept in memory for export.
- Stopping a search cancels the current asyncio task; already-issued requests may still complete before it does.
