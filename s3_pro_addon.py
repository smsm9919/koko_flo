
import os, sys, boto3, mimetypes, secrets, time
from flask import request, jsonify
MAX_MB=int(os.getenv("MAX_UPLOAD_MB","256"))
S3_BUCKET=os.getenv("S3_BUCKET"); S3_REGION=os.getenv("S3_REGION")
S3_ENDPOINT=os.getenv("S3_ENDPOINT"); PUBLIC_BASE=os.getenv("PUBLIC_BASE_URL")
def _client():
    params={"region_name": S3_REGION}
    if S3_ENDPOINT: params["endpoint_url"]=S3_ENDPOINT
    return boto3.client("s3", **params)
def _public(key):
    if PUBLIC_BASE: return f"{PUBLIC_BASE}/{key}"
    if S3_ENDPOINT: return f"{S3_ENDPOINT.rstrip('/')}/{S3_BUCKET}/{key}"
    return f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{key}"
def _attach(app):
    @app.post("/upload-s3")
    def upload_s3():
        if not (S3_BUCKET and S3_REGION): return jsonify(ok=False,error="S3 config missing"),200
        p=request.get_json(silent=True) or {}
        name=p.get("name") or f"upload-{int(time.time())}"
        ctype=p.get("type") or (mimetypes.guess_type(name)[0] or "application/octet-stream")
        key=f"uploads/{secrets.token_hex(8)}-{name}"
        pres=_client().generate_presigned_post(
            Bucket=S3_BUCKET, Key=key,
            Fields={"Content-Type": ctype, "acl":"public-read"},
            Conditions=[{"Content-Type": ctype},{"acl":"public-read"},["content-length-range",1,MAX_UPLOAD_MB*1024*1024]],
            ExpiresIn=3600
        )
        return jsonify(ok=True, url=pres["url"], fields=pres["fields"], public_url=_public(key), key=key)
try:
    import app as m
    a=getattr(m,"app",None)
    if a: _attach(a)
except Exception as e:
    sys.stderr.write(f"[s3_pro_addon] {e}\n")
