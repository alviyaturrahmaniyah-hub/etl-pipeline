import unittest
from unittest.mock import patch, MagicMock
import pandas as pd

from utils import load


class TestLoadFunctions(unittest.TestCase):

    def setUp(self):
        """Menyiapkan data dummy untuk testing."""
        self.sample = pd.DataFrame({
            "Title": ["Item 1", "Item 2"],
            "Price": [160000, 320000],
            "Rating": [4.0, 4.5],
            "Colors": [2, 3],
            "Size": ["M", "L"],
            "Gender": ["Men", "Women"],
            "timestamp": ["2024-01-01 10:00:00", "2024-01-02 11:00:00"]
        })


    @patch("utils.load.pd.DataFrame.to_csv")
    def test_save_csv_ok(self, mock_csv):
        """Test penyimpanan CSV berhasil."""
        mock_csv.return_value = None

        result = load.save_csv(self.sample)
        self.assertTrue(result)


    @patch("utils.load.create_engine")
    def test_save_postgres_ok(self, mock_engine):
        """Test penyimpanan ke database berhasil."""
        fake_engine = MagicMock()
        mock_engine.return_value = fake_engine

        result = load.save_postgres(self.sample)
        self.assertTrue(result)


    @patch("utils.load.gspread.authorize")
    @patch("utils.load.Credentials.from_service_account_file")
    def test_save_gsheet_ok(self, mock_creds, mock_auth):
        """Test upload ke Google Sheets."""
        fake_client = MagicMock()
        fake_sheet = MagicMock()

        mock_auth.return_value = fake_client
        fake_client.open_by_key.return_value.worksheet.return_value = fake_sheet

        with patch("utils.load.GSHEET_LINK", "https://docs.google.com/spreadsheets/d/test"):
            result = load.save_gsheet(self.sample)

        self.assertTrue(result)


    @patch("utils.load.save_csv", return_value=True)
    @patch("utils.load.save_postgres", return_value=True)
    @patch("utils.load.Path.exists", return_value=False)
    def test_load_data_without_gsheet(self, mock_path, mock_db, mock_csv):
        """Test load tanpa Google Sheets."""
        result = load.load_data(self.sample)

        self.assertTrue(result["csv"])
        self.assertTrue(result["postgres"])
        self.assertFalse(result["gsheets"])


    @patch("utils.load.save_csv", return_value=False)
    @patch("utils.load.save_postgres", return_value=True)
    def test_load_data_partial_fail(self, mock_db, mock_csv):
        """Test jika salah satu load gagal."""
        result = load.load_data(self.sample)

        self.assertFalse(result["csv"])
        self.assertTrue(result["postgres"])


    def test_prepare_data(self):
        """Test konversi timestamp ke string."""
        result = load.prepare_data(self.sample)

        # ✔ pastikan kolom ada
        self.assertIn("timestamp", result.columns)

        # ✔ FIX PALING AMAN: cek isi string, bukan dtype
        self.assertTrue(isinstance(result["timestamp"].iloc[0], str))

        # ✔ optional: semua row harus string
        self.assertTrue(all(isinstance(x, str) for x in result["timestamp"]))


if __name__ == "__main__":
    unittest.main()