# فروشگاه لوازم جانبی موبایل (Django MVT)

راهنمای سریع نصب و اجرا:

1. ایجاد محیط مجازی و نصب وابستگی‌ها:
```bash
python -m venv .venv
source .venv/bin/activate  # در ویندوز: .venv\Scripts\activate
pip install -r requirements.txt
```

2. ساخت دیتابیس و اعمال Migrationها:
```bash
python manage.py makemigrations
python manage.py migrate
```

3. ایجاد اطلاعات نمونه و کاربر ادمین:
```bash
python manage.py seed_data
python manage.py createsuperuser
```

4. اجرای سرور توسعه:
```bash
python manage.py runserver
```
