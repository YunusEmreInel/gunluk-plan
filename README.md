# Günlük Plan — Daily To-Do for Windows

A themed desktop to-do app built with Python and PySide6. It opens on today's tasks,
lets you browse past and future days, and supports **pinned (recurring) tasks** so
routines like "study English" don't have to be re-entered every day.

## Features
- **Day view:** opens on today, with ‹ › buttons, `Ctrl+←` / `Ctrl+→`, and a calendar picker
  (days with tasks are highlighted).
- **Pinned tasks:** pin a task and it appears on that day and every day after.
  - Completion is tracked per day.
  - Can be limited to weekdays, weekends, or specific days.
  - When deleting: hide for one day, remove from this day on, or delete entirely.
    Unpinning keeps past history.
- **Carry over:** move unfinished tasks from a past day to today in one click.
- **Editing:** double-click to rename; right-click for more options (move to tomorrow, set days…).
- **5 themes:** Gece Moru, Okyanus, Orman, Gün Batımı, Kağıt. The Windows title bar and the icon follow the theme.
- **Local data:** stored at `%APPDATA%\GunlukTodo\data.json`.

## Setup
```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```
This creates a `.venv` folder, installs PySide6 into it, and adds a **Günlük Plan** shortcut to the desktop.
To run it by hand: `.venv\Scripts\pythonw.exe gunluk_todo.pyw`.

If the app won't open, check `%APPDATA%\GunlukTodo\error.log`.

## Tests
```powershell
pip install pytest
pytest -q
```
