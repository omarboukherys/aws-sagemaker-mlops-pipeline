import boto3

rt = boto3.client("sagemaker-runtime", region_name="us-east-1")

# features: amount, is_foreign, hour, is_risky_category, txn_last_24h
samples = [
    ("normal grocery",      "450.50,0,14,0,2"),
    ("normal restaurant",   "89.90,0,20,0,1"),
    ("big foreign crypto 3am", "12500.00,1,3,1,18"),
    ("foreign wire 5am",    "8200.00,1,5,1,12"),
]

for name, csv in samples:
    resp = rt.invoke_endpoint(
        EndpointName="fraud-endpoint",
        ContentType="text/csv",
        Body=csv,
    )
    score = float(resp["Body"].read().decode())
    flag = "FRAUD" if score >= 0.5 else "ok"
    print(f"{name:28s} -> {score:.4f}  {flag}")
