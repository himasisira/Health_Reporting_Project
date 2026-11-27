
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

connection = mysql.connector.connect(**DB_CONFIG)
cursor = connection.cursor(dictionary=True)

try:

    print("Connected to MySQL!")

    # ======================================
    # PREVENT ACCIDENTAL DUPLICATE IMPORTS
    # ======================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM health_reports
        WHERE Remarks LIKE 'SYNTHETIC QUALITY TEST:%'
    """)

    existing = cursor.fetchone()["total"]

    if existing > 0:
        print("Quality test records already exist.")
        print("Import cancelled to prevent duplicate insertion.")
        raise SystemExit

    # ======================================
    # GET VALID HOSPITALS
    # ======================================

    cursor.execute("""
        SELECT Hospital_ID, Hospital_Name, District
        FROM hospitals
    """)

    hospitals = cursor.fetchall()

    if not hospitals:
        raise Exception("No hospitals found.")

    # ======================================
    # GENERATE TEST RECORDS
    # ======================================

    records = []

    def add_record(
        hospital,
        category,
        hospital_id=None,
        hospital_name=None,
        district=None,
        disease="Dengue",
        submitted="Yes",
        report_status="On Time"
    ):

        report_date = date.today() - timedelta(
            days=100 + len(records)
        )

        records.append((
            report_date,
            hospital_id,
            hospital_name,
            district,
            disease,
            25,
            submitted,
            "19:30:00",
            "SYNTHETIC QUALITY TEST: " + category,
            report_status,
            0
        ))

    # --------------------------------------
    # 1. MISSING REQUIRED HOSPITAL NAMES
    # --------------------------------------

    for hospital in hospitals[:5]:

        add_record(
            hospital,
            "Missing Hospital Name",
            hospital["Hospital_ID"],
            None,
            hospital["District"]
        )

    # --------------------------------------
    # 2. MISSING REQUIRED DISTRICTS
    # --------------------------------------

    for hospital in hospitals[5:10]:

        add_record(
            hospital,
            "Missing District",
            hospital["Hospital_ID"],
            hospital["Hospital_Name"],
            None
        )

    # --------------------------------------
    # 3. MISSING REQUIRED DISEASES
    # --------------------------------------

    for hospital in hospitals[10:15]:

        add_record(
            hospital,
            "Missing Disease",
            hospital["Hospital_ID"],
            hospital["Hospital_Name"],
            hospital["District"],
            disease=None
        )

    # --------------------------------------
    # 4. MISSING HOSPITAL IDs
    # --------------------------------------

    for hospital in hospitals[15:20]:

        add_record(
            hospital,
            "Missing Hospital ID",
            None,
            hospital["Hospital_Name"],
            hospital["District"]
        )

    # --------------------------------------
    # 5. INVALID SUBMISSION VALUES
    # --------------------------------------

    for hospital in hospitals[20:25]:

        add_record(
            hospital,
            "Invalid Submission Value",
            hospital["Hospital_ID"],
            hospital["Hospital_Name"],
            hospital["District"],
            submitted="Pending"
        )

    # --------------------------------------
    # 6. SUBMISSION STATUS MISMATCHES
    # --------------------------------------

    for hospital in hospitals[25:30]:

        add_record(
            hospital,
            "Submission Status Mismatch",
            hospital["Hospital_ID"],
            hospital["Hospital_Name"],
            hospital["District"],
            submitted="Yes",
            report_status="Not Submitted"
        )

    # --------------------------------------
    # 7. HOSPITAL NAME MISMATCHES
    # --------------------------------------

    for hospital in hospitals[30:35]:

        add_record(
            hospital,
            "Hospital Name Mismatch",
            hospital["Hospital_ID"],
            "Incorrect Demonstration Hospital",
            hospital["District"]
        )

    # --------------------------------------
    # 8. DISTRICT MISMATCHES
    # --------------------------------------

    for hospital in hospitals[35:40]:

        add_record(
            hospital,
            "District Mismatch",
            hospital["Hospital_ID"],
            hospital["Hospital_Name"],
            "Incorrect Demonstration District"
        )

    # ======================================
    # INSERT INTO DATABASE
    # ======================================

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
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s
        )
    """

    cursor.executemany(query, records)

    inserted = cursor.rowcount

    connection.commit()

    print("\nSUCCESS!")
    print("Quality test records generated:", len(records))
    print("Records inserted:", inserted)

    print("\nTest categories:")
    print("Missing required values")
    print("Missing hospital IDs")
    print("Invalid submission values")
    print("Submission status mismatches")
    print("Hospital name mismatches")
    print("District mismatches")

except SystemExit:
    pass

except Exception as error:

    connection.rollback()

    print("\nIMPORT FAILED!")
    print("Error:", error)

finally:

    cursor.close()
    connection.close()

    print("\nDatabase connection closed.")
