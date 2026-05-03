# Poultry Farm API — دليل التثبيت والتشغيل

## الهيكل
```
H:\poultry-system\
├── api\
│   ├── api.py              ← الـ API الرئيسي
│   ├── manage_users.py     ← إدارة المستخدمين
│   ├── requirements_api.txt
│   ├── setup_api.bat       ← تثبيت المكتبات
│   └── run_api.bat         ← تشغيل الـ API
├── poultry_app\            ← البرنامج الرئيسي
└── poultry_data.db         ← قاعدة البيانات
```

---

## التثبيت (مرة واحدة)

```bash
# 1. انتقل لمجلد api
cd H:\poultry-system\api

# 2. ثبّت المكتبات
pip install -r requirements_api.txt
```

---

## تشغيل الـ API

```bash
cd H:\poultry-system\api
python api.py
```

أو انقر مرتين على `run_api.bat`

**الـ API يعمل على:** `http://localhost:8000`
**التوثيق التلقائي:** `http://localhost:8000/docs`

---

## إدارة المستخدمين

### عرض المستخدمين
```bash
python manage_users.py list
```

### إضافة مشرف
```bash
python manage_users.py add --username ali --name "علي أحمد" --password 1234 --warehouses 1 2
```
`--warehouses` هي أرقام IDs العنابر المسموح للمشرف برؤيتها

### تغيير كلمة المرور
```bash
python manage_users.py reset-password --username ali --password newpass
```

### إيقاف مستخدم
```bash
python manage_users.py deactivate --username ali
```

---

## المستخدم الافتراضي
- **اسم المستخدم:** `admin`
- **كلمة المرور:** `admin123`
- **غيّر كلمة المرور فوراً!**

---

## الـ Endpoints الرئيسية

| Method | URL | الوصف |
|--------|-----|-------|
| POST | `/auth/login` | تسجيل دخول |
| GET  | `/batches/active` | الدفعات النشطة للمشرف |
| POST | `/daily` | إضافة/تحديث سجل يومي |
| GET  | `/daily/{batch_id}` | سجلات دفعة |
| POST | `/sales/farm` | إضافة بيع |
| GET  | `/users` | قائمة المستخدمين (مدير) |
| POST | `/users` | إضافة مستخدم (مدير) |

---

## للتطبيق الموبايل

الخطوة التالية: بناء تطبيق Android بـ React Native يتصل بهذا الـ API.

**في الشبكة المحلية:** استبدل `localhost` بـ IP جهازك مثل `192.168.1.5:8000`

**للوصول من الإنترنت:** ارفع الـ API على Railway أو Render (مجاني).
