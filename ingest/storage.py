import io

from minio import Minio
from minio.error import S3Error

from ingest import config

_client = None


def client():
    global _client
    if _client is None:
        c = Minio(config.S3_ENDPOINT, access_key=config.S3_ACCESS_KEY,
                  secret_key=config.S3_SECRET_KEY, secure=config.S3_SECURE)
        try:
            if not c.bucket_exists(config.S3_BUCKET):
                c.make_bucket(config.S3_BUCKET)
        except S3Error as e:
            # kilka workerow moze tworzyc bucket jednoczesnie
            if e.code not in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
                raise
        _client = c
    return _client


def exists(key):
    try:
        client().stat_object(config.S3_BUCKET, key)
        return True
    except S3Error as e:
        if e.code in ("NoSuchKey", "NoSuchObject", "NotFound"):
            return False
        raise


def put_bytes(key, data, meta=None, content_type="application/gzip"):
    metadata = {k: str(v) for k, v in (meta or {}).items()}
    client().put_object(config.S3_BUCKET, key, io.BytesIO(data), len(data),
                        content_type=content_type, metadata=metadata)


def list_keys(prefix):
    return client().list_objects(config.S3_BUCKET, prefix=prefix, recursive=True)


def get_meta(key):
    # minio zwraca naglowki "x-amz-meta-<nazwa>"
    stat = client().stat_object(config.S3_BUCKET, key)
    out = {}
    for k, v in (stat.metadata or {}).items():
        k = k.lower()
        if k.startswith("x-amz-meta-"):
            out[k.removeprefix("x-amz-meta-")] = v
    return out, stat.size
