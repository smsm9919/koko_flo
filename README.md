
# FlowMarket — PRO Final (Render + S3 + Chat)

## المزايا
- واجهة كاملة (الرئيسية/تفاصيل/إضافة منتج)
- تسجيل/دخول (Flask-Login)
- رفع صور خارجي (S3/Wasabi/B2) — Presigned POST
- شات للمنتج (Polling بسيط)
- لوحة أدمن (تعديل/حذف)
- إصلاح SSL لقاعدة البيانات
- Blueprint جاهز لـ Render

## البيئة (Render → Environment)
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `S3_BUCKET`, `S3_REGION`
- اختياري: `S3_ENDPOINT`, `PUBLIC_BASE_URL`, `MAX_UPLOAD_MB=256`
- `ADMIN_EMAIL`, `ADMIN_PASSWORD` لإنشاء الأدمن تلقائيًا

## النشر
- ارفع الملفات على GitHub (render.yaml في الجذر)
- Render → New → Blueprint
- صحّح المتغيرات → Deploy
