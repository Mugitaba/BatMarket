import os
import json
from pathlib import Path
from file_extractor import save_logs
from data_index import DataIndex


class SearchService:
    def __init__(self):
        self.data_index = DataIndex()
        self._index_data = None

    def _get_index_data(self):
        """Lazy load index data."""
        if self._index_data is None:
            self._index_data = self.data_index.get_index_data()
        return self._index_data

    def search_by_name(self, name):
        """Search products by name with normalized matching."""
        dict_of_matching_codes = {}
        name_parts = name.lower().split()
        option_count = 0

        index_data = self._get_index_data()

        for key, value in index_data.items():
            for product_name in value['names']:
                product_name_lower = product_name.lower()
                is_value = all(part in product_name_lower for part in name_parts)
                if is_value:
                    option_count += 1
                    dict_of_matching_codes[key] = value
                    if option_count > 50:
                        return dict_of_matching_codes

        return dict_of_matching_codes

    def make_list_of_prices_per_code(self, store_file_path, store, search_item_code, prices_dict, number_of_items):
        """Calculate prices for a specific item in a store."""
        try:
            with open(store_file_path, 'r', encoding='utf-8') as price_file:
                list_of_items = price_file.read().split('\n')

                for line in list_of_items:
                    split_line = line.split(',')
                    if len(split_line) < 7:
                        continue

                    if split_line[0] != search_item_code:
                        continue

                    try:
                        normal_price = float(split_line[2])
                    except (ValueError, IndexError):
                        normal_price = None

                    try:
                        discount_price = float(split_line[5])
                    except (ValueError, IndexError):
                        discount_price = None

                    try:
                        min_for_discount = int(split_line[4])
                    except (ValueError, IndexError):
                        min_for_discount = None

                    try:
                        unit_price = float(split_line[6])  # Assuming unit price is in column 6
                    except (ValueError, IndexError):
                        unit_price = None

                    try:
                        item_unit = split_line[7] if len(split_line) > 7 else None
                    except IndexError:
                        item_unit = None

                    if discount_price and min_for_discount:
                        normal_price_item_num = number_of_items % min_for_discount
                        discount_price_item_num = number_of_items - normal_price_item_num
                        price = (normal_price * normal_price_item_num) + (discount_price * discount_price_item_num)
                    else:
                        price = normal_price * number_of_items if normal_price else 0

                    if 'productCode' in prices_dict and prices_dict['productCode'] == search_item_code:
                        prices_dict['stores'][store] = price
                        if item_unit and unit_price:
                            prices_dict['itemUnit'] = item_unit
                            prices_dict['unitPrice'] = unit_price
                        return prices_dict

                    if 'productCode' not in prices_dict or prices_dict['productCode'] != search_item_code:
                        prices_dict = {
                            'productCode': search_item_code,
                            'productName': split_line[1] if len(split_line) > 1 else '',
                            'stores': {store: price}
                        }
                        if item_unit and unit_price:
                            prices_dict['itemUnit'] = item_unit
                            prices_dict['unitPrice'] = unit_price

        except FileNotFoundError:
            save_logs(f"Store file not found: {store_file_path}")

        return prices_dict

    def search_by_code(self, code, number_of_items):
        """Search product prices by barcode."""
        prices_dict = {}

        file_index = code[-2:]
        index_data = self._get_index_data()

        if code not in index_data:
            return 'code not found'

        list_of_stores = index_data[code]['stores']

        for store in list_of_stores:
            save_logs(f'searching {code} in {store}')
            store_file_path = Path('data_files') / store / f'unified_item_list_{file_index}.csv'
            prices_dict = self.make_list_of_prices_per_code(str(store_file_path), store, code, prices_dict, number_of_items)

        return prices_dict

    def search_price_range(self, code):
        """Get price range for a product."""
        normal_price_range = [float('inf'), 0]
        discount_price_range = [float('inf'), 0]
        product_name = None

        file_index = code[-2:]
        index_data = self._get_index_data()

        if code not in index_data:
            return 'code not found'

        list_of_stores = index_data[code]['stores']

        for store in list_of_stores:
            store_file_path = Path('data_files') / store / f'unified_item_list_{file_index}.csv'
            try:
                with open(store_file_path, 'r', encoding='utf-8') as price_file:
                    list_of_prices = price_file.read().split('\n')
                    for line in list_of_prices:
                        split_line = line.split(',')
                        if len(split_line) < 3:
                            continue

                        if split_line[0] != code:
                            continue

                        if not product_name and len(split_line) > 1:
                            product_name = split_line[1]

                        try:
                            normal_price = float(split_line[2])
                            normal_price_range[0] = min(normal_price_range[0], normal_price)
                            normal_price_range[1] = max(normal_price_range[1], normal_price)
                        except (ValueError, IndexError):
                            pass

                        try:
                            if len(split_line) > 5 and split_line[5] not in ('n/a', 'NaN', ''):
                                discount_price = float(split_line[5])
                                discount_price_range[0] = min(discount_price_range[0], discount_price)
                                discount_price_range[1] = max(discount_price_range[1], discount_price)
                        except (ValueError, IndexError):
                            pass
            except FileNotFoundError:
                continue

        if normal_price_range[0] > 1000:
            normal_price_range = [0, normal_price_range[1]]
        if discount_price_range[0] > 1000:
            discount_price_range = [0, discount_price_range[1]]

        return {
            'productCode': code,
            'productName': product_name,
            'lowPrice': normal_price_range[0] if normal_price_range[0] != float('inf') else 0,
            'highPrice': normal_price_range[1],
            'lowDiscount': discount_price_range[0] if discount_price_range[0] != float('inf') else 0,
            'highDiscount': discount_price_range[1]
        }

    def return_list_of_products_by_name(self, name):
        """Return products matching name search."""
        forward_dict = {}
        dict_of_products = self.search_by_name(name)
        for key, value in dict_of_products.items():
            if value['names']:
                forward_dict[value['names'][0]] = key
        return forward_dict