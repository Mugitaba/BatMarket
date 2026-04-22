# import os.path
# import victory
# import carfur
# import shufersal
# import wolt
# import all_supers
#
#
# def count_items_per_store():
#     for store in all_supers.all_supers_list:
#         super_name = store.name
#         total_items = 0
#         for i in range(99):
#             index_num = '0' + str(i) if i < 10 else str(i)
#             file_name = f'data_files/{super_name}/unified_item_list_{index_num}.csv'
#             if os.path.exists(file_name):
#                 with open(file_name, 'r') as file_with_items:
#                     total_items += len(file_with_items.read().split('\n'))
#         print(super_name, total_items)
#
#
# def run_scrapes_for_all():
#     carfur.get_perm_prices()
#     victory.full_scrape()
#     shufersal.get_perm_prices()
#     wolt.get_wolt_prices()
#
# # run_scrapes_for_all()
# count_items_per_store()

# from wolt import get_wolt_prices as wolt_get_prices
# from victory import get_victory_files as victory_get_prices
# from shufersal import get_perm_prices as shufersal_get_prices
# from carfur import get_perm_prices as carfur_get_prices
#
# wolt_get_prices('יד אליהו')
# victory_get_prices()
# shufersal_get_prices()
# carfur_get_prices()


from all_supers import all_supers_list
from save_results import save_logs
from full_database_manipulation import search_by_code

### to remove
# full_list_of_items = [
#     {'code': '7290110324926', 'qty': 40 }, #all supers
#     { 'code': '7290004125578', 'qty': 40 }, #all supers
#     { 'code': '7290004125585', 'qty': 40 }, #all supers
#     { 'code': '7290004130794', 'qty': 40 }, #all supers
#     { 'code': '7290110115203', 'qty': 40 }, #not in shufersal
#     { 'code': '7290106576513', 'qty': 1 }, #not in carfur
#     { 'code': '7290110114855', 'qty': 80 }] #not in wolt
#

# list_of_items = full_list_of_items
#
# ################################
#
#
# def find_cheapest_prices(list_of_items):
#
#     shopping_carts = {}
#     for supermarket in all_supers_list:
#         shopping_carts[supermarket.name] ={
#             'totalPrice': supermarket.delivery_price,
#             'cheapestProducts': [],
#             'allProductsList': {}
#         }
#
#
#     for cart_item_code in list_of_items:
#         barcode, qty = cart_item_code['code'], cart_item_code['qty']
#         prices_dict = search_by_code(barcode, qty)
#         sorted_price = sorted(prices_dict['stores'].items(), key=lambda x:x[1])
#         min_price = sorted_price[0][1]
#         for supermarket in prices_dict['stores'].keys():
#             price = prices_dict['stores'][supermarket]
#             shopping_carts[supermarket]['allProductsList'][barcode] = {
#                         'productName': prices_dict['productName'],
#                         'productPrice': price,
#                         'productQty': qty,
#                     }
#             shopping_carts[supermarket]['totalPrice'] += price
#
#
#             if price == min_price:
#                 shopping_carts[supermarket]['cheapestProducts'].append(barcode)
#
#     return shopping_carts
#
#
# def rank_stores(list_of_items):
#     shopping_carts = find_cheapest_prices(list_of_items)
#
#     sorted_shopping_carts = sorted(shopping_carts.items(),key=lambda item:item[1]['totalPrice'], reverse=True)
#     clean_sorted_shipping_carts = []
#
#     for cart in sorted_shopping_carts:
#         if not cart[1]['cheapestProducts']:
#             save_logs(f'removing cart {cart[0]} since it has no cheapest items')
#         else:
#             clean_sorted_shipping_carts.append(cart)
#             save_logs(f'cheap products for {cart[0]}:')
#             for item in cart[1]['cheapestProducts']:
#                 save_logs(f'{item}: {cart[1]['allProductsList'][item]}')
#
#     return clean_sorted_shipping_carts
#
# def get_optimal_cart(list_of_items):
#     sorted_shopping_carts = rank_stores(list_of_items)
#     unchecked_carts = [x[0] for x in sorted_shopping_carts]
#
#     while unchecked_carts:
#         save_logs(f'trying to dispose of {sorted_shopping_carts[0][0]}')
#         current_cart = sorted_shopping_carts.pop(0)
#         unchecked_carts.remove(current_cart[0])
#         current_cart_content = current_cart[1]
#         unique_items = []
#         cart_gap = 0
#
#         for cart in sorted_shopping_carts:
#             save_logs(f'checking {cart} as an alternative')
#             alt_cart = cart[1]
#             alt_products = [x for x in alt_cart['allProductsList'].keys()]
#             for product in current_cart_content['cheapestProducts']:
#                 if product in alt_products:
#                     gap = alt_cart['allProductsList'][product]['productPrice'] - current_cart_content['allProductsList'][product]['productPrice']
#                     cart_gap += gap
#                     if product in unique_items:
#                         unique_items.remove(product)
#                     save_logs(f'found product: {product}. Gap: {gap}')
#                 else:
#                     unique_items.append(product)
#                     save_logs(f'did not find product {product}')
#         save_logs(f'this cart is cheaper by {cart_gap}')
#         save_logs(f'this cart has the following unique items {unique_items}')
#         if cart_gap > 30 or unique_items:
#             sorted_shopping_carts.append(current_cart)
#         else:
#             save_logs(f'removed {current_cart} since the gap ({cart_gap}) did not exceed delivery cost')
#             save_logs(f'current status of carts: {sorted_shopping_carts}')
#
#         if len(sorted_shopping_carts) == 1:
#             save_logs(f'only one cart left. This one is the cheapest option')
#             unchecked_carts = None
#
#     return sorted_shopping_carts
#
# '''
# shopping_carts = {
#     'wolt': {
#         'totalPrice': 30.0,
#         'cheapestProducts': ['12345', '12345', '134512'],
#         'allProductList': [
#             {
#                 'productCode': '12345',
#                 'productName': 'some name',
#                 'productPrice': 29.99,
#                 'productQty': 4
#             },
#             {
#                 'productCode': '12345',
#                 'productName': 'some name',
#                 'productPrice': 29.99,
#                 'productQty': 4
#             }
#         ]
#     }
#     'carfur': {...}
#     'shufersal': {...}
#     'victory': {...}
# }
#

#
# import os.path
# import requests
# from file_extractor import check_or_make_dir_or_file
# import json
# from save_results import save_logs
# from bs4 import BeautifulSoup as bs
#
# url = 'https://chp.co.il/%D7%AA%D7%9C%20%D7%90%D7%91%D7%99%D7%91/0/0'
#
# def scrape_image_from_external_source(barcode):
#     correct_image = False
#
#     save_logs(f'downloading image for {barcode}')
#     image_page = requests.get(f'{url}/{barcode}/0')
#
#     if not image_page.ok:
#         save_logs(f'error from image site: {image_page.text}')
#         return None
#
#     image_page_soup = bs(image_page.text, 'html.parser')
#
#     item_description = image_page_soup.find('meta', attrs={'name':'description'})
#     clean_barcode = item_description.get('content').replace('השוואת מחירים בסופר של ', '')
#     if barcode == clean_barcode:
#         save_logs('confirmed image found')
#         correct_image = image_page_soup.find('img', attrs={'data-uri': True}).get('data-uri')
#
#     if correct_image and correct_image.startswith('data:image/png;base64'):
#         new_line = '<img data-uri='
#         return new_line
#     else:
#         return False
#
# def get_image(barcode):
#     file_name = f'product_image_{barcode}.json'
#     folder_name = f'static/product_images/{barcode[-2:]:}/'
#     full_path_name = folder_name + file_name
#
#     check_or_make_dir_or_file(folder_name, 'dir')
#     check_or_make_dir_or_file(full_path_name, 'file')
#
#
#     with open(full_path_name, 'r+', encoding='utf-8') as img_source:
#         if os.path.getsize(full_path_name) > 0:
#             img_dict = json.load(img_source)
#             if barcode in img_dict.keys():
#                 return img_dict[barcode]
#         else:
#             img_dict = {}
#
#         new_line = scrape_image_from_external_source(barcode)
#
#         if new_line:
#             img_dict[barcode] = new_line
#             img_source.seek(0)
#             img_source.write(json.dumps(img_dict))
#             return new_line
#
#     return None

# for item in full_list_of_items:
#     code = item['code']
#     get_image(code)
#
# get_image('7290110324926')

import shufersal

shufersal.get_perm_prices()
