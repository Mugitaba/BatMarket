# BatMarket

A web application for comparing grocery prices across Israeli supermarkets (Shufersal, Carrefour, Victory, Wolt).

## Features

- Search products by name or barcode
- Compare prices across multiple stores
- Find optimal shopping cart combinations
- Product image scraping and caching

## Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd BatMarket
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python app.py
   ```

5. Open your browser to `http://localhost:5000`

## Architecture

- `app.py`: Flask web application routes
- `search_service.py`: Product search and price comparison logic
- `data_index.py`: CSV/JSON index building for fast searches
- `static/`: Frontend assets (CSS, JS, images)
- `templates/`: Jinja2 HTML templates
- `data_files/`: Scraped price data (generated)

## Data Sources

The application scrapes price data from:
- Shufersal
- Carrefour
- Victory
- Wolt Market

Data is stored in CSV format and indexed for fast searching.

## Development

- Run tests: `python -m pytest`
- Lint code: `flake8`
- Format code: `black`

## License

© Omer Cohen Gil 2025