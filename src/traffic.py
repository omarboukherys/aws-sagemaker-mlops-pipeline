import boto3, random, time

rt = boto3.client("sagemaker-runtime", region_name="us-east-1")

def txn(fraud=False):
    if fraud:
        return f"{random.uniform(3000,15000):.2f},1,{random.randint(0,6)},1,{random.randint(6,25)}"
    return f"{random.gammavariate(2.0,300):.2f},0,{random.randint(7,22)},0,{random.randint(0,7)}"

for i in range(40):
    body = txn(fraud=(i % 10 == 9))
    r = rt.invoke_endpoint(EndpointName="fraud-endpoint", ContentType="text/csv", Body=body)
    print(f"{i+1:02d} -> {float(r['Body'].read().decode()):.4f}")
    time.sleep(0.3)
