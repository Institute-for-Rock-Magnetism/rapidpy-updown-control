"""Tests for the legacy vacuum controller's exact serial evidence."""
from __future__ import annotations

import unittest
from unittest import mock

import sys
from pathlib import Path

# Source checkout: the shared backend and sibling modules sit next to this repository.
sys.path[:0] = [str(p) for p in Path(__file__).resolve().parents[1:3]]

from rapidpy_common.tests.fakes import FakeVacuumSerial as _FakeVacuumSerial
from updown_control.app import VacuumCommunicationError, VacuumController


class VacuumControllerTransportTests(unittest.TestCase):
    def test_enable_records_exact_commands_and_acknowledgements(self) -> None:
        events: list[tuple[str, str, str]] = []
        controller = VacuumController(trace=lambda *event: events.append(event))
        controller._serial = _FakeVacuumSerial(  # type: ignore[attr-defined]
            {"10MFF": "MOTOR-ON", "10VFF": "VALVE-OPEN"}
        )

        with mock.patch("updown_control.app.time.sleep"):
            controller.set_enabled(True)

        commands = [
            payload.decode("ascii")
            for payload in controller._serial.writes  # type: ignore[attr-defined]
            if payload != b"\r"
        ]
        self.assertEqual(commands, ["E", "10MFF", "O", "10VFF"])
        self.assertEqual(
            [(direction, payload) for direction, payload, _detail in events],
            [
                ("TX", "E"),
                ("TX", "10MFF"),
                ("RX", "MOTOR-ON"),
                ("TX", "O"),
                ("TX", "10VFF"),
                ("RX", "VALVE-OPEN"),
            ],
        )
        self.assertTrue(controller.is_enabled)

    def test_missing_or_unterminated_response_fails_without_changing_state(self) -> None:
        events: list[tuple[str, str, str]] = []
        controller = VacuumController(trace=lambda *event: events.append(event))
        controller._serial = _FakeVacuumSerial({})  # type: ignore[attr-defined]

        with mock.patch("updown_control.app.time.sleep"):
            with self.assertRaises(VacuumCommunicationError):
                controller.set_motor_power(True)

        self.assertFalse(controller.is_enabled)
        self.assertEqual(events[-1][0], "ERROR")
        self.assertIn("no reply", events[-1][2])

    def test_output_commands_reject_errors_and_other_output_states(self) -> None:
        for method, enabled, command, reply in (
            ('set_motor_power', True, '10MFF', 'ERR'),
            ('set_valve_connect', True, '10VFF', 'MOTOR ON'),
            ('set_motor_power', False, '10M00', 'ON'),
            ('set_valve_connect', False, '10V00', 'ERR'),
        ):
            with self.subTest(command=command, reply=reply), mock.patch('updown_control.app.time.sleep'):
                controller = VacuumController()
                controller._serial = _FakeVacuumSerial({command: reply})
                with self.assertRaisesRegex(VacuumCommunicationError, 'did not positively acknowledge'):
                    getattr(controller, method)(enabled)
                self.assertEqual(controller.acknowledgements[-1], {'command': command, 'reply': reply})


if __name__ == "__main__":
    unittest.main(verbosity=2)
