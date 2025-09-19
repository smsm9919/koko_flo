
# theme_swap_addon.py — Frontend adapter
# Drop your existing UI into: project_root/theme/templates and project_root/theme/static
# This addon auto-mounts them as the live site without touching backend code.
import os, sys, pathlib
from flask import Blueprint
def _attach(app):
    base = pathlib.Path(__file__).parent / "theme"
    tdir = base / "templates"
    sdir = base / "static"
    if tdir.is_dir():
        bp = Blueprint("theme_ui", __name__, template_folder=str(tdir), static_folder=str(sdir), static_url_path="/static")
        # Root routes
        @bp.route("/")
        def _home():
            from flask import render_template
            # Prefer your provided index.html; fallback if missing
            for name in ["index.html","home.html","main.html"]:
                p = tdir / name
                if p.exists():
                    return render_template(name)
            return render_template("index.html")
        # Mount
        app.register_blueprint(bp)
        sys.stderr.write("[theme_swap] Mounted theme from ./theme\n")
    else:
        sys.stderr.write("[theme_swap] ./theme/templates not found — using app defaults\n")
try:
    import app as m
    a=getattr(m,"app",None)
    if a: _attach(a)
except Exception as e:
    sys.stderr.write(f"[theme_swap] {e}\n")
