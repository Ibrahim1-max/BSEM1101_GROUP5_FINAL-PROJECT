
from abc import ABC, abstractmethod
from datetime import datetime


# ==========================================
# 1. ABSTRACTION
# 2. ENCAPSULATION
# ==========================================

class PharmacyPerson(ABC):

    def __init__(self, name, phone):
        self.__name = name
        self.__phone = phone

    # Getter using @property
    @property
    def name(self):
        return self.__name

    # Setter using @property
    @name.setter
    def name(self, value):
        if not value.strip():
            raise ValueError("Name cannot be empty.")
        self.__name = value

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        self.__phone = value

    # Abstract methods
    @abstractmethod
    def get_role(self):
        pass

    @abstractmethod
    def display_details(self):
        pass


# ==========================================
# 3. HIERARCHICAL INHERITANCE
# 4. METHOD OVERRIDING
# ==========================================

class PharmacyEmployee(PharmacyPerson):

    def __init__(self, name, phone, position):
        super().__init__(name, phone)
        self.position = position

    def get_role(self):
        return "Employee"

    def display_details(self):
        return (
            f"Employee: {self.name}, "
            f"Phone: {self.phone}, "
            f"Position: {self.position}"
        )


class PharmacyCustomer(PharmacyPerson):

    def __init__(self, name, phone, customer_id):
        super().__init__(name, phone)
        self.customer_id = customer_id

    def get_role(self):
        return "Customer"

    def display_details(self):
        return (
            f"Customer: {self.name}, "
            f"Phone: {self.phone}, "
            f"Customer ID: {self.customer_id}"
        )


# ==========================================
# 5. MULTIPLE INHERITANCE
# ==========================================

class AuditMixin:

    def record_activity(self, activity):
        self.last_activity = activity
        self.activity_time = datetime.now()

    def get_activity(self):
        return getattr(self, "last_activity", "No activity recorded")


class PrintableMixin:

    def print_record(self):
        return str(self)


class MedicineRecord(AuditMixin, PrintableMixin):

    def __init__(self, medicine_name, quantity):
        self.medicine_name = medicine_name
        self.quantity = quantity

    def __str__(self):
        return (
            f"Medicine: {self.medicine_name}, "
            f"Quantity: {self.quantity}"
        )


# ==========================================
# 6. CLASS METHODS AND STATIC METHODS
# ==========================================

class PharmacyProduct:

    product_count = 0

    def __init__(self, product_name, price):
        self.product_name = product_name
        self.price = price
        PharmacyProduct.product_count += 1

    # Class method
    @classmethod
    def get_product_count(cls):
        return cls.product_count

    # Another class method: alternative constructor
    @classmethod
    def from_dictionary(cls, data):
        return cls(
            data["product_name"],
            data["price"]
        )

    # Static method
    @staticmethod
    def is_valid_price(price):
        return isinstance(price, (int, float)) and price >= 0


# ==========================================
# 7. POLYMORPHISM
# ==========================================

def display_person_information(person):
    print(person.display_details())


# ==========================================
# 8. TESTING THE OOP FEATURES
# ==========================================

if __name__ == "__main__":

    print("PHARMACARE OOP REQUIREMENTS")
    print("---------------------------")

    # Creating objects
    employee = PharmacyEmployee(
        "John",
        "0771234567",
        "Pharmacist"
    )

    customer = PharmacyCustomer(
        "Mary",
        "0761234567",
        101
    )

    # Polymorphism:
    # Same function works with different object types
    people = [employee, customer]

    for person in people:
        display_person_information(person)

    # Encapsulation and property setter
    employee.name = "John Smith"
    print("Updated name:", employee.name)

    # Multiple inheritance
    medicine = MedicineRecord("Paracetamol", 100)
    medicine.record_activity("Stock checked")

    print(medicine.print_record())
    print("Last activity:", medicine.get_activity())

    # Class method and static method
    product = PharmacyProduct("Vitamin C", 25.50)

    print(
        "Total products:",
        PharmacyProduct.get_product_count()
    )

    print(
        "Valid price:",
        PharmacyProduct.is_valid_price(25.50)
    )

    # Alternative constructor
    product_data = {
        "product_name": "Amoxicillin",
        "price": 40.00
    }

    another_product = PharmacyProduct.from_dictionary(
        product_data
    )

    print("Created product:", another_product.product_name)
