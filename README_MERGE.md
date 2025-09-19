
# FlowMarket — Full Stack Merge (Final)

## ما الذي بداخل الحزمة؟
- باك إند كامل: Flask + SQLAlchemy + Auth + Admin + Chat + S3 + SSL Fix.
- Blueprint جاهز لـ Render (`render.yaml`).
- Adapter جاهز لتوصيل واجهتك: `theme_swap_addon.py` + مجلد `theme/`.
- Seeder يمنع الصفحة الفاضية أول مرة: `seed_products.py`.

## كيف تدمج واجهتك الآن؟
1) ضع ملفات واجهتك الجاهزة التي أرسلتها **داخل**:
   - `theme/templates/` ← ملفات HTML (مثال: `index.html`, `home.html`).
   - `theme/static/`    ← CSS/JS/صور.
2) ارفع كل المحتوى على GitHub كما هو.
3) Render → New → Blueprint → اختر الريبو → Deploy.
4) أول تشغيل: سترى الواجهة الخاصة بك مباشرة، والمنتجات التجريبية موجودة.
5) ارفع منتج بصورة: سيتجه الرفع للسحابة (S3/Wasabi/B2) وليس Render.

## متغيرات البيئة المهمة (Render)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
S3_BUCKET=...
S3_REGION=eu-central-1
# اختياري: S3_ENDPOINT, PUBLIC_BASE_URL, MAX_UPLOAD_MB

# أدمن (اختياري لو DB فاضية):
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=StrongPass123



## بدون متغيرات بيئة
- الحزمة مفعّل فيها رفع احتياطي عبر ImgBB مباشرةً (بالمفتاح الذي زوّدتني به).
- لو ضبطت S3 لاحقًا، الكود هيستخدمه تلقائيًا، وإلا هيفضل على ImgBB.
