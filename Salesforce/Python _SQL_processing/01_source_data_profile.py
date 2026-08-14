import pandas as pd

# Load Salesforce customer data
df = pd.read_csv(r"..\Data_Raw\salesforce_accounts.csv")

# Inspect Salesforce data
print("Salesforce shape:", df.shape)
print("Salesforce columns:")
print(df.columns)

# Load SAP customer data
sap = pd.read_csv(r"..\Data_Raw\sap_customers.csv")

# Inspect SAP data
print("\nSAP shape:", sap.shape)
print("SAP columns:")
print(sap.columns)

# Preview both datasets
print("\nSalesforce preview:")
print(df.head())

print("\nSAP preview:")
print(sap.head())

# Match Salesforce accounts to SAP customers
matched = df.merge(
    sap,
    left_on="Account_Number",
    right_on="External_Reference",
    how="left",
    indicator=True
)

# Show matching results
print("\nIntegration matching results:")
print(matched["_merge"].value_counts())

# Check for duplicate SAP integration keys
sap_duplicates = sap[sap["External_Reference"].duplicated(keep=False)]

print("\nDuplicate SAP integration keys:")
print(sap_duplicates[["SAP_Customer_ID", "External_Reference", "Customer_Name"]])

# Identify Salesforce records without a unique SAP match
unmatched = matched[matched["_merge"] == "left_only"]

print("\nSalesforce records without a SAP match:")
print(
    unmatched[
        ["Salesforce_Account_ID", "Account_Number", "Account_Name"]
    ]
)
# Investigate unmatched Salesforce records
print("\nFull details of unmatched Salesforce records:")

print(
    df[df["Account_Number"].isin(["AIS-1041", "AIS-1061"])].to_string(index=False)
)
# Investigate whether unmatched Salesforce customers exist in SAP under the same name
name_matches = sap[
    sap["Customer_Name"].isin([
        "Ubuntu Industrial Equipment"
    ])
]

print("\nSAP records with the same customer name:")
print(name_matches.to_string(index=False))

# Match Salesforce records to SAP using phone number
phone_matched = df.merge(
    sap,
    on="Phone",
    how="left",
    indicator="phone_match"
)

print("\nPhone-based matching results:")
print(phone_matched["phone_match"].value_counts())

print("\nSalesforce records matched by phone:")
print(
    phone_matched[
        phone_matched["phone_match"] == "both"
    ][
        [
            "Salesforce_Account_ID",
            "Account_Number",
            "Account_Name",
            "SAP_Customer_ID",
            "External_Reference",
            "Phone"
        ]
    ].to_string(index=False)
)
