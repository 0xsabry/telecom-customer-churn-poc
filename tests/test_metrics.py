import unittest

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from src.gci_telecom_churn_analysis import (
    auc_score,
    average_precision,
    prepare_features,
)


class BinaryRankingMetricTests(unittest.TestCase):
    def test_roc_auc_all_tied_scores_is_chance_level(self):
        self.assertEqual(auc_score([0, 1], [0.5, 0.5]), 0.5)

    def test_roc_auc_matches_sklearn_for_perfect_and_reversed_order(self):
        self.assertEqual(auc_score([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]), 1.0)
        self.assertEqual(auc_score([0, 0, 1, 1], [0.9, 0.8, 0.2, 0.1]), 0.0)

    def test_roc_auc_matches_sklearn_with_repeated_ties(self):
        labels = np.array([0, 1, 0, 1, 1, 0])
        scores = np.array([0.2, 0.2, 0.5, 0.5, 0.8, 0.8])
        self.assertAlmostEqual(auc_score(labels, scores), roc_auc_score(labels, scores))

    def test_average_precision_all_tied_scores_is_prevalence(self):
        labels = np.array([0, 1, 0, 1])
        scores = np.full(4, 0.5)
        self.assertEqual(average_precision(labels, scores), 0.5)

    def test_average_precision_matches_sklearn_with_repeated_ties(self):
        labels = np.array([0, 1, 0, 1, 1, 0])
        scores = np.array([0.2, 0.2, 0.5, 0.5, 0.8, 0.8])
        self.assertAlmostEqual(
            average_precision(labels, scores),
            average_precision_score(labels, scores),
        )

    def test_metrics_reject_single_class_targets(self):
        for metric in (auc_score, average_precision):
            with self.subTest(metric=metric.__name__):
                with self.assertRaisesRegex(ValueError, "each class"):
                    metric([1, 1], [0.2, 0.8])

    def test_feature_preparation_handles_all_missing_training_numeric_column(self):
        train = pd.DataFrame({
            "Customer_ID": [1, 2],
            "churn": [0, 1],
            "empty_feature": [np.nan, np.nan],
            "usage": [10.0, 20.0],
        })
        test = pd.DataFrame({
            "Customer_ID": [3],
            "churn": [0],
            "empty_feature": [np.nan],
            "usage": [30.0],
        })

        X_train, X_test, feature_names = prepare_features(train, test, "churn")

        self.assertEqual(feature_names, ["empty_feature", "usage"])
        self.assertTrue(np.isfinite(X_train).all())
        self.assertTrue(np.isfinite(X_test).all())
        np.testing.assert_array_equal(X_train[:, 0], [0.0, 0.0])
        np.testing.assert_array_equal(X_test[:, 0], [0.0])


if __name__ == "__main__":
    unittest.main()
