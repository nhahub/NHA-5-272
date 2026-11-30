import pandas as pd

import os


def candidate_engine():
    """No default database; this audit does not authorize database writes."""
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL
    server = os.environ.get("WWI_CANDIDATE_SERVER")
    database = os.environ.get("WWI_CANDIDATE_DATABASE")
    if not server or database != "WWI_Unified_Candidate":
        raise RuntimeError("Isolated WWI_Unified_Candidate database is not configured/approved.")
    url = URL.create("mssql+pyodbc", host=server, database=database,
                     query={"driver": "ODBC Driver 18 for SQL Server",
                            "Trusted_Connection": "yes", "TrustServerCertificate": "yes",
                            "ApplicationIntent": "ReadOnly"})
    return create_engine(url)


# ==================== Database Connection ====================
class DatabaseConnection:

    def __init__(self):
        self.engine = candidate_engine()

    def load(self, sql):
        with self.engine.connect() as conn:
            return pd.read_sql(sql, conn, coerce_float=False)

    # ==================== Application ====================

    @property
    def cities(self):
        # Location is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                CityID,
                CityName,
                StateProvinceID,
                LatestRecordedPopulation,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Cities
        """)

    @property
    def cities_archive(self):
        # Location is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                CityID,
                CityName,
                StateProvinceID,
                LatestRecordedPopulation,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Cities_Archive
        """)

    @property
    def countries(self):
        # Border is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                CountryID,
                CountryName,
                FormalName,
                IsoAlpha3Code,
                IsoNumericCode,
                CountryType,
                LatestRecordedPopulation,
                Continent,
                Region,
                Subregion,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Countries
        """)

    @property
    def countries_archive(self):
        # Border is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                CountryID,
                CountryName,
                FormalName,
                IsoAlpha3Code,
                IsoNumericCode,
                CountryType,
                LatestRecordedPopulation,
                Continent,
                Region,
                Subregion,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Countries_Archive
        """)

    @property
    def delivery_methods(self):
        return self.load("SELECT * FROM bronze.DeliveryMethods")

    @property
    def delivery_methods_archive(self):
        return self.load("SELECT * FROM bronze.DeliveryMethods_Archive")

    @property
    def payment_methods(self):
        return self.load("SELECT * FROM bronze.PaymentMethods")

    @property
    def payment_methods_archive(self):
        return self.load("SELECT * FROM bronze.PaymentMethods_Archive")

    @property
    def people(self):
        return self.load("SELECT * FROM bronze.People")

    @property
    def people_archive(self):
        return self.load("SELECT * FROM bronze.People_Archive")

    @property
    def state_provinces(self):
        # Border is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                StateProvinceID,
                StateProvinceCode,
                StateProvinceName,
                CountryID,
                SalesTerritory,
                LatestRecordedPopulation,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.StateProvinces
        """)

    @property
    def state_provinces_archive(self):
        # Border is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                StateProvinceID,
                StateProvinceCode,
                StateProvinceName,
                CountryID,
                SalesTerritory,
                LatestRecordedPopulation,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.StateProvinces_Archive
        """)

    @property
    def system_parameters(self):
        # DeliveryLocation is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                SystemParameterID,
                DeliveryAddressLine1,
                DeliveryAddressLine2,
                DeliveryCityID,
                DeliveryPostalCode,
                PostalAddressLine1,
                PostalAddressLine2,
                PostalCityID,
                PostalPostalCode,
                ApplicationSettings,
                LastEditedBy,
                LastEditedWhen
            FROM bronze.SystemParameters
        """)

    @property
    def transaction_types(self):
        return self.load("SELECT * FROM bronze.TransactionTypes")

    @property
    def transaction_types_archive(self):
        return self.load("SELECT * FROM bronze.TransactionTypes_Archive")

    # ==================== Purchasing ====================

    @property
    def purchase_order_lines(self):
        return self.load("SELECT * FROM bronze.PurchaseOrderLines")

    @property
    def purchase_orders(self):
        return self.load("SELECT * FROM bronze.PurchaseOrders")

    @property
    def supplier_categories(self):
        return self.load("SELECT * FROM bronze.SupplierCategories")

    @property
    def supplier_categories_archive(self):
        return self.load("SELECT * FROM bronze.SupplierCategories_Archive")

    @property
    def supplier_transactions(self):
        return self.load("SELECT * FROM bronze.SupplierTransactions")

    @property
    def suppliers(self):
        # DeliveryLocation is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                SupplierID,
                SupplierName,
                SupplierCategoryID,
                PrimaryContactPersonID,
                AlternateContactPersonID,
                DeliveryMethodID,
                DeliveryCityID,
                PostalCityID,
                SupplierReference,
                BankAccountName,
                BankAccountBranch,
                BankAccountCode,
                BankAccountNumber,
                BankInternationalCode,
                PaymentDays,
                InternalComments,
                PhoneNumber,
                FaxNumber,
                WebsiteURL,
                DeliveryAddressLine1,
                DeliveryAddressLine2,
                DeliveryPostalCode,
                PostalAddressLine1,
                PostalAddressLine2,
                PostalPostalCode,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Suppliers
        """)

    @property
    def suppliers_archive(self):
        # DeliveryLocation is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                SupplierID,
                SupplierName,
                SupplierCategoryID,
                PrimaryContactPersonID,
                AlternateContactPersonID,
                DeliveryMethodID,
                DeliveryCityID,
                PostalCityID,
                SupplierReference,
                BankAccountName,
                BankAccountBranch,
                BankAccountCode,
                BankAccountNumber,
                BankInternationalCode,
                PaymentDays,
                InternalComments,
                PhoneNumber,
                FaxNumber,
                WebsiteURL,
                DeliveryAddressLine1,
                DeliveryAddressLine2,
                DeliveryPostalCode,
                PostalAddressLine1,
                PostalAddressLine2,
                PostalPostalCode,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Suppliers_Archive
        """)

    # ==================== Sales ====================

    @property
    def buying_groups(self):
        return self.load("SELECT * FROM bronze.BuyingGroups")

    @property
    def buying_groups_archive(self):
        return self.load("SELECT * FROM bronze.BuyingGroups_Archive")

    @property
    def customer_categories(self):
        return self.load("SELECT * FROM bronze.CustomerCategories")

    @property
    def customer_categories_archive(self):
        return self.load("SELECT * FROM bronze.CustomerCategories_Archive")

    @property
    def customer_transactions(self):
        return self.load("SELECT * FROM bronze.CustomerTransactions")

    @property
    def customers(self):
        # DeliveryLocation is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                CustomerID,
                CustomerName,
                BillToCustomerID,
                CustomerCategoryID,
                BuyingGroupID,
                PrimaryContactPersonID,
                AlternateContactPersonID,
                DeliveryMethodID,
                DeliveryCityID,
                PostalCityID,
                CreditLimit,
                AccountOpenedDate,
                StandardDiscountPercentage,
                IsStatementSent,
                IsOnCreditHold,
                PaymentDays,
                PhoneNumber,
                FaxNumber,
                DeliveryRun,
                RunPosition,
                WebsiteURL,
                DeliveryAddressLine1,
                DeliveryAddressLine2,
                DeliveryPostalCode,
                PostalAddressLine1,
                PostalAddressLine2,
                PostalPostalCode,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Customers
        """)

    @property
    def customers_archive(self):
        # DeliveryLocation is geography: ODBC Driver 18 cannot read it
        return self.load("""
            SELECT
                CustomerID,
                CustomerName,
                BillToCustomerID,
                CustomerCategoryID,
                BuyingGroupID,
                PrimaryContactPersonID,
                AlternateContactPersonID,
                DeliveryMethodID,
                DeliveryCityID,
                PostalCityID,
                CreditLimit,
                AccountOpenedDate,
                StandardDiscountPercentage,
                IsStatementSent,
                IsOnCreditHold,
                PaymentDays,
                PhoneNumber,
                FaxNumber,
                DeliveryRun,
                RunPosition,
                WebsiteURL,
                DeliveryAddressLine1,
                DeliveryAddressLine2,
                DeliveryPostalCode,
                PostalAddressLine1,
                PostalAddressLine2,
                PostalPostalCode,
                LastEditedBy,
                ValidFrom,
                ValidTo
            FROM bronze.Customers_Archive
        """)

    @property
    def invoice_lines(self):
        return self.load("SELECT * FROM bronze.InvoiceLines")

    @property
    def invoices(self):
        return self.load("SELECT * FROM bronze.Invoices")

    @property
    def order_lines(self):
        return self.load("SELECT * FROM bronze.OrderLines")

    @property
    def orders(self):
        return self.load("SELECT * FROM bronze.Orders")

    @property
    def special_deals(self):
        return self.load("SELECT * FROM bronze.SpecialDeals")

    # ==================== Warehouse ====================

    @property
    def cold_room_temperatures(self):
        return self.load("SELECT * FROM bronze.ColdRoomTemperatures")

    @property
    def cold_room_temperatures_archive(self):
        return self.load("SELECT * FROM bronze.ColdRoomTemperatures_Archive")

    @property
    def colors(self):
        return self.load("SELECT * FROM bronze.Colors")

    @property
    def colors_archive(self):
        return self.load("SELECT * FROM bronze.Colors_Archive")

    @property
    def package_types(self):
        return self.load("SELECT * FROM bronze.PackageTypes")

    @property
    def package_types_archive(self):
        return self.load("SELECT * FROM bronze.PackageTypes_Archive")

    @property
    def stock_groups(self):
        return self.load("SELECT * FROM bronze.StockGroups")

    @property
    def stock_groups_archive(self):
        return self.load("SELECT * FROM bronze.StockGroups_Archive")

    @property
    def stock_item_holdings(self):
        return self.load("SELECT * FROM bronze.StockItemHoldings")

    @property
    def stock_item_stock_groups(self):
        return self.load("SELECT * FROM bronze.StockItemStockGroups")

    @property
    def stock_item_transactions(self):
        return self.load("SELECT * FROM bronze.StockItemTransactions")

    @property
    def stock_items(self):
        return self.load("SELECT * FROM bronze.StockItems")

    @property
    def stock_items_archive(self):
        return self.load("SELECT * FROM bronze.StockItems_Archive")

    @property
    def vehicle_temperatures(self):
        return self.load("SELECT * FROM bronze.VehicleTemperatures")

    def silver_state(self, table_name):
        from sqlalchemy import inspect, text

        # Row count and stored columns; (None, None) when the table does not exist
        if not inspect(self.engine).has_table(table_name, schema="silver"):
            return None, None

        with self.engine.connect() as conn:
            rows = int(conn.execute(
                text("SELECT COUNT_BIG(*) FROM silver.[" + table_name + "]")
            ).scalar_one())
            columns = [row[0] for row in conn.execute(
                text("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                     "WHERE TABLE_SCHEMA = 'silver' AND TABLE_NAME = :name "
                     "ORDER BY ORDINAL_POSITION"),
                {"name": table_name})]

        return rows, columns

    def save_silver(self, table_name, frame):
        raise RuntimeError(
            "Silver writes are blocked in this integration candidate. "
            "Approve schema, isolated database and validated loading contract first."
        )
