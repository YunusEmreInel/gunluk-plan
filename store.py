"""Veri katmanı: günlük görevler + pinlenmiş (tekrarlayan) görevler.

Veri yapısı (JSON):
  tasks:     tek seferlik görevler  {id, title, date}
  recurring: pinlenmiş görevler     {id, title, start, end|None, days:[0..6]}
             days: 0=Pazartesi ... 6=Pazar
  done:      {"YYYY-MM-DD": [görev id'leri]}  -> o günde tamamlananlar
  skipped:   {"YYYY-MM-DD": [recurring id'leri]} -> sadece o gün gizlenen pinliler
  settings:  {"theme": "..."}
"""
from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

ALL_DAYS = [0, 1, 2, 3, 4, 5, 6]


def default_path() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / "GunlukTodo" / "data.json"


def _d(day: date) -> str:
    return day.isoformat()


@dataclass
class TaskView:
    id: str
    title: str
    pinned: bool
    done: bool
    days: list[int]


class Store:
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path else default_path()
        self.data = {"tasks": [], "recurring": [], "done": {}, "skipped": {}, "settings": {}}
        self.load()

    # ---------- kalıcılık ----------
    def load(self) -> None:
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                for k in self.data:
                    if k in loaded:
                        self.data[k] = loaded[k]
            except (json.JSONDecodeError, OSError):
                # bozuk dosyayı yedekle, boş başla
                self.path.replace(self.path.with_suffix(".bozuk.json"))

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    # ---------- ayarlar ----------
    def get_setting(self, key: str, default=None):
        return self.data["settings"].get(key, default)

    def set_setting(self, key: str, value) -> None:
        self.data["settings"][key] = value
        self.save()

    # ---------- sorgular ----------
    def _rec_active(self, r: dict, day: date) -> bool:
        s = _d(day)
        if s < r["start"]:
            return False
        if r.get("end") and s > r["end"]:
            return False
        if day.weekday() not in r.get("days", ALL_DAYS):
            return False
        return r["id"] not in self.data["skipped"].get(s, [])

    def tasks_for(self, day: date) -> list[TaskView]:
        s = _d(day)
        done = set(self.data["done"].get(s, []))
        out = [
            TaskView(r["id"], r["title"], True, r["id"] in done, r.get("days", ALL_DAYS))
            for r in self.data["recurring"]
            if self._rec_active(r, day)
        ]
        out += [
            TaskView(t["id"], t["title"], False, t["id"] in done, [])
            for t in self.data["tasks"]
            if t["date"] == s
        ]
        return out

    def progress(self, day: date) -> tuple[int, int]:
        items = self.tasks_for(day)
        return sum(t.done for t in items), len(items)

    # ---------- değişiklikler ----------
    def add_task(self, title: str, day: date, pinned: bool = False, days: list[int] | None = None) -> str:
        tid = uuid.uuid4().hex[:12]
        if pinned:
            self.data["recurring"].append(
                {"id": tid, "title": title, "start": _d(day), "end": None, "days": days or ALL_DAYS}
            )
        else:
            self.data["tasks"].append({"id": tid, "title": title, "date": _d(day)})
        self.save()
        return tid

    def _find(self, tid: str) -> tuple[str, dict] | tuple[None, None]:
        for kind in ("recurring", "tasks"):
            for item in self.data[kind]:
                if item["id"] == tid:
                    return kind, item
        return None, None

    def set_done(self, tid: str, day: date, done: bool) -> None:
        lst = self.data["done"].setdefault(_d(day), [])
        if done and tid not in lst:
            lst.append(tid)
        elif not done and tid in lst:
            lst.remove(tid)
        if not lst:
            self.data["done"].pop(_d(day), None)
        self.save()

    def rename(self, tid: str, title: str) -> None:
        _, item = self._find(tid)
        if item:
            item["title"] = title
            self.save()

    def pin(self, tid: str, day: date, days: list[int] | None = None) -> None:
        """Tek seferlik görevi bu günden itibaren tekrarlayan yap."""
        kind, item = self._find(tid)
        if kind != "tasks":
            return
        self.data["tasks"].remove(item)
        self.data["recurring"].append(
            {"id": tid, "title": item["title"], "start": item["date"], "end": None, "days": days or ALL_DAYS}
        )
        self.save()

    def set_days(self, tid: str, days: list[int]) -> None:
        kind, item = self._find(tid)
        if kind == "recurring" and days:
            item["days"] = days
            self.save()

    def unpin(self, tid: str, day: date) -> None:
        """Bu günden itibaren tekrarı bitir; bu gün tek seferlik görev olarak kalsın."""
        kind, item = self._find(tid)
        if kind != "recurring":
            return
        self._end_before(item, day)
        new_id = uuid.uuid4().hex[:12]
        self.data["tasks"].append({"id": new_id, "title": item["title"], "date": _d(day)})
        lst = self.data["done"].get(_d(day), [])
        if tid in lst:
            lst[lst.index(tid)] = new_id
        self.save()

    def _end_before(self, item: dict, day: date) -> None:
        if _d(day) <= item["start"]:
            # hiç geçmişi yok -> tamamen kaldır
            self.data["recurring"].remove(item)
        else:
            item["end"] = _d(day - timedelta(days=1))

    def delete(self, tid: str, day: date, scope: str = "all") -> None:
        """scope: 'today' (pinli görevi sadece bu gün gizle), 'future' (bugünden itibaren), 'all'."""
        kind, item = self._find(tid)
        if kind is None:
            return
        if kind == "tasks":
            self.data["tasks"].remove(item)
        elif scope == "today":
            self.data["skipped"].setdefault(_d(day), []).append(tid)
        elif scope == "future":
            self._end_before(item, day)
        else:
            self.data["recurring"].remove(item)
        if scope != "today":
            lst = self.data["done"].get(_d(day), [])
            if tid in lst:
                lst.remove(tid)
        self.save()

    def move_unfinished(self, src: date, dst: date) -> int:
        """Bir günün bitmemiş tek seferlik görevlerini başka güne taşı."""
        done = set(self.data["done"].get(_d(src), []))
        n = 0
        for t in self.data["tasks"]:
            if t["date"] == _d(src) and t["id"] not in done:
                t["date"] = _d(dst)
                n += 1
        if n:
            self.save()
        return n
