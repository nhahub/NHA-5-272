
from pathlib import Path
import sys

# ==================== Project Setup ====================

# OOB -> source -> supply chain analysis -> project root
project_root = Path(__file__).resolve().parents[2]

source_path = (
    project_root
    / "source"
    / "OOB"
)

if str(source_path) not in sys.path:
    sys.path.insert(0, str(source_path))

from database_connection import DatabaseConnection


# ==================== Tables Class ====================

class Tables:

    def __init__(self):
        self.db = DatabaseConnection()

        self.orders = self.db.orders
        self.order_lines = self.db.order_lines
        self.invoices = self.db.invoices
        self.invoice_lines = self.db.invoice_lines

        self.purchase_orders = self.db.purchase_orders
        self.purchase_order_lines = self.db.purchase_order_lines
        self.supplier_transactions = self.db.supplier_transactions

        self.customer_transactions = self.db.customer_transactions
        self.customers = self.db.customers
        self.customer_categories = self.db.customer_categories
        self.buying_groups = self.db.buying_groups

        self.stock_items = self.db.stock_items
        self.stock_item_holdings = self.db.stock_item_holdings
        self.stock_item_transactions = self.db.stock_item_transactions
        self.stock_item_stock_groups = self.db.stock_item_stock_groups
        self.stock_groups = self.db.stock_groups

        self.package_types = self.db.package_types
        self.colors = self.db.colors
        self.special_deals = self.db.special_deals

        self.suppliers = self.db.suppliers
        self.supplier_categories = self.db.supplier_categories

        self.people = self.db.people
        self.delivery_methods = self.db.delivery_methods
        self.payment_methods = self.db.payment_methods
        self.transaction_types = self.db.transaction_types

        self.cities = self.db.cities
        self.state_provinces = self.db.state_provinces
        self.countries = self.db.countries

        self.system_parameters = self.db.system_parameters
        self.cold_room_temperatures = self.db.cold_room_temperatures
        self.vehicle_temperatures = self.db.vehicle_temperatures
