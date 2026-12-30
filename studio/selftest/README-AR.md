# الاختبار الذاتي لـ MathSpace Studio (يجرّب كل شيء ويعطيك تقريرًا)

كلا السكربتين يشغّلان **نسخة معزولة خاصة بهما** (مستودع تجريبي وبيانات مؤقتة، ولا يرى أي أداة ذكاء اصطناعي في PATH، ولا يُفعَّل أي مربع موافقة). لا يمسّان بياناتك الحقيقية ولا يرسلان شيئًا لأي مزوّد.

## 1) اختبار كل المسارات (يعمل على الهاتف في Termux وعلى ويندوز، بلا تثبيت إضافي)
```bash
cd ~/ms-pkg/mathspace-termux/selftest      # أو مجلد selftest في أي مكان
python selftest_api.py --out ~/selftest-report
cat ~/selftest-report/api-report.md
```
النتائج: `PASS` يعمل · `REJECTED` رفض بسبب إدخال ناقص (طبيعي ومع رسالة واضحة) · `FAIL` عطل حقيقي (خطأ 5xx أو JSON تالف أو توقف الخادم أو ثغرة مصادقة).

## 2) النقر الآلي على كل زر في كل قسم (يحتاج متصفحًا: حاسوب)
```bash
pip install playwright && python -m playwright install chromium
python selftest_ui.py --out report            # شاشة الحاسوب
python selftest_ui.py --out report --phone    # قياس الهاتف
```
لكل زر: `OK_NETWORK` نجح الطلب · `OK_UI` تغيّر الشاشة · `REJECTED` رسالة تحقق (طبيعي) · `NO_EFFECT` لم يحدث شيء ظاهر (يستحق الفحص) · `JS_ERROR` خطأ جافاسكربت · `SERVER_ERROR` خطأ خادم · `DISABLED` معطّل (ينتظر شرطًا).
Termux لا فيه متصفح، فعلى الهاتف استعمل (1) فقط.

## 3) أرسل لي النتيجة
أرسل ملف `api-report.md` (وعند الحاجة `ui-report.md`) ليُصلَح كل `FAIL` أو `JS_ERROR` أو `SERVER_ERROR` أو `NO_EFFECT`.
