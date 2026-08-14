import sagemaker
from sagemaker import image_uris
from sagemaker.estimator import Estimator
from sagemaker.inputs import TrainingInput

ROLE = "arn:aws:iam::637423428171:role/sagemaker-exec-role"
BUCKET = "omar-mlops-637423428171"
REGION = "us-east-1"

session = sagemaker.Session()
image = image_uris.retrieve("xgboost", REGION, version="1.7-1")

est = Estimator(
    image_uri=image,
    role=ROLE,
    instance_count=1,
    instance_type="ml.m5.xlarge",          # your approved quota in action
    output_path=f"s3://{BUCKET}/models/",
    sagemaker_session=session,
    base_job_name="fraud-xgb",
)

est.set_hyperparameters(
    objective="binary:logistic",
    eval_metric="auc",
    num_round=150,
    max_depth=5,
    eta=0.2,
    scale_pos_weight=32,   # ~97/3 imbalance compensation
)

est.fit({
    "train": TrainingInput(f"s3://{BUCKET}/data/train/", content_type="text/csv"),
    "validation": TrainingInput(f"s3://{BUCKET}/data/validation/", content_type="text/csv"),
})

print("\nMODEL ARTIFACT:", est.model_data)
