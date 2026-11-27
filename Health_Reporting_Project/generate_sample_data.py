
import csv
import random
import mysql.connector

from datetime import date, timedelta

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sahana@16",
    "database": "health_reporting_db"
}

TOTAL_RECORDS = 1800

random.seed(42)

DISEASES = [
    "Dengue",
    "Malaria",
    "Cholera",
    "Typhoid",
    "Tuberculosis",
    "COVID-19",
    "Diabetes",
    "Hypertension",
    "Diarrhea",
    "Viral Fever"
]

# ==========================================
# CONNECT TO DATABASE
# ==========================================

connection = mysql.connector.connect(**DB_CONFIG)
cursor = connection.cursor(dictionary=True)

print("Connected to MySQL successfully!")

# ==========================================
# GET HOSPITAL DETAILS
# ==========================================

cursor.execute("""
    SELECT Hospital_ID, Hospital_Name, District
    FROM hospitals
""")

hospitals = cursor.fetchall()

if not hospitals:
    raise Exception("No hospitals found.")

print("Hospitals found:", len(hospitals))

# ==========================================
# GENERATE SAMPLE RECORDS
# ==========================================

records = []

start_date = date.today() - timedelta(days=365)

for i in range(TOTAL_RECORDS):

    hospital = random.choice(hospitals)

    report_date = start_date + timedelta(
        days=random.randint(0, 364)
    )

    disease = random.choice(DISEASES)

    record_type = i % 6

    if record_type == 0:
        submitted = "Yes"
        cases = random.randint(5, 150)
        submission_time = "19:30:00"
        delay = 0
        status = "On Time"
        remarks = "Regular synthetic demonstration report"

    elif record_type == 1:
        submitted = "Yes"
        cases = random.randint(10, 200)
        submission_time = "21:15:00"
        delay = 75
        status = "Late"
        remarks = "Late synthetic demonstration report"

    elif record_type == 2:
        submitted = "No"
        cases = None
        submission_time = None
        delay = None
        status = "Not Submitted"
        remarks = "Synthetic missing submission example"

    elif record_type == 3:
        submitted = "Yes"
        cases = None
        submission_time = "19:45:00"
        delay = 0
        status = "On Time"
        remarks = "Synthetic missing cases example"

    elif record_type == 4:
        submitted = "Yes"
        cases = random.randint(5, 100)
        submission_time = None
        delay = None
        status = "On Time"
        remarks = "Synthetic missing time example"

    else:
        submitted = "Yes"
        cases = random.randint(5, 120)
        submission_time = "20:30:00"
        delay = 30
        status = "Late"
        remarks = "Synthetic duplicate demonstration candidate"

    records.append({
        "Report_Date": report_date,
        "Hospital_ID": hospital["Hospital_ID"],
        "Hospital_Name": hospital["Hospital_Name"],
        "District": hospital["District"],
        "Disease": disease,
        "Cases": cases,
        "Submitted": submitted,
        "Submission_Time": submission_time,
        "Remarks": remarks,
        "Report_Status": status,
        "Delay_Minutes": delay
    })

# ==========================================
# SAVE GENERATED RECORDS AS CSV
# ==========================================

csv_file = "generated_health_reports.csv"

with open(csv_file, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=records[0].keys()
    )

    writer.writeheader()
    writer.writerows(records)

print("CSV backup created:", csv_file)

# ==========================================
# INSERT INTO MYSQL
# ==========================================

columns = [
    "Report_Date",
    "Hospital_ID",
    "Hospital_Name",
    "District",
    "Disease",
    "Cases",
    "Submitted",
    "Submission_Time",
    "Remarks",
    "Report_Status",
    "Delay_Minutes"
]

query = """
INSERT INTO health_reports (
    Report_Date,
    Hospital_ID,
    Hospital_Name,
    District,
    Disease,
    Cases,
    Submitted,
    Submission_Time,
    Remarks,
    Report_Status,
    Delay_Minutes
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

values = [
    tuple(record[column] for column in columns)
    for record in records
]

try:

    cursor.executemany(query, values)

    inserted = cursor.rowcount

    connection.commit()

    print("\nSUCCESS!")
    print("Generated records:", TOTAL_RECORDS)
    print("Inserted records:", inserted)

except Exception as error:

    connection.rollback()

    print("\nIMPORT FAILED!")
    print("Error:", error)

finally:

    cursor.close()
    connection.close()

print("\nDatabase connection closed.")
