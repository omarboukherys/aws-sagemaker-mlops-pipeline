import boto3, time

sm = boto3.client("sagemaker", region_name="us-east-1")
ROLE = "arn:aws:iam::637423428171:role/sagemaker-exec-role"
PKG = "arn:aws:sagemaker:us-east-1:637423428171:model-package/fraud-detection/1"

sm.create_model(
    ModelName="fraud-xgb-v1",
    ExecutionRoleArn=ROLE,
    Containers=[{"ModelPackageName": PKG}],
)
print("model created")

sm.create_endpoint_config(
    EndpointConfigName="fraud-xgb-v1-config",
    ProductionVariants=[{
        "VariantName": "primary",
        "ModelName": "fraud-xgb-v1",
        "InstanceType": "ml.m5.large",
        "InitialInstanceCount": 1,
    }],
)
print("endpoint config created")

sm.create_endpoint(EndpointName="fraud-endpoint", EndpointConfigName="fraud-xgb-v1-config")
print("endpoint creating (takes 3-5 min)...")

while True:
    status = sm.describe_endpoint(EndpointName="fraud-endpoint")["EndpointStatus"]
    print(" ", status)
    if status in ("InService", "Failed"):
        break
    time.sleep(30)
