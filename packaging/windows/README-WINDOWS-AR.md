# MathSpace Studio V6.4.0 — نسخة الحاسوب (ويندوز)

لا يوجد ملف HTML منفصل: الواجهة كلها داخل الملف `MathSpace-AI-Command-Center-V640.py` وتفتح في المتصفح من خادم محلي.

> **لم يُجرَّب على ويندوز حقيقي** (لا أملك جهازًا). اختُبر على لينكس ومحاكاة. إن ظهر خطأ أرسل لي نصه.

## التشغيل
1. فكّ الضغط في أي مجلد (مثلًا `C:\Users\Admin\MathSpace-Studio`). يلزم Python 3.11 أو أحدث.
2. افتح PowerShell داخل المجلد وشغّل:
```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\START-WINDOWS.ps1
```
يختار تلقائيًا أحدث ملف `V*.py` في المجلد، ويتحقق من Python والمستودع والمنفذ، ويفتح `http://127.0.0.1:8767/`.
مستودعك في غير المسار الافتراضي: `.\START-WINDOWS.ps1 -Repo 'D:\...\mathspace-next'`

## الأدوات (اختياري)
```powershell
.\INSTALL-AI-TOOLS-WINDOWS.ps1            # يعرض الناقص فقط
.\INSTALL-AI-TOOLS-WINDOWS.ps1 -Apply     # يثبّت الناقص (git, node, claude, codex, opencode, adb, tesseract)
```
ثم سجّل الدخول: `claude` · `codex login` · `opencode auth login`. راجع `INSTALL-AI-TOOLS-AR.md`.

## الاختبار الذاتي
```powershell
python selftest\selftest_api.py --out report          # كل المسارات (معزول، لا يمسّ بياناتك)
pip install playwright; python -m playwright install chromium
python selftest\selftest_ui.py --out report           # ينقر كل زر ويعطي تقريرًا
```
أرسل لي `report\api-report.md` / `ui-report.md`.

## الجديد
تبويب **Studio+** (CONT، الوكلاء، العزل بـworktrees، المعاينة المحلية)، صفحة `/projects`، إصلاحات الأمان في Scan، وتخطيط الهاتف. التفاصيل في `CHANGELOG-V640.md`.
