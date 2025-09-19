
import os, secrets, datetime as dt
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", secrets.token_hex(16))

# DB + SSL
from db_ssl_fix import ensure as _ensure_db
db_url = _ensure_db(os.getenv("DATABASE_URL", ""))
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

# Models
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    email = db.Column(db.String(200), unique=True, index=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="user")

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False, default=0.0)
    image_url = db.Column(db.String(500))
    image_key = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=dt.datetime.utcnow)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    category = db.relationship(Category)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    owner = db.relationship(User)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), index=True, nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=dt.datetime.utcnow)

@login_manager.user_loader
def load_user(user_id): return db.session.get(User, int(user_id))

# Bootstrap DB
with app.app_context():
    db.create_all()
    if not Category.query.first():
        for n in ["إلكترونيات","هواتف","سيارات","أثاث","أخرى"]:
            db.session.add(Category(name=n))
        db.session.commit()
    admin_email=os.getenv("ADMIN_EMAIL"); admin_pass=os.getenv("ADMIN_PASSWORD")
    if admin_email and admin_pass:
        u = User.query.filter_by(email=admin_email.lower()).first()
        if not u:
            u = User(name="Admin", email=admin_email.lower(), password=admin_pass, role="admin")
            db.session.add(u); db.session.commit()

# Health
@app.get("/healthz")
def healthz():
    try:
        db.session.execute(db.text("SELECT 1"))
        return jsonify(ok=True)
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 500

# Home
@app.get("/")
def home():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template("home.html", products=products)

# Auth
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form.get("name")
        email=(request.form.get("email") or "").strip().lower()
        pw=request.form.get("password")
        if not email or not pw: flash("أدخل البريد وكلمة السر","error"); return redirect(url_for("register"))
        if User.query.filter_by(email=email).first(): flash("البريد مستخدم","error"); return redirect(url_for("register"))
        u=User(name=name,email=email,password=pw); db.session.add(u); db.session.commit(); login_user(u)
        return redirect(url_for("home"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=(request.form.get("email") or "").strip().lower(); pw=request.form.get("password")
        u=User.query.filter_by(email=email, password=pw).first()
        if not u: flash("بيانات غير صحيحة","error"); return redirect(url_for("login"))
        login_user(u); return redirect(url_for("home"))
    return render_template("login.html")

@app.post("/logout")
@login_required
def logout():
    logout_user(); return redirect(url_for("home"))

# Products
@app.route("/product/new", methods=["GET","POST"])
@login_required
def product_new():
    if request.method=="POST":
        title=request.form.get("title"); desc=request.form.get("description"); price=float(request.form.get("price") or 0)
        cat_id=request.form.get("category_id") or None
        image_url=request.form.get("image_url"); image_key=request.form.get("image_key")
        p=Product(title=title,description=desc,price=price,category_id=cat_id,image_url=image_url,image_key=image_key, owner=current_user)
        db.session.add(p); db.session.commit(); return redirect(url_for("home"))
    categories = Category.query.order_by(Category.name.asc()).all()
    html = render_template("product_new.html", categories=categories)
    if "</body>" in html and "auto_s3.js" not in html:
        html = html.replace("</body>", '<script src="/static/auto_s3.js"></script></body>')
    return make_response(html)

@app.get("/product/<int:pid>")
def product_detail(pid):
    p = Product.query.get_or_404(pid)
    return render_template("product_detail.html", p=p)

# Chat (polling)
@app.get("/chat/<int:pid>")
@login_required
def chat_page(pid):
    p = Product.query.get_or_404(pid)
    return render_template("chat.html", p=p)

@app.get("/api/chat/fetch")
@login_required
def chat_fetch():
    pid = int(request.args.get("pid", "0"))
    since = request.args.get("since")  # ISO
    q = Message.query.filter_by(product_id=pid).order_by(Message.created_at.asc())
    if since:
        try:
            ts = dt.datetime.fromisoformat(since)
            q = q.filter(Message.created_at > ts)
        except Exception:
            pass
    rows = q.all()
    data = [{
        "id":m.id,"sender_id":m.sender_id,"me": (m.sender_id==current_user.id),
        "text":m.text,"created_at":m.created_at.isoformat()
    } for m in rows]
    return {"ok": True, "messages": data}

@app.post("/api/chat/send")
@login_required
def chat_send():
    pid = int(request.form.get("pid") or 0)
    text = (request.form.get("text") or "").strip()
    if not text: return {"ok": False, "error":"empty"}
    if not Product.query.get(pid): return {"ok": False, "error":"product not found"}
    m = Message(product_id=pid, sender_id=current_user.id, text=text)
    db.session.add(m); db.session.commit()
    return {"ok": True, "id": m.id, "created_at": m.created_at.isoformat()}

# Admin (simple)
from flask_login import current_user
from flask import abort
@app.get("/admin")
@login_required
def admin_list():
    if getattr(current_user,"role","user")!="admin": abort(403)
    items = Product.query.order_by(Product.id.desc()).all()
    return render_template("admin.html", items=items)

@app.route("/admin/edit/<int:pid>", methods=["GET","POST"])
@login_required
def admin_edit(pid):
    if getattr(current_user,"role","user")!="admin": abort(403)
    p = Product.query.get_or_404(pid)
    if request.method=="POST":
        p.title = request.form.get("title", p.title)
        p.price = float(request.form.get("price", p.price))
        p.image_url = request.form.get("image_url", p.image_url)
        db.session.commit()
        return redirect(url_for("admin_list"))
    return render_template("admin_edit.html", p=p)

@app.post("/admin/delete/<int:pid>")
@login_required
def admin_delete(pid):
    if getattr(current_user,"role","user")!="admin": abort(403)
    p = Product.query.get_or_404(pid)
    db.session.delete(p); db.session.commit()
    return redirect(url_for("admin_list"))

# Import S3 endpoint
import s3_pro_addon  # provides /upload-s3

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
