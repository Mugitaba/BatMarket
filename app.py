from flask import Flask, request, jsonify, render_template
from search_service import SearchService
from optimal_cart_calculation import get_optimal_cart
import image_scraper
import os
import json
from pathlib import Path
from file_extractor import save_logs

app = Flask(__name__)

search_service = SearchService()


@app.route('/search', methods=['GET'])
def search_value():
    result_list = []
    query = request.args.get('q', '')

    if not query:
        result_list = [{
            'productCode': 'none',
            'lowPrice': 0,
            'highPrice': 0,
            'lowDiscount': 0,
            'highDiscount': 0
        }]
    elif query.isnumeric():
        save_logs(f'Barcode search: {query}')
        result = search_service.search_price_range(query)
        if result != 'code not found':
            result_list = [result]
        else:
            result_list = [{'productCode': 'not found', 'lowPrice': 0, 'highPrice': 0, 'lowDiscount': 0, 'highDiscount': 0}]
    else:
        list_of_codes = search_service.search_by_name(query)
        for b_code in list_of_codes:
            result = search_service.search_price_range(b_code)
            if result != 'code not found':
                result_list.append(result)

    return jsonify(result_list)


@app.route('/name-search', methods=['GET'])
def search_product_names():
    query = request.args.get('q', '')
    result_dict = search_service.return_list_of_products_by_name(query)
    return jsonify(result_dict)


@app.route('/backend-stuff', methods=['GET'])
def show_backend():
    return render_template('configurations.html')


@app.route('/backend-stuff/run-pull', methods=['GET'])
def scrape_full_data():
    try:
        from wolt import get_wolt_prices as wolt_get_prices
        from victory import get_victory_files as victory_get_prices
        from shufersal import get_perm_prices as shufersal_get_prices
        from carfur import get_perm_prices as carfur_get_prices

        wolt_get_prices('יד אליהו')
        victory_get_prices()
        shufersal_get_prices()
        carfur_get_prices()
        # Rebuild index after scraping
        search_service.data_index.build_index()
    except Exception as e:
        return jsonify({'status': f'error: {e}'})
    return jsonify({'status': 'done'})


@app.route('/shopping-list', methods=['GET'])
def show_shopping_list():
    return render_template('list-prices.html')


@app.route('/shopping-list/get-prices', methods=['POST'])
def get_shopping_list_prices():
    price_list = []
    shopping_list = request.get_json()
    for item in shopping_list:
        result = search_service.search_by_code(item['barCode'], item['qty'])
        if result != 'code not found':
            price_list.append(result)
    return jsonify(price_list) if price_list else jsonify([])


@app.route('/optimal-cart', methods=['GET'])
def render_optimal_cart():
    return render_template('optimal-cart.html')


@app.route('/optimal-cart/find-optimal-carts', methods=['POST'])
def get_optimal_carts():
    price_list = []
    shopping_list = request.get_json()
    for item in shopping_list:
        result = search_service.search_by_code(item['barCode'], item['qty'])
        if result != 'code not found':
            price_list.append({
                'code': item['barCode'],
                'qty': item['qty']
            })
    optimal_cart = get_optimal_cart(price_list, search_service.search_by_code)
    return jsonify(optimal_cart) if optimal_cart else jsonify({})


@app.route('/')
def present_site():
    return render_template('search-prices.html')


@app.route('/get-image', methods=['GET'])
def get_image():
    code = request.args.get('q', '')
    potential_img_file = Path('static/product_images') / code[-2:] / f'product_image_{code}.json'

    if potential_img_file.exists():
        try:
            with open(potential_img_file, 'r', encoding='utf-8') as image_file:
                saved_dict = json.load(image_file)
                if code in saved_dict:
                    return jsonify({'image': saved_dict[code]})
        except (json.JSONDecodeError, KeyError):
            pass

    return jsonify({'image': image_scraper.get_image(code)})


if __name__ == '__main__':
    app.run(debug=True)