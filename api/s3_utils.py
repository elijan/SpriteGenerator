import os
import boto3


def _client():
    return boto3.client(
        "s3",
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
    )


def upload_bytes(data: bytes, key: str, content_type: str = "image/png") -> str:
    bucket = os.environ["S3_BUCKET"]

    print(bucket)

    region = os.environ.get("AWS_REGION", "us-east-1")
    _client().put_object(
        Bucket=bucket,
        Key=key,
        Body=data,
        ContentType=content_type,
    )
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"


def upload_file(path: str, key: str, content_type: str = "image/png") -> str:
    with open(path, "rb") as f:
        return upload_bytes(f.read(), key, content_type)
