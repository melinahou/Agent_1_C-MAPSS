
import json
import unittest
import copy

from pathlib import Path

import pandas as pd

from predict import predict


ROOT = Path(__file__).resolve().parent

CASES = json.loads(
    (ROOT / 'reference_cases.json').read_text()
)


class RegressionTests(unittest.TestCase):

    def compare(self, actual, expected):

        self.assertEqual(
            set(actual.keys()),
            set(expected.keys())
        )

        for k in ('rul', 'lower', 'upper', 'coverage'):

            self.assertAlmostEqual(
                actual[k],
                expected[k],
                delta=1e-3
            )

        for k in ('agent', 'unit', 'cycle',
                  'escalate', 'reason'):

            self.assertEqual(
                actual[k],
                expected[k]
            )

    def test_reference_cases(self):

        for case in CASES:

            actual = predict(
                pd.DataFrame(case['rows'])
            )

            self.compare(actual, case['expected'])

    def test_interval_bounds(self):

        for case in CASES:

            result = predict(
                pd.DataFrame(case['rows'])
            )

            self.assertTrue(
                0 <= result['lower']
                <= result['rul']
                <= result['upper']
                <= 125
            )

    def test_escalation_consistency(self):

        for case in CASES:

            result = predict(
                pd.DataFrame(case['rows'])
            )

            reasons = []

            if result['lower'] <= 50:
                reasons.append(
                    'lower_bound_below_warning_horizon'
                )

            if result['upper'] - result['lower'] > 60:
                reasons.append(
                    'wide_prediction_interval'
                )

            self.assertEqual(result['reason'], reasons)

            self.assertEqual(
                result['escalate'],
                bool(reasons)
            )

    def test_deliberate_mismatch(self):

        case = CASES[0]

        expected = copy.deepcopy(case['expected'])

        expected['rul'] += 10

        with self.assertRaises(AssertionError):

            self.compare(
                predict(pd.DataFrame(case['rows'])),
                expected
            )

    def test_short_history(self):

        with self.assertRaises(ValueError):

            predict(
                pd.DataFrame(CASES[0]['rows'][:2])
            )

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


if __name__ == '__main__':

    unittest.main(verbosity=2)

