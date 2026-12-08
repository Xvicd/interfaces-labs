# -*- coding: utf-8 -*-
"""Автопроверка прототипа ЛР2 перед показом преподавателю."""
from __future__ import annotations

import json
import statistics
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class PrototypeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = (HERE / "resilib_prototype.html").read_text(encoding="utf-8")
        cls.events = [json.loads(line) for line in (HERE / "test_logs.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

    def test_event_logger_is_connected(self) -> None:
        self.assertIn("event_logger.js", self.html)
        self.assertTrue((HERE / "event_logger.js").is_file())

    def test_all_screens_present(self) -> None:
        for code in ("E1", "E2", "E3", "E4", "E5", "E6", "E7"):
            self.assertIn(f"switchScreen('{code}')", self.html)

    def test_all_dialogs_present(self) -> None:
        for code in ("M1", "M2", "M3", "M4", "M5"):
            self.assertIn(f"openModal('{code}')", self.html)

    def test_log_has_three_scenarios_and_five_participants(self) -> None:
        starts = [e for e in self.events if e["action"] == "scenario_start"]
        ends = [e for e in self.events if e["action"] == "scenario_end"]
        self.assertEqual(len(starts), 15)
        self.assertEqual(len(ends), 15)
        self.assertEqual({e["object"]["id"] for e in starts}, {"S1", "S2", "S3"})

    def test_statistics_match_regression_values(self) -> None:
        sessions: dict[str, list[float]] = {"S1": [], "S2": [], "S3": []}
        opened: dict[tuple[str, str, str], str] = {}
        for event in self.events:
            if event["object"]["type"] != "scenario":
                continue
            key = (event["actor"]["id"], event["object"]["id"], event["context"]["correlation_id"])
            if event["action"] == "scenario_start":
                opened[key] = event["timestamp"]
            elif event["action"] == "scenario_end" and key in opened:
                from datetime import datetime
                start = datetime.fromisoformat(opened[key].replace("Z", "+00:00"))
                end = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
                sessions[event["object"]["id"]].append(round((end - start).total_seconds(), 3))
        expected = {"S1": 20.60, "S2": 33.20, "S3": 72.40}
        for scenario, mean in expected.items():
            self.assertAlmostEqual(statistics.mean(sessions[scenario]), mean, places=2)

    def test_report_exists(self) -> None:
        self.assertTrue((HERE / "ЧМИ_ЛР2_Прототип_и_тестирование_Гиндуллин.docx").is_file())


if __name__ == "__main__":
    unittest.main()
