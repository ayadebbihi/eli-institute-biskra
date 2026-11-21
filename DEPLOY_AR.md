# نشر ELI Institute على PythonAnywhere (الخطة المجانية)

## ما الذي تحتويه الحزمة؟
- `app.py`: تطبيق Flask الحالي.
- `eli_results.db`: قاعدة البيانات الحالية، بما فيها حساب الإدارة وبنك الأسئلة والإعدادات الموجودة وقت تجهيز الحزمة.
- `requirements.txt`: اعتماد Flask.
- `static/news_uploads/`: مجلد حفظ الصور التي ترفعها الإدارة.

**مهم:** لا ترفع هذه الحزمة إلى مستودع عام. قاعدة البيانات تتضمن بيانات اعتماد الإدارة على شكل تجزئة كلمة مرور. احتفظ بنسخة احتياطية من `eli_results.db` قبل أي تحديث.

## 1) إنشاء الحساب ورفع الملفات
1. أنشئ حسابًا مجانيًا في https://www.pythonanywhere.com/ .
2. افتح لوحة التحكم ثم تبويب **Files**.
3. ارفع ملف ZIP، ثم افتح **Consoles → Bash** وفك الضغط داخل مجلد مثل `~/eli_institute`.
4. تأكد أن الملفات `app.py` و`eli_results.db` و`requirements.txt` موجودة في `~/eli_institute`.
5. أنشئ بيئة افتراضية من Bash، مع استبدال `3.13` بإصدار Python المتاح الذي اخترته لتطبيق الويب:

```bash
cd ~/eli_institute
mkdir -p ~/.virtualenvs
python3.13 -m venv ~/.virtualenvs/eli-venv
~/.virtualenvs/eli-venv/bin/pip install -r ~/eli_institute/requirements.txt
mkdir -p ~/eli_institute/static/news_uploads
```

استبدل `3.13` بإصدار Python المتاح الذي اخترته لتطبيق الويب، واستخدم الإصدار نفسه عند إنشاء التطبيق في تبويب Web.

## 2) إنشاء تطبيق Flask
1. افتح تبويب **Web** ثم **Add a new web app**.
2. اختر النطاق المجاني `USERNAME.pythonanywhere.com`، ثم **Manual configuration** وإصدار Python المتوافق مع البيئة الافتراضية.
3. في خانة **Virtualenv** أدخل: `/home/USERNAME/.virtualenvs/eli-venv`.
4. افتح رابط **WSGI configuration file**، واستبدل محتواه بالمقطع التالي بعد تعديل `USERNAME` إلى اسم مستخدم PythonAnywhere الفعلي.

```python
import os
import sys

project_home = '/home/USERNAME/eli_institute'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# أنشئ مفتاحًا عشوائيًا خاصًا بك والصقه هنا؛ لا تشاركه ولا تضعه في مستودع عام.
os.environ['ELI_SECRET_KEY'] = 'PASTE_A_LONG_RANDOM_SECRET_HERE'
os.environ['ELI_COOKIE_SECURE'] = '1'

from app import app as application
```

لإنشاء قيمة سرية عشوائية في Bash، نفّذ `python3 -c "import secrets; print(secrets.token_urlsafe(48))"` ثم انسخ الناتج إلى قيمة `ELI_SECRET_KEY` في ملف WSGI. احتفظ بنسخة آمنة منها؛ تغييرها سيبطل جلسات الدخول الحالية.

## 3) تشغيل الموقع وفحصه
1. من تبويب **Web** اضغط **Reload**.
2. افتح `https://USERNAME.pythonanywhere.com/` وتأكد من ظهور الصفحة الرئيسية.
3. افتح `https://USERNAME.pythonanywhere.com/admin-access` وسجّل الدخول بكلمة مرور الإدارة الحالية.
4. اختبر إرسال نتيجة تجريبية، ثم افتح لوحة الإدارة وتأكد من ظهورها. احذف السجل التجريبي بعد الاختبار.
5. اختبر رفع صورة إعلان/محتوى من لوحة الإدارة، ثم افتح الصفحة العامة وتأكد من ظهور الصورة.
6. لا تفتح `/admin/setup` لإنشاء حساب جديد إذا كانت قاعدة البيانات المرفوعة تحتوي بالفعل على حساب الإدارة؛ هذا المسار مخصص للإعداد الأولي المحلي.

## 4) اختصار لوحة الإدارة على الحاسوب والهاتف
رابط لوحة الإدارة السهل: `https://USERNAME.pythonanywhere.com/admin-access`

- **حاسوب المعهد (Chrome/Edge):** افتح الرابط، ثم قائمة المتصفح ← **Save and share / More tools** ← **Create shortcut** أو **Install page as app** إن ظهر الخيار. سمّه `ELI Admin`.
- **هاتف المدير:** افتح الرابط في Safari على iPhone ثم **Share → Add to Home Screen**، أو في Chrome على Android ثم قائمة ⋮ → **Add to Home screen / Install app**.
- احفظ الاختصار على أجهزة الإدارة فقط، ولا تحفظ كلمة المرور على جهاز مشترك. فعّل قفل الهاتف والحاسوب.

## 5) المتابعة والنسخ الاحتياطي
- الخطة المجانية الحالية محدودة: تطبيق ويب واحد، 512 MiB تخزين، وموعد انتهاء للتطبيق بعد شهر؛ راجع لوحة PythonAnywhere وسجّل الدخول وجدّد/أعد تفعيل الموقع عند ظهور خيار التمديد.
- خصص تذكيرًا أسبوعيًا لتنزيل نسخة من `eli_results.db` ونسخ مجلد `static/news_uploads` إذا ظهرت فيه صور. احتفظ بالنسخ في مكان آمن غير عام.
- قبل رفع تحديث جديد، نزّل قاعدة البيانات الحالية أولًا؛ لا تستبدلها بنسخة قديمة لأنها قد تمحو نتائج أُدخلت بعد النشر.
- جرّب الموقع بعد كل تحديث، وراقب تبويب **Web → Log files** عند ظهور خطأ.

## ملاحظات خاصة بالمشروع الحالي
- التطبيق يستخدم SQLite في ملف `eli_results.db` بجوار `app.py`، لذا يجب أن يبقيا في المجلد نفسه.
- ملفات الصور المرفوعة تحفظ في `static/news_uploads`؛ يجب نسخ هذا المجلد عند الترحيل أو التحديث.
- إذا لم تعد تعرف كلمة مرور الإدارة الحالية، لا تمسح قاعدة البيانات. أوقف النشر أولًا واطلب خطوات آمنة لإعادة تعيين كلمة المرور مع الحفاظ على بيانات المشروع.
- الاستضافة المجانية مناسبة لتجربة تشغيل عامة منخفضة الاستخدام، لكنها ليست ضمانًا لتوفر دائم أو دعمًا مباشرًا. لا تستخدمها لجمع بيانات حساسة دون تقييم الخصوصية والنسخ الاحتياطي.

## Student accounts / حسابات الطلاب
Student accounts are activated immediately after sign-up. No email confirmation or SMTP configuration is required.
