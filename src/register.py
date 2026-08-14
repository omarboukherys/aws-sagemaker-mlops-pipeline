import boto3

sm = boto3.client("sagemaker", region_name="us-east-1")

MODEL_ARTIFACT = "s3://omar-mlops-637423428171/models/fraud-xgb-2026-08-14-11-03-48-729/output/model.tar.gz"
IMAGE = "683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-xgboost:1.7-1"

# Model package group (create once)
try:
    sm.create_model_package_group(
        ModelPackageGroupName="fraud-detection",
        ModelPackageGroupDescription="Fraud detection models - XGBoost on transaction features",
    )
    print("group created")
except sm.exceptions.ClientError as e:
    print("group exists:", e.response["Error"]["Code"])

resp = sm.create_model_package(
    ModelPackageGroupName="fraud-detection",
    ModelPackageDescription="XGBoost v1, scale_pos_weight=32, 5 features",
    InferenceSpecification={
        "Containers": [{"Image": IMAGE, "ModelDataUrl": MODEL_ARTIFACT}],
        "SupportedContentTypes": ["text/csv"],
        "SupportedResponseMIMETypes": ["text/csv"],
    },
    ModelApprovalStatus="Approved",
)
print("registered:", resp["ModelPackageArn"])
