import unittest
from unittest.mock import patch, Mock
from bs4 import BeautifulSoup

from utils.extract import parse_product, extract_data


class TestScraper(unittest.TestCase):

    def test_parse_product_valid(self):
        html = '''
        <div class="collection-card">
            <div class="product-details">
                <h3 class="product-title">Cool Jacket</h3>
                <div class="price-container"><span class="price">$59.99</span></div>
                <p>Rating: ⭐ 4.5 / 5</p>
                <p>5 Colors</p>
                <p>Size: M</p>
                <p>Gender: Unisex</p>
            </div>
        </div>
        '''

        soup = BeautifulSoup(html, 'html.parser')
        card = soup.select_one('.collection-card')

        result = parse_product(card)

        self.assertIsNotNone(result)
        self.assertEqual(result['Title'], 'Cool Jacket')
        self.assertEqual(result['Price'], '$59.99')
        self.assertEqual(result['Rating'], '⭐ 4.5')
        self.assertEqual(result['Colors'], '5')
        self.assertEqual(result['Size'], 'M')
        self.assertEqual(result['Gender'], 'Unisex')


    def test_parse_product_invalid_rating(self):
        html = '''
        <div class="collection-card">
            <div class="product-details">
                <h3 class="product-title">Invalid Product</h3>
                <div class="price-container"><span class="price">$29.99</span></div>
                <p>Rating: ⭐ Invalid Rating / 5</p>
                <p>2 Colors</p>
                <p>Size: S</p>
                <p>Gender: Women</p>
            </div>
        </div>
        '''

        soup = BeautifulSoup(html, 'html.parser')
        card = soup.select_one('.collection-card')

        result = parse_product(card)

        self.assertIsNotNone(result)
        self.assertEqual(result['Rating'], '⭐ Invalid Rating')


    @patch('utils.extract.requests.get')
    def test_extract_data_with_mock(self, mock_get):

        mock_html = '''
        <html>
            <body>
                <div class="collection-card">
                    <div class="product-details">
                        <h3 class="product-title">Test Shirt</h3>
                        <div class="price-container"><span class="price">$19.99</span></div>
                        <p>Rating: ⭐ 3.5 / 5</p>
                        <p>2 Colors</p>
                        <p>Size: S</p>
                        <p>Gender: Male</p>
                    </div>
                </div>
            </body>
        </html>
        '''

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_html
        mock_get.return_value = mock_response

        df = extract_data()

        # karena loop 50 page → minimal harus 1 data per page logic kamu
        self.assertEqual(len(df), 50)

        self.assertIn('Title', df.columns)
        self.assertIn('Price', df.columns)
        self.assertIn('Rating', df.columns)


if __name__ == '__main__':
    unittest.main()