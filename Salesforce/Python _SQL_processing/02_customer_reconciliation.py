import pandas as pd

# =========================================================
# 1. LOAD SOURCE DATA
# =========================================================

salesforce = pd.read_csv(r"..\Data_Raw\salesforce_accounts.csv")
sap = pd.read_csv(r"..\Data_Raw\sap_customers.csv")


# =========================================================
# 2. MATCH SALESFORCE TO SAP USING ACCOUNT NUMBER
# =========================================================

reconciliation = salesforce.merge(
    sap,
    left_on="Account_Number",
    right_on="External_Reference",
    how="left",
    indicator=True,
    suffixes=("_Salesforce", "_SAP")
)


# =========================================================
# 3. CREATE DEFAULT RECONCILIATION STATUS
# =========================================================

reconciliation["Reconciliation_Status"] = "Unresolved"


# Exact integration-key match
reconciliation.loc[
    reconciliation["_merge"] == "both",
    "Reconciliation_Status"
] = "Matched by Integration Key"


# =========================================================
# 4. IDENTIFY DUPLICATE SAP INTEGRATION KEYS
# =========================================================

duplicate_keys = sap[
    sap["External_Reference"].notna()
    & sap["External_Reference"].duplicated(keep=False)
]["External_Reference"]

reconciliation.loc[
    reconciliation["Account_Number"].isin(duplicate_keys),
    "Reconciliation_Status"
] = "Duplicate SAP Integration Key"


# =========================================================
# 5. IDENTIFY MISSING SALESFORCE INTEGRATION KEYS
# =========================================================

reconciliation.loc[
    reconciliation["Account_Number"].isna(),
    "Reconciliation_Status"
] = "Missing Salesforce Integration Key"


# =========================================================
# 6. MATCH USING PHONE NUMBER
# =========================================================

phone_lookup = sap.set_index("Phone")["SAP_Customer_ID"]

reconciliation["Phone_Match_SAP_ID"] = (
    reconciliation["Phone_Salesforce"].map(phone_lookup)
)


# Salesforce records that did not match by integration key
# but have a matching phone number in SAP

phone_match_condition = (
    (reconciliation["_merge"] == "left_only")
    & (reconciliation["Phone_Match_SAP_ID"].notna())
)

reconciliation.loc[
    phone_match_condition,
    "Reconciliation_Status"
] = "Matched by Phone - Key Mismatch"


# =========================================================
# 7. IDENTIFY SALESFORCE RECORDS WITH NO SAP MATCH
# =========================================================

unresolved_condition = (
    (reconciliation["_merge"] == "left_only")
    & (reconciliation["Phone_Match_SAP_ID"].isna())
)

reconciliation.loc[
    unresolved_condition,
    "Reconciliation_Status"
] = "No SAP Match"


# =========================================================
# 8. DISPLAY RECONCILIATION SUMMARY
# =========================================================

print("\nReconciliation Status Summary:")

print(
    reconciliation["Reconciliation_Status"].value_counts()
)


# =========================================================
# 9. DISPLAY INTEGRATION EXCEPTIONS
# =========================================================

print("\nIntegration Exceptions:")

exceptions = reconciliation[
    reconciliation["Reconciliation_Status"]
    != "Matched by Integration Key"
]

print(
    exceptions[
        [
            "Salesforce_Account_ID",
            "Account_Number",
            "Account_Name",
            "SAP_Customer_ID",
            "External_Reference",
            "Phone_Salesforce",
            "Reconciliation_Status"
        ]
    ].to_string(index=False)
)
# =========================================================
# 10. EXPORT RECONCILIATION DATASET FOR POWER BI
# =========================================================

output_path = r"..\Data_Processed\salesforce_sap_reconciliation.csv"

reconciliation.to_csv(
    output_path,
    index=False
)

print(f"\nReconciliation dataset exported to: {output_path}")