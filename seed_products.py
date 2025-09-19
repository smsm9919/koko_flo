
# seed_products.py — create categories + demo products to avoid empty homepage
import os, sys, datetime as dt
def _run():
    try:
        import app as m
        app = getattr(m, "app", None); db = getattr(m, "db", None)
        Category = getattr(m, "Category", None); Product = getattr(m, "Product", None); User = getattr(m, "User", None)
        if not all([app, db, Category, Product]):
            sys.stderr.write("[seed] models not ready\n"); return
        with app.app_context():
            # ensure categories
            if not Category.query.first():
                for n in ["إلكترونيات","هواتف","سيارات","أثاث","أخرى"]:
                    db.session.add(Category(name=n))
            db.session.commit()
            if not Product.query.first():
                import random
                cats = Category.query.all()
                def add(title, price, img):
                    c = random.choice(cats) if cats else None
                    p = Product(title=title, price=price, description="منتج تجريبي", category=c, image_url=img)
                    db.session.add(p)
                add("حاسوب محمول مستعمل", 5500, "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?q=80&w=800&auto=format")
                add("هاتف ذكي", 3800, "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?q=80&w=800&auto=format")
                add("سيارة صغيرة", 120000, "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?q=80&w=800&auto=format")
                db.session.commit()
                sys.stderr.write("[seed] demo products inserted\n")
            else:
                sys.stderr.write("[seed] products already exist — skipped\n")
    except Exception as e:
        sys.stderr.write(f"[seed] {e}\n")
_run()
