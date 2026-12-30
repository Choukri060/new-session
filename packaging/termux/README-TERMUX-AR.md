# MathSpace Studio على الهاتف (Termux) — النسخة V6.4.0

> **حالة الاختبار:** جرّبتُ المثبّت ومشغّل `mathspace-start` في محاكاة لبيئة Termux على لينكس (أوامر `pkg` و`termux-*` وهمية): انتهى التثبيت وفتحت الصفحات `/` و`/studio` و`/projects` بنجاح. **لم يُجرَّب على هاتف أندرويد حقيقي.** الوضع الكامل (Ubuntu + أدوات الذكاء الاصطناعي) لم يُجرَّب إطلاقًا. إن ظهر خطأ عندك أرسل لي نص الخطأ.

## 0) قبل البدء
1. ثبّت **Termux من F-Droid** (نسخة Google Play قديمة ولا تعمل) ومعه تطبيق **Termux:API** من F-Droid أيضًا.
2. نزّل الملف `MathSpace-Termux-V640.zip` إلى مجلد «التنزيلات» في الهاتف.
3. إعدادات أندرويد ← البطارية ← Termux ← «بدون قيود» (حتى لا يقتل النظام الخادم).

## 1) الوضع السريع (دقيقتان تقريبًا) — يشغّل الواجهة مباشرة
انسخ هذه الكتلة في Termux:
```bash
pkg update -y && pkg install -y unzip
termux-setup-storage          # اضغط «سماح» عند الطلب
mkdir -p ~/ms-pkg && unzip -o ~/storage/downloads/MathSpace-Termux-V640.zip -d ~/ms-pkg
cd ~/ms-pkg/mathspace-termux && bash install-termux.sh
mathspace-start
```
ثم افتح Chrome على: **http://127.0.0.1:8767/** وهي واجهة Mission Control الأصلية. ما أُضيف حديثًا (CONT والوكلاء والعزل والمعاينة) داخل تبويب **Studio+** في الشريط العلوي، والمشاريع في `/projects`. على الهاتف يظهر الشريط أفقيًا بأسماء الأقسام. أوقف الخادم بـ Ctrl+C أو `mathspace-stop`.

- ينشئ المثبّت مساحة عمل **فارغة** في `~/MathSpace/mathspace-next` إن لم يوجد مستودعك. لاستعمال مستودعك: `git clone <رابط مستودعك> ~/MathSpace/mathspace-next` ثم أعد `mathspace-start`.
- بيانات الجلسات تُحفظ في `~/MathSpace/Command-Center-Sessions` (داخل مساحة Termux الخاصة). لا تشاركها: قد تحوي بيانات تلاميذ.
- الخادم يستمع على `127.0.0.1` فقط (الهاتف نفسه)، ولا يُعرَّض للشبكة.
- فحص الحالة: `mathspace-doctor`.

**ما لا يتوفر في الوضع السريع:** أدوات Claude/Codex/OpenCode وOllama وOpenCV/Tesseract (Scan Studio الكامل). صفحات المشاريع والعزل والمعاينة المحلية وحالة الوكلاء تعمل.

## 2) الوضع الكامل (10–40 دقيقة) — Ubuntu داخل Termux + أدوات الذكاء الاصطناعي
```bash
cd ~/ms-pkg/mathspace-termux
bash install-termux.sh --full                       # خفيف: git, Python, OpenCV, Tesseract, adb, Node, claude, codex, opencode
# إضافات اختيارية فقط عند الحاجة:
#   --repo=<رابط مستودعك>     --ollama أو --model=qwen2.5:1.5b     --browser     --heavy
```
ثم سجّل الدخول (مرة واحدة، تفاعليًا؛ لا تضع أي مفتاح في ملفات):
```bash
mathspace-shell        # يفتح طرفية Ubuntu
  claude               # اتبع تسجيل الدخول
  codex login
  opencode auth login
  exit
mathspace-start-full   # يشغّل الواجهة داخل Ubuntu
```
في تبويب «Studio+» ← «Agents» اضغط «Sonde» (بعد تفعيل المربع) لاختبار اتصال حقيقي. لا يُعرض أي وكيل «CONNECTED» قبل نجاح الاختبار.

> **ملاحظة (r2):** في النسخة السابقة فشل الوضع الكامل عند نسخ الملفات داخل Ubuntu (مسار التخزين يختلف حسب إصدار proot-distro). صار المثبّت يربط مجلد التطبيق داخل Ubuntu بخيار `--bind` ولا يعتمد على مسار التخزين. لم يُجرَّب إلا بمحاكاة؛ أرسل لي أي خطأ يظهر.

## 3) أوامر مفيدة
| الأمر | الوظيفة |
|---|---|
| `mathspace-start` | تشغيل مباشر (سريع) |
| `mathspace-start-full` | تشغيل داخل Ubuntu (بعد `--full`) |
| `mathspace-shell` | طرفية Ubuntu لتسجيل دخول الأدوات |
| `mathspace-doctor` | فحص النسخ والملفات والخادم |
| `mathspace-stop` | إيقاف الخادم |
| `mathspace-selftest` | يجرّب تلقائيًا كل مسارات الخادم ويكتب تقريرًا في `~/selftest-report/api-report.md` (نسخة معزولة، لا يمسّ بياناتك) |

## 4) تحديث النسخة
استبدل الملف `.py` بنسخة أحدث داخل `~/ms-pkg/mathspace-termux/` ثم أعد `bash install-termux.sh` (لا يحذف بياناتك).

## 5) مشاكل متوقعة
- **صفحة لا تفتح:** تأكد أن الخادم يعمل (`mathspace-doctor`) وأن العنوان `127.0.0.1` لا `localhost` عبر VPN.
- **لا يفتح المتصفح تلقائيًا:** تطبيق Termux:API غير مثبت؛ افتح العنوان يدويًا.
- **الخادم يتوقف عند قفل الشاشة:** عطّل تحسين البطارية لـ Termux، وأبقِ إشعار Termux ظاهرًا.
- **فشل `npm install` في الوضع الكامل:** أعد المحاولة؛ مثبّت Ubuntu يتابع بقية الخطوات ويطبع قائمة «FAILED» في النهاية.
