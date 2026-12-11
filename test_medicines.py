from database.queries import get_all_medicines

medicines = get_all_medicines()

print("\nPHARMACARE MEDICINES")
print("--------------------")

if medicines:
    for medicine in medicines:
        print(medicine)
else:
    print("No medicines found, or the database query failed.")