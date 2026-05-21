import unittest
import pandas as pd
import numpy as np

from utils.transform import (
    transform_data,
    parse_price,
    enforce_types,
    validate_dataframe
)


class TestTransformModule(unittest.TestCase):

    def setUp(self):
        """Menyiapkan data mentah untuk pengujian."""
        self.sample_df = pd.DataFrame([
            {
                "Title": "Coat X",
                "Price": "$20.00",
                "Rating": "4.5",
                "Colors": "2 Colors",
                "Size": "Size: M",
                "Gender": "Gender: Male",
                "timestamp": "2024-01-01T00:00:00"
            },
            {
                "Title": "Unknown Product",
                "Price": "$30.00",
                "Rating": "4.8",
                "Colors": "3 Colors",
                "Size": "Size: L",
                "Gender": "Gender: Female",
                "timestamp": "2024-01-01T00:00:00"
            },
            {
                "Title": "Coat X",  # duplicate
                "Price": "$20.00",
                "Rating": "4.5",
                "Colors": "2 Colors",
                "Size": "Size: M",
                "Gender": "Gender: Male",
                "timestamp": "2024-01-01T00:00:00"
            }
        ])

    def test_parse_price(self):
        """Test konversi harga USD ke IDR."""
        result = parse_price(pd.Series(["$10.00", "$0.00", "invalid", None]))

        self.assertEqual(result.iloc[0], 160000)
        self.assertEqual(result.iloc[1], 0)
        self.assertTrue(pd.isna(result.iloc[2]))
        self.assertTrue(pd.isna(result.iloc[3]))

    def test_validate_dataframe(self):
        """Test penghapusan nilai null."""
        df = pd.DataFrame({
            "A": [1, None],
            "B": [2, 3]
        })

        cleaned = validate_dataframe(df)

        self.assertEqual(len(cleaned), 1)

    def test_enforce_types(self):
        """Test konversi tipe data."""
        df = pd.DataFrame([{
            "Price": 20000,
            "Rating": 4.5,
            "Colors": 2,
            "Size": " M ",
            "Gender": " Male "
        }])

        result = enforce_types(df)

        self.assertIsInstance(result["Price"].iloc[0], (int, np.integer))
        self.assertIsInstance(result["Rating"].iloc[0], float)
        self.assertIsInstance(result["Colors"].iloc[0], (int, np.integer))
        self.assertIsInstance(result["Size"].iloc[0], str)
        self.assertIsInstance(result["Gender"].iloc[0], str)

    def test_full_transformation(self):
        """Test pipeline transform secara keseluruhan."""
        result = transform_data(self.sample_df)

        # Harus tersisa 1 data valid unik
        self.assertEqual(len(result), 1)

        # Validasi isi
        self.assertEqual(result["Title"].iloc[0], "Coat X")
        self.assertEqual(result["Price"].iloc[0], 320000)  # 20 * 16000


if __name__ == "__main__":
    unittest.main()