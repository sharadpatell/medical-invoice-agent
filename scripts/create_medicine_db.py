import pandas as pd
import os

medicines = [
    {"medicine_name": "Paracetamol 500mg", "category": "Painkiller", "quantity": 500, "price": 2.50, "supplier": "MedSupply Co", "supplier_contact": "medsupply@gmail.com"},
    {"medicine_name": "Amoxicillin 250mg", "category": "Antibiotic", "quantity": 200, "price": 15.00, "supplier": "PharmaPlus", "supplier_contact": "pharmaplus@gmail.com"},
    {"medicine_name": "Ibuprofen 400mg", "category": "Painkiller", "quantity": 350, "price": 5.00, "supplier": "MedSupply Co", "supplier_contact": "medsupply@gmail.com"},
    {"medicine_name": "Cetirizine 10mg", "category": "Antihistamine", "quantity": 150, "price": 3.50, "supplier": "HealthFirst", "supplier_contact": "healthfirst@gmail.com"},
    {"medicine_name": "Metformin 500mg", "category": "Diabetes", "quantity": 400, "price": 8.00, "supplier": "DiabaCare", "supplier_contact": "diabacare@gmail.com"},
    {"medicine_name": "Omeprazole 20mg", "category": "Antacid", "quantity": 250, "price": 6.50, "supplier": "PharmaPlus", "supplier_contact": "pharmaplus@gmail.com"},
    {"medicine_name": "Azithromycin 500mg", "category": "Antibiotic", "quantity": 0, "price": 25.00, "supplier": "MedSupply Co", "supplier_contact": "medsupply@gmail.com"},
    {"medicine_name": "Atorvastatin 10mg", "category": "Cholesterol", "quantity": 180, "price": 12.00, "supplier": "HeartCare", "supplier_contact": "heartcare@gmail.com"},
    {"medicine_name": "Pantoprazole 40mg", "category": "Antacid", "quantity": 0, "price": 9.00, "supplier": "HealthFirst", "supplier_contact": "healthfirst@gmail.com"},
    {"medicine_name": "Dolo 650mg", "category": "Painkiller", "quantity": 600, "price": 3.00, "supplier": "MedSupply Co", "supplier_contact": "medsupply@gmail.com"},
    {"medicine_name": "Vitamin D3 1000IU", "category": "Supplement", "quantity": 300, "price": 7.50, "supplier": "VitaLife", "supplier_contact": "vitalife@gmail.com"},
    {"medicine_name": "Zinc Sulphate 20mg", "category": "Supplement", "quantity": 220, "price": 4.00, "supplier": "VitaLife", "supplier_contact": "vitalife@gmail.com"},
    {"medicine_name": "Montelukast 10mg", "category": "Asthma", "quantity": 0, "price": 18.00, "supplier": "BreathEasy", "supplier_contact": "breatheasy@gmail.com"},
    {"medicine_name": "Ciprofloxacin 500mg", "category": "Antibiotic", "quantity": 120, "price": 20.00, "supplier": "PharmaPlus", "supplier_contact": "pharmaplus@gmail.com"},
    {"medicine_name": "Losartan 50mg", "category": "Blood Pressure", "quantity": 200, "price": 11.00, "supplier": "HeartCare", "supplier_contact": "heartcare@gmail.com"},
]

df = pd.DataFrame(medicines)
output_path = "data/documents/medicine_db.xlsx"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
df.to_excel(output_path, index=False)
print(f"Medicine database created at {output_path}")
print(f"Total medicines: {len(df)}")
print(f"Out of stock: {len(df[df['quantity'] == 0])}")