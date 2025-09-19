
# imgbb_fallback_addon.py — External image hosting without env (uses the provided API key)
# POST /upload-imgbb  { name, type } -> returns { ok, public_url }
import sys, requests, base64
from flask import request, jsonify
IMGBB_KEY = "9973a37116c7ce024f95ba8fa61ac00f"
def _attach(app):
    @app.post("/upload-imgbb")
    def upload_imgbb():
        try:
            f = request.files.get("file")
            if not f: return jsonify(ok=False, error="no file"), 200
            b64 = base64.b64encode(f.read())
            r = requests.post("https://api.imgbb.com/1/upload", data={"key": IMGBB_KEY, "image": b64})
            d = r.json()
            if d.get("success"):
                return jsonify(ok=True, public_url=d["data"]["url"])
            return jsonify(ok=False, error=d), 200
        except Exception as e:
            return jsonify(ok=False, error=str(e)), 200
try:
    import app as m
    a=getattr(m,"app",None)
    if a: _attach(a)
except Exception as e:
    sys.stderr.write(f"[imgbb_fallback] {e}\n")
