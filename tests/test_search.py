import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from search_service import SearchService
from data_index import DataIndex
from optimal_cart_calculation import get_optimal_cart


class TestSearchService(unittest.TestCase):
    def setUp(self):
        self.search_service = SearchService()

    def test_search_by_name(self):
        # Test with a known product name
        results = self.search_service.search_by_name("חלב")
        self.assertIsInstance(results, dict)
        # Check that results contain expected keys if any results found
        if results:
            code = list(results.keys())[0]
            self.assertIn('names', results[code])
            self.assertIn('stores', results[code])

    def test_search_price_range(self):
        # Test price range search
        results = self.search_service.search_price_range("7290004125578")
        self.assertIsInstance(results, (dict, str))
        # Should have productCode key if found
        if isinstance(results, dict):
            self.assertIn('productCode', results)
            self.assertIn('lowPrice', results)
            self.assertIn('highPrice', results)

    def test_get_optimal_cart(self):
        # Test optimal cart calculation
        test_items = [
            {'code': '7290110324926', 'qty': 1}
        ]
        result = get_optimal_cart(test_items, self.search_service.search_by_code)
        self.assertIsInstance(result, list)
        # Should return list of tuples (store_name, cart_dict)
        if result:
            store_name, cart_dict = result[0]
            self.assertIsInstance(store_name, str)
            self.assertIsInstance(cart_dict, dict)
            self.assertIn('totalPrice', cart_dict)


if __name__ == '__main__':
    unittest.main()