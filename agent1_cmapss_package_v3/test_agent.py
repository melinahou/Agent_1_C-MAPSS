
import copy
import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from predict import predict

ROOT = Path(__file__).resolve().parent

CASES = json.loads(
    (ROOT / 'reference_cases.json').read_text()
)

CONFIG = json.loads(
    (ROOT / 'agent1_config.json').read_text()
)


class RegressionTests(unittest.TestCase):

    def check_reference(self, actual, expected):
        self.assertEqual(set(actual), set(expected))

        for key in ('rul', 'lower', 'upper', 'coverage'):
            self.assertAlmostEqual(
                actual[key], expected[key], delta=1e-3
            )

        for key in (
            'agent', 'unit', 'cycle', 'escalate', 'reason'
        ):
            self.assertEqual(actual[key], expected[key])

    def test_reference_cases(self):
        for case in CASES:
            with self.subTest(unit=case['expected']['unit']):
                actual = predict(pd.DataFrame(case['rows']))
                self.check_reference(
                    actual, case['expected']
                )

    def test_interval_bounds(self):
        for case in CASES:
            r = predict(pd.DataFrame(case['rows']))
            self.assertTrue(
                0 <= r['lower'] <= r['rul']
                <= r['upper'] <= 125
            )

    def test_escalation_consistency(self):
        for case in CASES:
            r = predict(pd.DataFrame(case['rows']))
            spread = case['diagnostics']['spread']

            reasons = []

            if r['lower'] <= CONFIG['warning_horizon']:
                reasons.append(
                    'lower_bound_below_warning_horizon'
                )

            if spread > CONFIG['spread_limit']:
                reasons.append('high_uncertainty')

            self.assertEqual(r['reason'], reasons)
            self.assertEqual(
                r['escalate'], bool(reasons)
            )
            self.assertNotIn(
                'wide_prediction_interval', r['reason']
            )

    def test_deliberate_mismatch(self):
        case = CASES[0]
        incorrect = copy.deepcopy(case['expected'])
        incorrect['rul'] += 10

        with self.assertRaises(AssertionError):
            self.check_reference(
                predict(pd.DataFrame(case['rows'])),
                incorrect
            )

    def test_short_history(self):
        frame = pd.DataFrame(CASES[0]['rows'][:2])

        with self.assertRaises(ValueError):
            predict(frame)

    def test_missing_columns(self):
        frame = pd.DataFrame(CASES[0]['rows'])
        frame = frame.drop(columns=['Sensor_2'])

        with self.assertRaises(ValueError):
            predict(frame)

    def test_invalid_cycles(self):
        frame = pd.DataFrame(CASES[0]['rows'])
        frame.loc[1, 'Cycle'] = frame.loc[0, 'Cycle']

        with self.assertRaises(ValueError):
            predict(frame)

    def test_multiple_engines(self):
        frame = pd.DataFrame(CASES[0]['rows'])
        frame.loc[0, 'Unit'] += 1000

        with self.assertRaises(ValueError):
            predict(frame)

    def test_nonfinite_input(self):
        frame = pd.DataFrame(CASES[0]['rows'])
        frame.loc[0, 'Sensor_2'] = np.nan

        with self.assertRaises(ValueError):
            predict(frame)


if __name__ == '__main__':
    unittest.main(verbosity=2)
