
import streamlit as st
import mysql.connector
import pandas as pd
from mysql.connector import Error

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DATABASE_NAME = "cybersecurity1"
TABLE_NAME = "security_incidents"

st.set_page_config(
    page_title="Cybersecurity Incident Management",
    page_icon="🛡️",
    layout="wide"
)

# --------------------------------------------------
# STREAMLIT SIDEBAR - DATABASE CONNECTION
# --------------------------------------------------

st.sidebar.title("🛡️ Cybersecurity Management")

st.sidebar.subheader("MySQL Connection")

MYSQL_CONFIG = {
    "host": st.sidebar.text_input("Host", "localhost"),
    "user": st.sidebar.text_input("Username", "root"),
    "password": st.sidebar.text_input(
        "Password", type="password"
    ),
    "database": DATABASE_NAME,
    "port": 3306
}

# --------------------------------------------------
# DATABASE CONNECTION FUNCTION
# --------------------------------------------------

def connect_database():
    return mysql.connector.connect(**MYSQL_CONFIG)


# --------------------------------------------------
# CREATE TABLE IF NOT EXISTS
# --------------------------------------------------

def create_table():
    conn = connect_database()
    cursor = conn.cursor()

    query = f"""
    CREATE TABLE IF NOT EXISTS `{TABLE_NAME}` (
        incident_id INT AUTO_INCREMENT PRIMARY KEY,
        incident_type VARCHAR(100) NOT NULL,
        severity VARCHAR(30) NOT NULL,
        affected_system VARCHAR(100) NOT NULL,
        status VARCHAR(30) NOT NULL
    )
    """

    cursor.execute(query)
    conn.commit()

    cursor.close()
    conn.close()


# --------------------------------------------------
# READ ALL INCIDENTS
# --------------------------------------------------

def read_incidents():
    conn = connect_database()
    cursor = conn.cursor()

    query = f"SELECT * FROM `{TABLE_NAME}` ORDER BY incident_id"

    cursor.execute(query)
    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return records


# --------------------------------------------------
# INSERT INCIDENT
# --------------------------------------------------

def insert_incident(incident_type, severity, affected_system, status):
    conn = connect_database()
    cursor = conn.cursor()

    query = f"""
    INSERT INTO `{TABLE_NAME}`
    (incident_type, severity, affected_system, status)
    VALUES (%s, %s, %s, %s)
    """

    try:
        cursor.execute(
            query,
            (incident_type, severity, affected_system, status)
        )

        conn.commit()
        return cursor.lastrowid

    except Error:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# --------------------------------------------------
# UPDATE INCIDENT
# --------------------------------------------------

def update_incident(incident_id, incident_type, severity,
                    affected_system, status):

    conn = connect_database()
    cursor = conn.cursor()

    query = f"""
    UPDATE `{TABLE_NAME}`
    SET incident_type = %s,
        severity = %s,
        affected_system = %s,
        status = %s
    WHERE incident_id = %s
    """

    try:
        cursor.execute(
            query,
            (incident_type, severity, affected_system,
             status, incident_id)
        )

        conn.commit()
        return cursor.rowcount

    except Error:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# --------------------------------------------------
# DELETE INCIDENT
# --------------------------------------------------

def delete_incident(incident_id):
    conn = connect_database()
    cursor = conn.cursor()

    query = f"DELETE FROM `{TABLE_NAME}` WHERE incident_id = %s"

    try:
        cursor.execute(query, (incident_id,))
        conn.commit()
        return cursor.rowcount

    except Error:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# --------------------------------------------------
# DATABASE CONNECTION CHECK
# --------------------------------------------------

try:
    conn = connect_database()
    conn.close()

    create_table()

    st.sidebar.success("MySQL Connected Successfully")

except Error as e:
    st.error(f"MySQL Connection Failed: {e}")
    st.stop()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

st.title("🛡️ Cybersecurity Incident Management System")

st.write(
    "Manage cybersecurity incidents using MySQL "
    "and Python Streamlit."
)

st.divider()

# Navigation menu
menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Create Incident",
        "View / Search Incidents",
        "Update Incident",
        "Delete Incident"
    ]
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if menu == "Dashboard":

    st.header("Incident Dashboard")

    records = read_incidents()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "Incident ID",
                "Incident Type",
                "Severity",
                "Affected System",
                "Status"
            ]
        )

        total = len(df)
        critical = len(df[df["Severity"] == "Critical"])
        open_count = len(df[df["Status"] == "Open"])
        resolved = len(df[df["Status"] == "Resolved"])

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Incidents", total)
        col2.metric("Critical Incidents", critical)
        col3.metric("Open Incidents", open_count)
        col4.metric("Resolved Incidents", resolved)

        st.subheader("All Incident Records")
        st.dataframe(df, use_container_width=True)

    else:
        st.info("No incidents available.")


# --------------------------------------------------
# CREATE INCIDENT
# --------------------------------------------------

elif menu == "Create Incident":

    st.header("➕ Create New Incident")

    with st.form("create_form"):

        incident_type = st.selectbox(
            "Incident Type",
            [
                "Phishing",
                "Malware",
                "SQL Injection",
                "Brute Force",
                "Ransomware",
                "DDoS Attack",
                "Data Breach",
                "Spyware",
                "Password Attack",
                "Insider Threat",
                "Other"
            ]
        )

        severity = st.selectbox(
            "Severity",
            ["Low", "Medium", "High", "Critical"]
        )

        affected_system = st.text_input("Affected System")

        status = st.selectbox(
            "Status",
            ["Open", "Investigating", "Resolved"]
        )

        submit = st.form_submit_button("Add Incident")

        if submit:

            if not affected_system.strip():
                st.warning("Please enter the affected system.")

            else:
                try:
                    new_id = insert_incident(
                        incident_type,
                        severity,
                        affected_system.strip(),
                        status
                    )

                    st.success(
                        f"Incident created successfully! ID: {new_id}"
                    )

                except Error as e:
                    st.error(f"Insert failed: {e}")


# --------------------------------------------------
# READ / SEARCH INCIDENTS
# --------------------------------------------------

elif menu == "View / Search Incidents":

    st.header("📋 View and Search Incidents")

    records = read_incidents()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "Incident ID",
                "Incident Type",
                "Severity",
                "Affected System",
                "Status"
            ]
        )

        search = st.text_input("Search by incident type or system")

        severity_filter = st.selectbox(
            "Filter by Severity",
            ["All", "Low", "Medium", "High", "Critical"]
        )

        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Open", "Investigating", "Resolved"]
        )

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["Incident Type"].str.contains(
                    search, case=False, na=False
                ) |
                filtered["Affected System"].str.contains(
                    search, case=False, na=False
                )
            ]

        if severity_filter != "All":
            filtered = filtered[
                filtered["Severity"] == severity_filter
            ]

        if status_filter != "All":
            filtered = filtered[
                filtered["Status"] == status_filter
            ]

        if not filtered.empty:
            st.dataframe(filtered, use_container_width=True)
        else:
            st.warning("No matching incidents found.")

    else:
        st.info("No incidents found in the database.")


# --------------------------------------------------
# UPDATE INCIDENT
# --------------------------------------------------

elif menu == "Update Incident":

    st.header("✏️ Update Incident")

    records = read_incidents()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "Incident ID",
                "Incident Type",
                "Severity",
                "Affected System",
                "Status"
            ]
        )

        incident_ids = df["Incident ID"].tolist()

        selected_id = st.selectbox(
            "Select Incident ID",
            incident_ids
        )

        selected = df[
            df["Incident ID"] == selected_id
        ].iloc[0]

        with st.form("update_form"):

            incident_type = st.text_input(
                "Incident Type",
                value=selected["Incident Type"]
            )

            severity = st.selectbox(
                "Severity",
                ["Low", "Medium", "High", "Critical"],
                index=[
                    "Low", "Medium", "High", "Critical"
                ].index(selected["Severity"])
            )

            affected_system = st.text_input(
                "Affected System",
                value=selected["Affected System"]
            )

            status = st.selectbox(
                "Status",
                ["Open", "Investigating", "Resolved"],
                index=[
                    "Open", "Investigating", "Resolved"
                ].index(selected["Status"])
            )

            update = st.form_submit_button("Update Incident")

            if update:

                if not incident_type.strip() or not affected_system.strip():
                    st.warning("Please fill in all fields.")

                else:
                    try:
                        rows = update_incident(
                            selected_id,
                            incident_type.strip(),
                            severity,
                            affected_system.strip(),
                            status
                        )

                        if rows > 0:
                            st.success("Incident updated successfully!")
                        else:
                            st.info("No changes were made.")

                    except Error as e:
                        st.error(f"Update failed: {e}")

    else:
        st.info("No incidents available to update.")


# --------------------------------------------------
# DELETE INCIDENT
# --------------------------------------------------

elif menu == "Delete Incident":

    st.header("🗑️ Delete Incident")

    records = read_incidents()

    if records:

        df = pd.DataFrame(
            records,
            columns=[
                "Incident ID",
                "Incident Type",
                "Severity",
                "Affected System",
                "Status"
            ]
        )

        incident_ids = df["Incident ID"].tolist()

        selected_id = st.selectbox(
            "Select Incident ID to Delete",
            incident_ids
        )

        selected = df[
            df["Incident ID"] == selected_id
        ].iloc[0]

        st.write("### Selected Incident")
        st.dataframe(
            selected.to_frame().T,
            use_container_width=True
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this incident."
        )

        if st.button("Delete Incident", type="primary"):

            if confirm:

                try:
                    rows = delete_incident(selected_id)

                    if rows > 0:
                        st.success("Incident deleted successfully!")
                    else:
                        st.warning("Incident not found.")

                except Error as e:
                    st.error(f"Delete failed: {e}")

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No incidents available to delete.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption("Cybersecurity Incident Management | MySQL + Python Streamlit")
