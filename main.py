import sys

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, 
    QLineEdit, QDialog, QFormLayout, QComboBox,
    QDoubleSpinBox, QSpinBox, QDateEdit,
    QMessageBox
)

from PyQt6.QtCore import Qt, QDate
from database.queries import (
    get_categories,
    get_suppliers,
    add_medicine,
    update_medicine,
    get_medicine_by_id,
    delete_medicine
)
from PyQt6.QtGui import QColor
from datetime import date


class StatCard(QFrame):
    def __init__(self, title, value, subtitle):
        super().__init__()

        self.setObjectName("statCard")

        layout = QVBoxLayout(self)

        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")

        value_label = QLabel(value)
        value_label.setObjectName("cardValue")

        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("cardSubtitle")

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(subtitle_label)



class Dashboard(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Dashboard")
        heading.setObjectName("pageTitle")
        description = QLabel("Here's an overview of your pharmacy operations.")

        layout.addWidget(heading)
        layout.addWidget(description)

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        self.stat_cards = []

        stats = [
            ("Total Medicines", "0", "Registered medicines"),
            ("Stock Units", "0", "Available units"),
            ("Low Stock", "0", "Needs attention"),
            ("Expired", "0", "Requires review"),
        ]

        for title, value, subtitle in stats:
            card = StatCard(title, value, subtitle)
            self.stat_cards.append(card)
            stats_layout.addWidget(card)

        layout.addLayout(stats_layout)

        section_title = QLabel("Recent Medicines")
        section_title.setObjectName("sectionTitle")
        layout.addWidget(section_title)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "Medicine", "Category", "Stock", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        self.load_dashboard_stats()
        self.load_recent_medicines()

    def load_dashboard_stats(self):
        from database.queries import get_dashboard_stats

        values = get_dashboard_stats()
        for card, value in zip(self.stat_cards, values):
            value_label = card.findChild(QLabel, "cardValue")
            if value_label is not None:
                value_label.setText(f"{value:,}")

    def load_recent_medicines(self):
        from database.queries import get_all_medicines

        medicines = get_all_medicines()[:4]
        self.table.setRowCount(len(medicines))

        for row, medicine in enumerate(medicines):
            medicine_name = medicine[1]
            category_id = medicine[2]
            stock = medicine[6]
            reorder_level = medicine[7]

            if stock == 0:
                status = "Out of Stock"
            elif stock <= reorder_level:
                status = "Low Stock"
            else:
                status = "In Stock"

            values = [str(medicine_name), str(category_id), str(stock), status]
            for column, value in enumerate(values):
                self.table.setItem(row, column, QTableWidgetItem(value))


class AddMedicineDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Add New Medicine")
        self.setFixedWidth(450)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Medicine name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter medicine name")
        form.addRow("Medicine Name:", self.name_input)

        # Category
        self.category_combo = QComboBox()

        categories = get_categories()

        for category_id, category_name in categories:
            self.category_combo.addItem(category_name, category_id)

        form.addRow("Category:", self.category_combo)

        # Supplier
        self.supplier_combo = QComboBox()
        self.supplier_combo.addItem("No supplier", None)

        suppliers = get_suppliers()

        for supplier_id, supplier_name in suppliers:
            self.supplier_combo.addItem(supplier_name, supplier_id)

        form.addRow("Supplier:", self.supplier_combo)

        # Batch number
        self.batch_input = QLineEdit()
        self.batch_input.setPlaceholderText("Enter unique batch number")
        form.addRow("Batch Number:", self.batch_input)

        # Unit price
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 999999999)
        self.price_input.setDecimals(2)
        form.addRow("Unit Price:", self.price_input)

        # Quantity
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, 999999999)
        form.addRow("Quantity in Stock:", self.quantity_input)

        # Reorder level
        self.reorder_input = QSpinBox()
        self.reorder_input.setRange(0, 999999999)
        self.reorder_input.setValue(10)
        form.addRow("Reorder Level:", self.reorder_input)

        # Expiry date
        self.expiry_input = QDateEdit()
        self.expiry_input.setCalendarPopup(True)
        self.expiry_input.setDate(QDate.currentDate())
        self.expiry_input.setDisplayFormat("dd MMM yyyy")
        form.addRow("Expiry Date:", self.expiry_input)

        layout.addLayout(form)

        # Buttons
        self.save_button = QPushButton("Save Medicine")
        self.cancel_button = QPushButton("Cancel")

        self.save_button.clicked.connect(self.save_medicine)
        self.cancel_button.clicked.connect(self.reject)

        layout.addWidget(self.save_button)
        layout.addWidget(self.cancel_button)

    def save_medicine(self):

        name = self.name_input.text().strip()
        batch = self.batch_input.text().strip()

        if not name or not batch:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Medicine name and batch number are required."
            )
            return

        category_id = self.category_combo.currentData()

        if category_id is None:
            QMessageBox.warning(
                self,
                "Missing Category",
                "Please add or select a medicine category first."
            )
            return

        supplier_id = self.supplier_combo.currentData()

        expiry_date = self.expiry_input.date().toString("yyyy-MM-dd")

        success = add_medicine(
            name,
            category_id,
            supplier_id,
            batch,
            self.price_input.value(),
            self.quantity_input.value(),
            self.reorder_input.value(),
            expiry_date
        )

        if success:
            QMessageBox.information(
                self,
                "Success",
                "Medicine added successfully!"
            )
            self.accept()

        else:
            QMessageBox.warning(
                self,
                "Error",
                "Could not add medicine. Check the batch number and database."
            )
class UpdateMedicineDialog(AddMedicineDialog):
    def __init__(self, medicine, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Update Medicine")

        # Store the medicine ID
        self.medicine_id = medicine[0]

        # Fill the existing medicine details
        self.name_input.setText(str(medicine[1]))

        category_index = self.category_combo.findData(medicine[2])
        if category_index >= 0:
            self.category_combo.setCurrentIndex(category_index)

        supplier_index = self.supplier_combo.findData(medicine[3])
        if supplier_index >= 0:
            self.supplier_combo.setCurrentIndex(supplier_index)

        self.batch_input.setText(str(medicine[4]))
        self.price_input.setValue(float(medicine[5]))
        self.quantity_input.setValue(int(medicine[6]))
        self.reorder_input.setValue(int(medicine[7]))

        if medicine[8]:
            self.expiry_input.setDate(
                QDate(medicine[8].year,
                      medicine[8].month,
                      medicine[8].day)
            )

        self.save_button.setText("Update Medicine")

        # Replace the Add Medicine save action
        try:
            self.save_button.clicked.disconnect()
        except TypeError:
            pass

        self.save_button.clicked.connect(self.update_record)

    def update_record(self):

        name = self.name_input.text().strip()
        batch = self.batch_input.text().strip()

        if not name or not batch:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Medicine name and batch number are required."
            )
            return

        category_id = self.category_combo.currentData()

        if category_id is None:
            QMessageBox.warning(
                self,
                "Missing Category",
                "Please select a category."
            )
            return

        success = update_medicine(
            self.medicine_id,
            name,
            category_id,
            self.supplier_combo.currentData(),
            batch,
            self.price_input.value(),
            self.quantity_input.value(),
            self.reorder_input.value(),
            self.expiry_input.date().toString("yyyy-MM-dd")
        )

        if success:
            QMessageBox.information(
                self,
                "Success",
                "Medicine updated successfully!"
            )
            self.accept()

        else:
            QMessageBox.warning(
                self,
                "Update Failed",
                "Could not update medicine. Check the batch number and database."
            )
class MedicinesPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # Page heading
        heading = QLabel("Medicines")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Manage and monitor your pharmacy medicines."
        )

        layout.addWidget(heading)
        layout.addWidget(description)

# Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(
    "Search by medicine name or batch number..."
)
        self.search_box.setMinimumHeight(40)

        self.search_box.textChanged.connect(
        self.search_medicines
)

        layout.addWidget(self.search_box)
        self.add_button = QPushButton("+ Add Medicine")
        self.add_button.setMinimumHeight(40)
        self.add_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_button.clicked.connect(
        self.open_add_medicine_dialog
)

        layout.addWidget(self.add_button)

        self.update_button = QPushButton("Update Medicine")
        self.update_button.setMinimumHeight(40)
        self.update_button.setCursor(Qt.CursorShape.PointingHandCursor)

        layout.addWidget(self.update_button) 
        self.update_button.clicked.connect(
        self.open_update_medicine_dialog
        )
        self.delete_button = QPushButton("Delete Medicine")
        self.delete_button.setMinimumHeight(40)
        self.delete_button.setCursor(Qt.CursorShape.PointingHandCursor)

        layout.addWidget(self.delete_button)

        self.delete_button.clicked.connect(
        self.open_delete_medicine_dialog
)
      

# Medicines table
        self.table = QTableWidget()
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "Medicine",
            "Batch Number",
            "Unit Price",
            "Stock",
            "Expiry Date",
            "Stock Status",
            "Expiry Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        # Load medicines from PostgreSQL
        self.load_medicines()

    def load_medicines(self):
        from database.queries import get_all_medicines

        medicines = get_all_medicines()

        self.table.setRowCount(len(medicines))

        for row, medicine in enumerate(medicines):

            stock_quantity = medicine[6]
            reorder_level = medicine[7]

            if stock_quantity <= reorder_level:
                stock_status = "Low Stock"
            else:
                stock_status = "In Stock"

            expiry_date = medicine[8]
            today = date.today()

            days_remaining = (expiry_date - today).days

            if days_remaining < 0:
                expiry_status = "Expired"
            elif days_remaining <= 30:
                expiry_status = "Expiring Soon"
            else:
                expiry_status = "Valid"

            display_values = [
                medicine[1],
                medicine[4],
                medicine[5],
                medicine[6],
                medicine[8],
                stock_status,
                expiry_status
            ]

            for column, value in enumerate(display_values):

                item = QTableWidgetItem(str(value))

                if column == 0:
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        medicine[0]
                    )

                self.table.setItem(row, column, item)

                if column == 5:

                   if value == "Low Stock":
                       item.setForeground(QColor("#E74C3C"))
                   else:
                       item.setForeground(QColor("#27AE60"))

                if column == 6:

                   if value == "Expired":
                       item.setForeground(QColor("#E74C3C"))

                   elif value == "Expiring Soon":
                       item.setForeground(QColor("#E67E22"))

                   else:
                       item.setForeground(QColor("#27AE60"))
    def search_medicines(self, search_text):
        from database.queries import search_medicines

        medicines = search_medicines(search_text)
        self.table.setRowCount(len(medicines))
        today = date.today()

        for row, medicine in enumerate(medicines):
            stock_quantity = medicine[6]
            reorder_level = medicine[7]
            expiry_date = medicine[8]

            if stock_quantity == 0:
                stock_status = "Out of Stock"
            elif stock_quantity <= reorder_level:
                stock_status = "Low Stock"
            else:
                stock_status = "In Stock"

            if expiry_date < today:
                expiry_status = "Expired"
            elif (expiry_date - today).days <= 30:
                expiry_status = "Expiring Soon"
            else:
                expiry_status = "Valid"

            display_values = [
                medicine[1], medicine[4], medicine[5], medicine[6],
                medicine[8], stock_status, expiry_status
            ]

            for column, value in enumerate(display_values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, medicine[0])
                if column == 5:
                    if value in ("Low Stock", "Out of Stock"):
                        item.setForeground(QColor("#E74C3C"))
                    else:
                        item.setForeground(QColor("#27AE60"))
                elif column == 6:
                    if value == "Expired":
                        item.setForeground(QColor("#E74C3C"))
                    elif value == "Expiring Soon":
                        item.setForeground(QColor("#E67E22"))
                    else:
                        item.setForeground(QColor("#27AE60"))
                self.table.setItem(row, column, item)

    def open_add_medicine_dialog(self):

        dialog = AddMedicineDialog(self)

        if dialog.exec():
            self.search_box.clear()
            self.load_medicines()
    def open_update_medicine_dialog(self):

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Medicine Selected",
                "Please select a medicine from the table first."
            )
            return

        medicine_id = self.table.item(
            selected_row, 0
        ).data(Qt.ItemDataRole.UserRole)

        medicine = get_medicine_by_id(medicine_id)

        if medicine is None:
            QMessageBox.warning(
                self,
                "Error",
                "Could not retrieve medicine details."
            )
            return

        dialog = UpdateMedicineDialog(medicine, self)

        if dialog.exec():
            self.search_box.clear()
            self.load_medicines()
    def open_delete_medicine_dialog(self):

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Medicine Selected",
                "Please select a medicine from the table first."
            )
            return

        medicine_id = self.table.item(
            selected_row, 0
        ).data(Qt.ItemDataRole.UserRole)

        confirmation = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this medicine?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:

            success = delete_medicine(medicine_id)

            if success:
                QMessageBox.information(
                    self,
                    "Success",
                    "Medicine deleted successfully!"
                )
                self.load_medicines()

            else:
                QMessageBox.warning(
                    self,
                    "Error",
                    "Could not delete medicine. It may be linked to existing sales or purchases."
                )
class InventoryPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Inventory Monitoring")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Monitor medicine stock levels and expiry dates."
        )

        layout.addWidget(heading)
        layout.addWidget(description)
        self.table = QTableWidget()
        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "Medicine",
            "Batch Number",
            "Stock Quantity",
            "Reorder Level",
            "Expiry Date"
])

        self.table.horizontalHeader().setSectionResizeMode(
    QHeaderView.ResizeMode.Stretch
)

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
)

        layout.addWidget(self.table)
        self.load_inventory()
    def load_inventory(self):

        from database.queries import get_all_medicines

        medicines = get_all_medicines()

        self.table.setRowCount(len(medicines))

        for row, medicine in enumerate(medicines):

            display_values = [
                medicine[1],
                medicine[4],
                medicine[6],
                medicine[7],
                medicine[8]
            ]

            stock_quantity = medicine[6]
            reorder_level = medicine[7]
            expiry_date = medicine[8]
            today = date.today()

            for column, value in enumerate(display_values):

                item = QTableWidgetItem(str(value))

                self.table.setItem(row, column, item)

                # Stock colour
                if column == 2:

                    if stock_quantity <= reorder_level:
                        item.setForeground(QColor("#E74C3C"))
                    else:
                        item.setForeground(QColor("#27AE60"))

                # Expiry colour
                if column == 4:

                    if expiry_date < today:
                        item.setForeground(QColor("#E74C3C"))

                    elif (expiry_date - today).days <= 30:
                        item.setForeground(QColor("#E67E22"))

                    else:
                        item.setForeground(QColor("#27AE60"))

class CategoriesPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # Page heading
        heading = QLabel("Medicine Categories")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Organize and manage your pharmacy medicine categories."
        )

        layout.addWidget(heading)
        layout.addWidget(description)

        # Add Category button
        self.add_button = QPushButton("Add Category")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(
            self.open_add_category_dialog
        )

        layout.addWidget(self.add_button)

        # Delete Category button
        self.delete_button = QPushButton("Delete Category")
        self.delete_button.clicked.connect(
            self.delete_category
        )

        layout.addWidget(self.delete_button)

        # Categories table
        self.table = QTableWidget()
        self.table.setColumnCount(2)

        self.table.setHorizontalHeaderLabels([
            "Category ID",
            "Category Name"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        self.load_categories()

    def load_categories(self):
        from database.queries import get_categories

        categories = get_categories()

        self.table.setRowCount(len(categories))

        for row, category in enumerate(categories):
            display_values = [
                category[0],
                category[1]
            ]

            for column, value in enumerate(display_values):
                item = QTableWidgetItem(
                    "" if value is None else str(value)
                )

                self.table.setItem(row, column, item)

    def delete_category(self):
        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a category to delete."
            )
            return

        category_id = int(
            self.table.item(selected_row, 0).text()
        )

        category_name = self.table.item(
            selected_row, 1
        ).text()

        confirm = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete '{category_name}'?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            from database.queries import delete_category

            if delete_category(category_id):
                QMessageBox.information(
                    self,
                    "Success",
                    "Category deleted successfully."
                )

                self.load_categories()

            else:
                QMessageBox.critical(
                    self,
                    "Error",
                    "Could not delete category. It may be linked to existing medicines."
                )

    def open_add_category_dialog(self):
        dialog = AddCategoryDialog()

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_categories()

class AddCategoryDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Add Category")
        self.setFixedWidth(400)

        layout = QVBoxLayout(self)

        heading = QLabel("Add New Category")
        heading.setObjectName("pageTitle")

        layout.addWidget(heading)
        self.category_name = QLineEdit()
        self.category_name.setPlaceholderText("Enter category name")

        layout.addWidget(self.category_name)
        self.save_button = QPushButton("Save Category")
        self.save_button.setObjectName("primaryButton")

        layout.addWidget(self.save_button)
        self.save_button.clicked.connect(self.save_category)
    def save_category(self):
        category_name = self.category_name.text().strip()

        if not category_name:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter a category name."
            )
            return

        from database.queries import add_category
        success = add_category(category_name)

        if success:
            QMessageBox.information(
                self,
                "Success",
                "Category added successfully!"
            )
            self.accept()
        else:
            QMessageBox.warning(
                self,
                "Category Addition Failed",
                "Could not add the category. Please check the category "
                "name and database connection."
            )

class SuppliersPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Suppliers")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Manage and monitor your pharmacy suppliers."
        )

        layout.addWidget(heading)
        layout.addWidget(description)
        self.add_button = QPushButton("Add Supplier")
        self.add_button.setObjectName("primaryButton")

        layout.addWidget(self.add_button)
        self.add_button.clicked.connect(self.open_add_supplier_dialog)
        self.delete_button = QPushButton("Delete Supplier")
        self.delete_button.setObjectName("deleteButton")
        layout.addWidget(self.delete_button)
        self.delete_button.clicked.connect(self.delete_supplier)

        self.table = QTableWidget()
        self.table.setColumnCount(2)

        self.table.setHorizontalHeaderLabels([
            "Supplier ID",
            "Supplier Name"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)
        self.load_suppliers()
    def load_suppliers(self):

        from database.queries import get_suppliers

        suppliers = get_suppliers()

        self.table.setRowCount(len(suppliers))

        for row, supplier in enumerate(suppliers):

            display_values = [
                supplier[0],
                supplier[1]
            ]

            for column, value in enumerate(display_values):

                item = QTableWidgetItem(str(value))

                self.table.setItem(row, column, item)
    def delete_supplier(self):

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a supplier to delete."
            )
            return

        supplier_id = int(
            self.table.item(selected_row, 0).text()
        )

        confirm = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Are you sure you want to delete this supplier?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:

            from database.queries import delete_supplier

            if delete_supplier(supplier_id):
                QMessageBox.information(
                    self,
                    "Success",
                    "Supplier deleted successfully!"
                )
                self.load_suppliers()

            else:
                QMessageBox.critical(
                    self,
                    "Error",
                    "Could not delete supplier."
                )
    def open_add_supplier_dialog(self):

        dialog = AddSupplierDialog()

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_suppliers()
class AddSupplierDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Add Supplier")
        self.setFixedWidth(400)

        layout = QVBoxLayout(self)

        heading = QLabel("Add New Supplier")
        heading.setObjectName("pageTitle")

        layout.addWidget(heading)
        self.supplier_name = QLineEdit()
        self.supplier_name.setPlaceholderText("Enter supplier name")

        layout.addWidget(self.supplier_name)
        self.save_button = QPushButton("Save Supplier")
        self.save_button.setObjectName("primaryButton")

        layout.addWidget(self.save_button)
        self.save_button.clicked.connect(self.save_supplier)
    def save_supplier(self):

        supplier_name = self.supplier_name.text().strip()

        if not supplier_name:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter a supplier name."
            )
            return

        from database.queries import add_supplier

        success = add_supplier(supplier_name)

        if success:
            QMessageBox.information(
                self,
                "Success",
                "Supplier added successfully!"
            )
            self.accept()

        else:
            QMessageBox.critical(
                self,
                "Error",
                "Could not add supplier."
            )



class CustomersPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Customers")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Manage and monitor your pharmacy customers."
        )

        layout.addWidget(heading)
        layout.addWidget(description)

        # Customer status selector
        self.status_selector = QComboBox()
        self.status_selector.addItems([
            "Active Customers",
            "Inactive Customers"
        ])

        self.status_selector.currentTextChanged.connect(
            self.change_customer_status
        )

        layout.addWidget(self.status_selector)

        # Add customer button
        self.add_button = QPushButton("Add Customer")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(
            self.open_add_customer_dialog
        )
        layout.addWidget(self.add_button)

        # Deactivate customer button
        self.deactivate_button = QPushButton(
            "Deactivate Customer"
        )
        self.deactivate_button.clicked.connect(
            self.deactivate_customer
        )
        layout.addWidget(self.deactivate_button)

        # Reactivate customer button
        self.reactivate_button = QPushButton(
            "Reactivate Customer"
        )
        self.reactivate_button.clicked.connect(
            self.reactivate_customer
        )
        layout.addWidget(self.reactivate_button)

        # Customer table
        self.table = QTableWidget()
        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "Customer ID",
            "Full Name",
            "Phone Number",
            "Email",
            "Address",
            "Gender",
            "Date of Birth",
            "Registration Date"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.horizontalHeader().setStretchLastSection(True)

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        # Load active customers initially
        self.load_customers()

    def change_customer_status(self, status):
        if status == "Active Customers":
            self.load_customers()
        else:
            self.load_inactive_customers()

    def load_customers(self):
        from database.queries import get_customers

        customers = get_customers()

        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "Customer ID",
            "Full Name",
            "Phone Number",
            "Email",
            "Address",
            "Gender",
            "Date of Birth",
            "Registration Date"
        ])

        self.table.setRowCount(len(customers))

        for row, customer in enumerate(customers):
            for column, value in enumerate(customer):
                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem(
                        "" if value is None else str(value)
                    )
                )

        self.update_customer_buttons()

    def load_inactive_customers(self):
        from database.queries import get_inactive_customers

        customers = get_inactive_customers()

        self.table.setColumnCount(2)

        self.table.setHorizontalHeaderLabels([
            "Customer ID",
            "Full Name"
        ])

        self.table.setRowCount(len(customers))

        for row, customer in enumerate(customers):
            for column, value in enumerate(customer):
                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem(
                        "" if value is None else str(value)
                    )
                )

        self.update_customer_buttons()

    def update_customer_buttons(self):
        if self.status_selector.currentText() == "Active Customers":
            self.deactivate_button.setEnabled(True)
            self.reactivate_button.setEnabled(False)
        else:
            self.deactivate_button.setEnabled(False)
            self.reactivate_button.setEnabled(True)

    def deactivate_customer(self):
        if self.status_selector.currentText() != "Active Customers":
            return

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a customer first."
            )
            return

        customer_id = int(
            self.table.item(selected_row, 0).text()
        )

        confirm = QMessageBox.question(
            self,
            "Confirm Deactivation",
            "Are you sure you want to deactivate this customer?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            from database.queries import deactivate_customer

            if deactivate_customer(customer_id):
                QMessageBox.information(
                    self,
                    "Success",
                    "Customer deactivated successfully."
                )

                self.load_customers()

            else:
                QMessageBox.critical(
                    self,
                    "Error",
                    "Could not deactivate customer."
                )

    def reactivate_customer(self):
        if self.status_selector.currentText() != "Inactive Customers":
            return

        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select an inactive customer first."
            )
            return

        customer_id = int(
            self.table.item(selected_row, 0).text()
        )

        confirm = QMessageBox.question(
            self,
            "Confirm Reactivation",
            "Are you sure you want to reactivate this customer?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            from database.queries import activate_customer

            if activate_customer(customer_id):
                QMessageBox.information(
                    self,
                    "Success",
                    "Customer reactivated successfully."
                )

                self.load_inactive_customers()

            else:
                QMessageBox.critical(
                    self,
                    "Error",
                    "Could not reactivate customer."
                )

    def open_add_customer_dialog(self):
        if self.status_selector.currentText() == "Inactive Customers":
            QMessageBox.warning(
                self,
                "Inactive Customers",
                "Switch to Active Customers to add a new customer."
            )
            return

        dialog = AddCustomerDialog()

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_customers()




class AddCustomerDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add Customer")
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        heading = QLabel("Add New Customer")
        heading.setObjectName("pageTitle")
        layout.addWidget(heading)

        form = QFormLayout()
        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Enter full name")
        self.phone_number = QLineEdit()
        self.phone_number.setPlaceholderText("Enter phone number")
        self.email = QLineEdit()
        self.email.setPlaceholderText("Enter email address")
        self.address = QLineEdit()
        self.address.setPlaceholderText("Enter address")
        self.gender = QComboBox()
        self.gender.addItems(["Select gender", "Female", "Male", "Other"])
        self.date_of_birth = QLineEdit()
        self.date_of_birth.setPlaceholderText("YYYY-MM-DD (optional)")

        form.addRow("Full Name *", self.full_name)
        form.addRow("Phone Number", self.phone_number)
        form.addRow("Email", self.email)
        form.addRow("Address", self.address)
        form.addRow("Gender", self.gender)
        form.addRow("Date of Birth", self.date_of_birth)
        layout.addLayout(form)

        self.save_button = QPushButton("Save Customer")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save_customer)
        layout.addWidget(self.save_button)

    def save_customer(self):
        full_name = self.full_name.text().strip()
        if not full_name:
            QMessageBox.warning(self, "Missing Information", "Please enter the customer's full name.")
            return

        gender = self.gender.currentText()
        if gender == "Select gender":
            gender = None

        dob = self.date_of_birth.text().strip() or None
        if dob:
            try:
                date.fromisoformat(dob)
            except ValueError:
                QMessageBox.warning(self, "Invalid Date", "Date of birth must use YYYY-MM-DD format.")
                return

        from database.queries import add_customer
        success = add_customer(
            full_name,
            self.phone_number.text().strip() or None,
            self.email.text().strip() or None,
            self.address.text().strip() or None,
            gender,
            dob
        )
        if success:
            QMessageBox.information(self, "Success", "Customer added successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Could not add customer. Check the terminal for details.")


class EmployeesPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Employees")
        heading.setObjectName("pageTitle")
        description = QLabel("Manage and monitor pharmacy employees.")

        layout.addWidget(heading)
        layout.addWidget(description)

        # Choose which employees to display
        self.status_filter = QComboBox()
        self.status_filter.addItem("Active Employees", "active")
        self.status_filter.addItem("Deactivated Employees", "inactive")
        self.status_filter.currentIndexChanged.connect(self.load_employees)
        layout.addWidget(self.status_filter)

        # Search employees
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by name, phone, email, job title or emergency contact..."
        )
        self.search_input.textChanged.connect(self.load_employees)
        layout.addWidget(self.search_input)

        # Action buttons
        actions = QHBoxLayout()

        self.add_button = QPushButton("Add Employee")
        self.add_button.clicked.connect(self.open_add_employee_dialog)

        self.update_button = QPushButton("Update Selected")
        self.update_button.clicked.connect(self.open_update_employee_dialog)

        self.deactivate_button = QPushButton("Deactivate Selected")
        self.deactivate_button.clicked.connect(self.delete_selected_employee)

        self.activate_button = QPushButton("Activate Selected")
        self.activate_button.clicked.connect(self.activate_selected_employee)

        actions.addWidget(self.add_button)
        actions.addWidget(self.update_button)
        actions.addWidget(self.deactivate_button)
        actions.addWidget(self.activate_button)

        layout.addLayout(actions)

        # Employee table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Employee ID", "Full Name", "Phone Number", "Email",
            "Address", "Job Title", "Hire Date", "Salary",
            "Emergency Contact"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        layout.addWidget(self.table)

        self.load_employees()

    def load_employees(self, *_):
        from database.queries import get_employees, get_inactive_employees

        search_text = self.search_input.text().strip()

        if self.status_filter.currentData() == "active":
            employees = get_employees(search_text)
            self.add_button.setEnabled(True)
            self.update_button.setEnabled(True)
            self.deactivate_button.setEnabled(True)
            self.activate_button.setEnabled(False)
        else:
            employees = get_inactive_employees()
            self.add_button.setEnabled(False)
            self.update_button.setEnabled(False)
            self.deactivate_button.setEnabled(False)
            self.activate_button.setEnabled(True)

            if search_text:
                employees = [
                    employee for employee in employees
                    if search_text.lower() in " ".join(
                        str(value or "") for value in employee
                    ).lower()
                ]

        self.table.setRowCount(len(employees))

        for row, employee in enumerate(employees):
            for column, value in enumerate(employee):
                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem(
                        "" if value is None else str(value)
                    )
                )

    def selected_employee_id(self):
        row = self.table.currentRow()

        if row < 0 or self.table.item(row, 0) is None:
            QMessageBox.warning(
                self, "Select Employee",
                "Please select an employee first."
            )
            return None

        return int(self.table.item(row, 0).text())

    def open_add_employee_dialog(self):
        dialog = AddEmployeeDialog()
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_employees()

    def open_update_employee_dialog(self):
        employee_id = self.selected_employee_id()

        if employee_id is None:
            return

        row = self.table.currentRow()
        employee = tuple(
            self.table.item(row, col).text()
            if self.table.item(row, col) else ""
            for col in range(self.table.columnCount())
        )

        dialog = AddEmployeeDialog(employee=employee)
        dialog.setWindowTitle("Update Employee")

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_employees()

    def delete_selected_employee(self):
        employee_id = self.selected_employee_id()

        if employee_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deactivation",
            "Are you sure you want to deactivate this employee?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        from database.queries import delete_employee

        if delete_employee(employee_id):
            QMessageBox.information(
                self, "Success",
                "Employee deactivated successfully."
            )
            self.load_employees()
        else:
            QMessageBox.warning(
                self, "Error",
                "Could not deactivate employee."
            )

    def activate_selected_employee(self):
        employee_id = self.selected_employee_id()

        if employee_id is None:
            return

        from database.queries import activate_employee

        if activate_employee(employee_id):
            QMessageBox.information(
                self, "Success",
                "Employee activated successfully."
            )
            self.load_employees()
        else:
            QMessageBox.warning(
                self, "Error",
                "Could not activate employee."
            )
class AddEmployeeDialog(QDialog):
    def __init__(self, employee=None):
        super().__init__()
        self.employee_id = int(employee[0]) if employee else None
        self.setWindowTitle("Update Employee" if employee else "Add Employee")
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        heading = QLabel("Update Employee" if employee else "Add New Employee")
        heading.setObjectName("pageTitle")
        layout.addWidget(heading)

        form = QFormLayout()
        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Enter full name")
        self.phone_number = QLineEdit()
        self.phone_number.setPlaceholderText("Enter phone number")
        self.email = QLineEdit()
        self.email.setPlaceholderText("Enter email address")
        self.address = QLineEdit()
        self.address.setPlaceholderText("Enter address")
        self.job_title = QLineEdit()
        self.job_title.setPlaceholderText("Enter job title")
        self.hire_date = QLineEdit()
        self.hire_date.setPlaceholderText("YYYY-MM-DD")
        self.salary = QDoubleSpinBox()
        self.salary.setRange(0, 1000000000)
        self.salary.setDecimals(2)
        self.salary.setPrefix("Le ")
        self.emergency_contact = QLineEdit()
        self.emergency_contact.setPlaceholderText("Enter emergency contact")

        form.addRow("Full Name *", self.full_name)
        form.addRow("Phone Number", self.phone_number)
        form.addRow("Email", self.email)
        form.addRow("Address", self.address)
        form.addRow("Job Title *", self.job_title)
        form.addRow("Hire Date *", self.hire_date)
        form.addRow("Salary", self.salary)
        form.addRow("Emergency Contact", self.emergency_contact)
        layout.addLayout(form)

        if employee:
            self.full_name.setText(employee[1])
            self.phone_number.setText(employee[2])
            self.email.setText(employee[3])
            self.address.setText(employee[4])
            self.job_title.setText(employee[5])
            self.hire_date.setText(employee[6])
            try:
                self.salary.setValue(float(employee[7] or 0))
            except (TypeError, ValueError):
                self.salary.setValue(0)
            self.emergency_contact.setText(employee[8])

        self.save_button = QPushButton("Update Employee" if employee else "Save Employee")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save_employee)
        layout.addWidget(self.save_button)

    def save_employee(self):
        full_name = self.full_name.text().strip()
        job_title = self.job_title.text().strip()
        hire_date = self.hire_date.text().strip()
        if not full_name or not job_title or not hire_date:
            QMessageBox.warning(self, "Missing Information", "Please complete Full Name, Job Title, and Hire Date.")
            return
        try:
            date.fromisoformat(hire_date)
        except ValueError:
            QMessageBox.warning(self, "Invalid Date", "Hire date must use YYYY-MM-DD format.")
            return

        values = (
            full_name,
            self.phone_number.text().strip() or None,
            self.email.text().strip() or None,
            self.address.text().strip() or None,
            job_title,
            hire_date,
            self.salary.value(),
            self.emergency_contact.text().strip() or None
        )
        if self.employee_id is not None:
            from database.queries import update_employee
            success = update_employee(self.employee_id, *values)
            success_message = "Employee updated successfully!"
        else:
            from database.queries import add_employee
            success = add_employee(*values)
            success_message = "Employee added successfully!"

        if success:
            QMessageBox.information(self, "Success", success_message)
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Could not save employee. Check the terminal for details.")


class SalesPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Sales")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Monitor and manage pharmacy sales transactions."
        )

        layout.addWidget(heading)
        layout.addWidget(description)
        self.add_button = QPushButton("Record New Sale")
        self.add_button.setObjectName("primaryButton")
        layout.addWidget(self.add_button)

        self.add_button.clicked.connect(self.open_add_sale_dialog)       

        self.table = QTableWidget()
        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "Sale ID",
            "Customer ID",
            "Employee ID",
            "Sale Date",
            "Payment Method",
            "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        self.load_sales()

    def load_sales(self):
        from database.queries import get_sales

        sales = get_sales()
        self.table.setRowCount(len(sales))

        for row, sale in enumerate(sales):
            for column, value in enumerate(sale):
                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )
    def open_add_sale_dialog(self):
        dialog = AddSaleDialog()

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_sales()

class AddSaleDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Record New Sale")
        self.setFixedWidth(400)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        heading = QLabel("Record New Sale")
        heading.setObjectName("pageTitle")
        layout.addWidget(heading)

        # Customer ID
        self.customer_id = QLineEdit()
        self.customer_id.setPlaceholderText("Enter Customer ID")
        layout.addWidget(self.customer_id)

        # Employee ID
        self.employee_id = QLineEdit()
        self.employee_id.setPlaceholderText("Enter Employee ID")
        layout.addWidget(self.employee_id)

        # Medicine selection
        medicine_label = QLabel("Select Medicine")
        layout.addWidget(medicine_label)

        self.medicine_id = QComboBox()
        self.load_medicines()
        layout.addWidget(self.medicine_id)

        # Quantity
        self.quantity = QLineEdit()
        self.quantity.setPlaceholderText("Enter Quantity")
        layout.addWidget(self.quantity)

        # Payment method
        self.payment_method = QLineEdit()
        self.payment_method.setPlaceholderText("Payment Method")
        layout.addWidget(self.payment_method)

        # Save button
        self.save_button = QPushButton("Complete Sale")
        self.save_button.setObjectName("primaryButton")
        layout.addWidget(self.save_button)

        self.save_button.clicked.connect(self.save_sale)

    def load_medicines(self):
        from database.queries import get_all_medicines

        medicines = get_all_medicines()

        self.medicine_id.clear()

        for medicine in medicines:
            medicine_id = medicine[0]
            medicine_name = medicine[1]

            self.medicine_id.addItem(
                str(medicine_name),
                medicine_id
            )

        if self.medicine_id.count() == 0:
            self.medicine_id.addItem("No active medicines available", None)
            self.save_button.setEnabled(False)

    def save_sale(self):
        try:
            customer_id = int(self.customer_id.text())
            employee_id = int(self.employee_id.text())
            medicine_id = self.medicine_id.currentData()
            quantity = int(self.quantity.text())
            payment_method = self.payment_method.text().strip()

            if medicine_id is None:
                raise ValueError

            if quantity <= 0 or not payment_method:
                raise ValueError

        except ValueError:
            QMessageBox.warning(
                self,
                "Invalid Information",
                "Enter valid customer and employee IDs, "
                "select a medicine, enter a positive quantity "
                "and provide a payment method."
            )
            return

        from database.queries import add_sale

        sale_id = add_sale(
            customer_id,
            employee_id,
            payment_method,
            [(medicine_id, quantity)]
        )

        if sale_id:
            QMessageBox.information(
                self,
                "Success",
                f"Sale #{sale_id} recorded successfully!"
            )
            self.accept()

        else:
            QMessageBox.critical(
                self,
                "Error",
                "Could not record sale. Check the terminal for details."
            )

class PurchasesPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Purchases")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Manage and monitor pharmacy purchases."
        )

        layout.addWidget(heading)
        layout.addWidget(description)

        self.table = QTableWidget()
        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "Purchase ID",
            "Supplier ID",
            "Employee ID",
            "Purchase Date",
            "Invoice Number",
            "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        self.load_purchases()

    def load_purchases(self):
        from database.queries import get_purchases

        purchases = get_purchases()
        self.table.setRowCount(len(purchases))

        for row, purchase in enumerate(purchases):
            for column, value in enumerate(purchase):
                self.table.setItem(
                    row, column,
                    QTableWidgetItem(str(value))
                )
class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        heading = QLabel("Reports & Analytics")
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Overview of pharmacy management activities."
        )

        layout.addWidget(heading)
        layout.addWidget(description)

        from database.queries import get_dashboard_reports

        reports = get_dashboard_reports()

        report_names = [
            "Total Medicines",
            "Total Customers",
            "Total Suppliers",
            "Total Employees",
            "Total Sales"
        ]

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels([
            "Report",
            "Total"
        ])

        self.table.setRowCount(5)

        for row, (name, value) in enumerate(
            zip(report_names, reports)
        ):
            self.table.setItem(
                row, 0, QTableWidgetItem(name)
            )
            self.table.setItem(
                row, 1, QTableWidgetItem(str(value))
            )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("PharmaCare | Pharmacy Management System")
        self.setMinimumSize(1100, 700)

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(15, 25, 15, 20)

        logo = QLabel("✚ PharmaCare")
        logo.setObjectName("logo")

        side_layout.addWidget(logo)

        side_layout.addSpacing(30)

        self.pages = QStackedWidget()

        dashboard = Dashboard()
        self.pages.addWidget(dashboard)

        self.medicines_page = MedicinesPage()
        self.pages.addWidget(self.medicines_page)
        self.inventory_page = InventoryPage()
        self.pages.addWidget(self.inventory_page)
        self.categories_page = CategoriesPage()
        self.pages.addWidget(self.categories_page)
        self.suppliers_page = SuppliersPage()
        self.pages.addWidget(self.suppliers_page)
        self.customers_page = CustomersPage()
        self.pages.addWidget(self.customers_page)
        self.employees_page = EmployeesPage()
        self.pages.addWidget(self.employees_page)
        self.sales_page = SalesPage()
        self.pages.addWidget(self.sales_page)
        self.purchases_page = PurchasesPage()
        self.pages.addWidget(self.purchases_page)
        self.reports_page = ReportsPage()
        self.pages.addWidget(self.reports_page)

        self.nav_buttons = []

        menu = [
            "Dashboard",
            "Medicines",
            "Categories",
            "Suppliers",
            "Customers",
            "Employees",
            "Sales",
            "Purchases",
            "Inventory",
            "Reports",
        ]

        for index, name in enumerate(menu):

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, i=index, n=name:
                self.navigate(i, n)
            )

            side_layout.addWidget(button)
            self.nav_buttons.append(button)

        side_layout.addStretch()

        footer = QLabel("Pharmacy Management\nSystem | Version 1.0")
        footer.setObjectName("footer")

        side_layout.addWidget(footer)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages)

        self.nav_buttons[0].setProperty("active", True)
        self.nav_buttons[0].style().unpolish(self.nav_buttons[0])
        self.nav_buttons[0].style().polish(self.nav_buttons[0])

    def navigate(self, index, name):

        if index == 0:
            # Refresh dashboard values whenever the user returns to it,
            # so medicine deletions and other database changes are reflected.
            dashboard = self.pages.widget(0)
            if dashboard is not None:
                dashboard.load_dashboard_stats()
                dashboard.load_recent_medicines()
            self.pages.setCurrentIndex(0)

        elif index == 1:
            self.pages.setCurrentWidget(self.medicines_page)
        elif index == 2:
            self.pages.setCurrentWidget(self.categories_page)
        elif index == 3:
            self.pages.setCurrentWidget(self.suppliers_page)
        elif index == 4:
            self.pages.setCurrentWidget(self.customers_page)
        elif index == 5:
            self.pages.setCurrentWidget(self.employees_page)
        elif index == 6:
            self.pages.setCurrentWidget(self.sales_page)
        elif index == 7:
            self.pages.setCurrentWidget(self.purchases_page)
        elif index == 9:
            self.pages.setCurrentWidget(self.reports_page)

        elif index == 8:
            self.pages.setCurrentWidget(self.inventory_page)

        else:
            placeholder = QWidget()
            layout = QVBoxLayout(placeholder)

            title = QLabel(name)
            title.setObjectName("pageTitle")

            message = QLabel(
                f"The {name} module will be developed next."
            )

            layout.addWidget(title)
            layout.addWidget(message)
            layout.addStretch()

            while self.pages.count() > 10:
                old = self.pages.widget(10)
                self.pages.removeWidget(old)
                old.deleteLater()

            self.pages.addWidget(placeholder)
            self.pages.setCurrentWidget(placeholder)

        for i, button in enumerate(self.nav_buttons):
            button.setProperty("active", i == index)
            button.style().unpolish(button)
            button.style().polish(button)
# Application styling
STYLESHEET = """
QMainWindow {
    background: #F4F7FB;
}

#sidebar {
    background: #17243B;
}

#logo {
    color: white;
    font-size: 21px;
    font-weight: bold;
}

#navButton {
    color: #C6D1DF;
    background: transparent;
    border: none;
    border-radius: 7px;
    padding: 12px;
    text-align: left;
    font-size: 13px;
}

#navButton:hover {
    background: #2A3B56;
    color: white;
}

#navButton[active="true"] {
    background: #159D91;
    color: white;
    font-weight: bold;
}

#footer {
    color: #AAB8C9;
    font-size: 11px;
}

#pageTitle {
    color: #17243B;
    font-size: 27px;
    font-weight: bold;
}

#sectionTitle {
    color: #17243B;
    font-size: 17px;
    font-weight: bold;
}

#statCard {
    background: white;
    border: 1px solid #E4EAF1;
    border-radius: 10px;
}

#cardTitle {
    color: #718096;
    font-size: 12px;
}

#cardValue {
    color: #17243B;
    font-size: 27px;
    font-weight: bold;
}

#cardSubtitle {
    color: #159D91;
    font-size: 11px;
}

QTableWidget {
    background: white;
    alternate-background-color: #F7F9FC;
    border: 1px solid #E4EAF1;
    border-radius: 8px;
    gridline-color: #EDF0F5;
}

QHeaderView::section {
    background: #EAF0F6;
    color: #17243B;
    padding: 10px;
    border: none;
    font-weight: bold;
}
"""


if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setStyleSheet(STYLESHEET)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())