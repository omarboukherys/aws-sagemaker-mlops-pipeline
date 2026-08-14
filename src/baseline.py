import sagemaker
from sagemaker.model_monitor import DefaultModelMonitor
from sagemaker.model_monitor.dataset_format import DatasetFormat

ROLE = "arn:aws:iam::637423428171:role/sagemaker-exec-role"
BUCKET = "omar-mlops-637423428171"

monitor = DefaultModelMonitor(
    role=ROLE,
    instance_count=1,
    instance_type="ml.m5.xlarge",
    volume_size_in_gb=20,
    max_runtime_in_seconds=1800,
)

monitor.suggest_baseline(
    baseline_dataset=f"s3://{BUCKET}/data/train/train.csv",
    dataset_format=DatasetFormat.csv(header=False),
    output_s3_uri=f"s3://{BUCKET}/monitoring/baseline/",
    wait=True,
)
print("\nBASELINE DONE - statistics.json + constraints.json in s3://omar-mlops-637423428171/monitoring/baseline/")
