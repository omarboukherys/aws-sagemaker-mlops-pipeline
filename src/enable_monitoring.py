import boto3, time

sm = boto3.client("sagemaker", region_name="us-east-1")
BUCKET = "omar-mlops-637423428171"

# New endpoint config WITH data capture (captures 100% of requests/responses to S3)
sm.create_endpoint_config(
    EndpointConfigName="fraud-xgb-v1-capture",
    ProductionVariants=[{
        "VariantName": "primary",
        "ModelName": "fraud-xgb-v1",
        "InstanceType": "ml.m5.large",
        "InitialInstanceCount": 1,
    }],
    DataCaptureConfig={
        "EnableCapture": True,
        "InitialSamplingPercentage": 100,
        "DestinationS3Uri": f"s3://{BUCKET}/datacapture/",
        "CaptureOptions": [{"CaptureMode": "Input"}, {"CaptureMode": "Output"}],
        "CaptureContentTypeHeader": {"CsvContentTypes": ["text/csv"]},
    },
)
print("capture config created")

sm.update_endpoint(EndpointName="fraud-endpoint", EndpointConfigName="fraud-xgb-v1-capture")
print("endpoint updating (5-8 min, stays InService during blue/green swap)...")

while True:
    status = sm.describe_endpoint(EndpointName="fraud-endpoint")["EndpointStatus"]
    print(" ", status)
    if status == "InService":
        break
    time.sleep(30)
print("done - data capture live")
