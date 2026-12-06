import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import database


class TestDatabaseIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_file = Path(self.temp_dir.name) / "qa_test.db"
        self.db_path_patch = patch.object(database, "DB_PATH", self.db_file)
        self.db_path_patch.start()
        database.initialize_database()

    def tearDown(self):
        self.db_path_patch.stop()
        self.temp_dir.cleanup()

    def test_database_initializes_tables(self):
        with database.get_connection() as conn:
            tables = {
                row[0] for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        self.assertIn("analysis_history", tables)
        self.assertIn("watchlist", tables)

    def test_watchlist_add_duplicate_and_remove(self):
        database.add_to_watchlist("RELIANCE.NS")
        database.add_to_watchlist("RELIANCE.NS")

        watchlist = database.get_watchlist()
        self.assertEqual(len(watchlist), 1)
        self.assertEqual(watchlist.iloc[0]["symbol"], "RELIANCE.NS")

        database.remove_from_watchlist("RELIANCE.NS")
        self.assertTrue(database.get_watchlist().empty)

    def test_analysis_is_saved_and_can_be_read(self):
        prices = pd.DataFrame({
            "Close": [100.0, 105.0, 110.0, 108.0]
        })
        database.save_analysis("TEST.NS", prices)

        history = database.get_analysis_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history.iloc[0]["symbol"], "TEST.NS")
        self.assertAlmostEqual(history.iloc[0]["latest_price"], 108.0)

    def test_saved_data_persists_after_new_connection(self):
        database.add_to_watchlist("TCS.NS")
        database.save_analysis(
            "TCS.NS",
            pd.DataFrame({"Close": [200.0, 210.0, 220.0]})
        )

        # Reading through fresh connections simulates an app restart.
        fresh_watchlist = database.get_watchlist()
        fresh_history = database.get_analysis_history()

        self.assertIn("TCS.NS", fresh_watchlist["symbol"].tolist())
        self.assertIn("TCS.NS", fresh_history["symbol"].tolist())

    def test_invalid_analysis_data_is_rejected(self):
        with self.assertRaises(ValueError):
            database.save_analysis("EMPTY.NS", pd.DataFrame())

        with self.assertRaises(ValueError):
            database.save_analysis(
                "MISSING.NS",
                pd.DataFrame({"Open": [10.0, 11.0]})
            )


if __name__ == "__main__":
    unittest.main()
