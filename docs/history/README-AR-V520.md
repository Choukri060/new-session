# MathSpace AI Command Center — V5.2.0 (حاسوب + هاتف) (V5.2.0)

> الملفات: `MathSpace-AI-Command-Center-V520.py` (الملف التراكمي) · `START-WINDOWS.ps1` (غير مُختبر على ويندوز) · `install-termux.sh` (غير مُختبر على هاتف) · `CHANGELOG.md` · `TESTS.md` · `HANDOFF.md` · `tests/` (`python -m unittest tests.test_v520 -v`).

## 1) التثبيت على أندرويد (Termux)

1. ثبّت من **F-Droid** (وليس Google Play): `Termux` و`Termux:API`.
2. انسخ هذا المجلد كاملًا إلى الهاتف (مثلًا إلى `Download/mathspace-phone`)، ثم في Termux:
   ```bash
   termux-setup-storage
   cp -r ~/storage/downloads/mathspace-phone ~/ && cd ~/mathspace-phone
   bash install-termux.sh --repo=https://github.com/Choukri060/mathspace-next.git
   ```
   خيارات إضافية:
   - `--heavy` يثبّت Docling وPaddleOCR (يحتاج 5–8 جيجابايت ورام كافية).
   - `--model=qwen2.5:1.5b` ينزّل نموذج Ollama محليًا.
   - إذا كان المستودع خاصًا، استنسخه يدويًا داخل `mathspace-shell`: `git clone <url> /root/MathSpace/mathspace-next`.
3. سجّل الدخول للأدوات (مرة واحدة):
   ```bash
   mathspace-shell
   claude          # أو: claude login
   codex login
   exit
   ```
4. التشغيل: `mathspace-start` ← يفتح Chrome على `http://127.0.0.1:8767/`.

الأوامر: `mathspace-start` تشغيل · `mathspace-shell` طرفية Ubuntu · `mathspace-update` نشر نسخة .py جديدة.

## 2) كيف يعمل
Termux ← proot-distro Ubuntu (arm64, glibc) ← نفس السكربت. استُخدم Ubuntu لأن Claude Code وCodex وPlaywright وDocling وPaddle وOllama
تحتاج glibc ولا تعمل على Termux الأصلي (bionic). الخادم يبقى على `127.0.0.1` فقط، بنفس نموذج الرمز (token) والأصل (Origin).

## 3) ما الذي يختلف على الهاتف (بصراحة)
| الوحدة | على الهاتف |
|---|---|
| ChatGPT / Claude / Codex / OpenCode / Ollama / Qwen | نفس العمل (CLI داخل Ubuntu). Ollama على المعالج فقط: استعمل نماذج صغيرة. |
| Scan Studio (OpenCV, QR, بياض, PDF, Tesseract عربي/فرنسي) | نفس الكود. التصوير مباشرة من واجهة Scan Studio (كاميرا/معرض). |
| Docling / PaddleOCR | اختياري `--heavy`؛ بطيء وثقيل، وPaddle غير مضمون على arm64. |
| Playwright (لقطات الموقع) | يعمل بـ `--no-sandbox` داخل proot؛ أبطأ. |
| Sync PC ↔ Android (جسر USB/ADB) | معطّل عمدًا: الهاتف هو الجهاز نفسه. |
| لقطة شاشة أندرويد عبر ADB | تحتاج ADB لاسلكي (Wireless debugging) وغير مفعّلة افتراضيًا. |
| "فتح الطرفية" على ويندوز (`launch`) | كود ميت أصلًا في النسخة الأصلية. |
| الأداء | أبطأ من الحاسوب؛ `termux-wake-lock` يمنع النوم. أوقف توفير الطاقة عن Termux. |

**لم يُختبر على هاتف فعلي** — لا أملك جهازًا هنا. اختُبر السكربت المعدّل على لينكس (نفس مسار POSIX): الخادم، كل نقاط API، الواجهة في Chromium، مسح ورقة تجريبية، وإيقاف العمليات. سكربتات التثبيت فُحص تركيبها فقط (`bash -n`).

## 4) الأخطاء التي وُجدت وأُصلحت (V5.2.0)
1. **تعطّل عند ترويسة غير ASCII**: `secrets.compare_digest` يرمي `TypeError` ← أُصلح عبر مقارنة بايتات (`tok_ok`).
2. **نقاط GET بلا رمز**: `/api/jobs, /api/job, /api/queue, /api/state, /api/commands, /api/thread, /api/workflows, /api/skills, /api/skill-audit, /api/captures` كانت تُعيد مخرجات الجلسات دون رمز ← أصبحت تتطلبه (وعُدّلت الواجهة لإرساله).
3. **فشل كشف العلامات الأربع** عندما تكون الخلفية (الطاولة) أغمق من الورقة: `RETR_EXTERNAL` يتجاهل العلامات المتداخلة (اختُبر: 0 علامة ← الآن تُكتشف).
4. **إيقاف الجلسة على لينكس/أندرويد** كان يقتل العملية الأم فقط ويترك أبناءها ← مجموعة عمليات + `SIGKILL` احتياطي.
5. **أخطاء `KeyError`/`RuntimeError`** في POST كانت تقطع الاتصال بلا رد JSON ← تُعاد 400 برسالة.
6. **`Host: localhost`** كان يُرفض بـ 403 ← يُقبل (مع Origin المطابق).
7. على لينكس/أندرويد لم يكن مؤشرا CPU وRAM يعملان ← قراءة `/proc`.

## 5) ملاحظات لم أعدّلها (قرارك)
- `SCAN_LOCK` يبقى محجوزًا حتى 100 ثانية أثناء معالجة صورة، فتتجمّد واجهة Scan لحظيًا.
- `written=='result'` يعطي نصف الدرجة وقد ينتج 0.125 (ليس مضاعف 0.25) عند max=0.25.
- مهلة الجلسة 20 دقيقة ثابتة، و`launch()` كود ميت، و`COORD_PROGRAM` يحمل مسارات ويندوز ثابتة.
- أي عملية محلية على نفس الجهاز تستطيع قراءة `/capture/<id>.png` (المعرّف عشوائي 128 بت).

## 6) ميزات مقترحة (حسب الأولوية)
1. **PWA + اتصال LAN اختياري محمي برمز**: تثبيت الصفحة كتطبيق ومشاركة اللوحة بين الحاسوب والهاتف.
2. **كاميرا مباشرة في Scan Studio** مع معاينة الإطارات الأربعة وتحذير الضوء/الظل قبل الالتقاط.
3. **مسح دفعي** (عدة أوراق في جلسة واحدة) مع ترقيم تلقائي لقائمة الإعادة.
4. **حفظ احتياطي مشفّر** لمجلد Command-Center-Sessions (zip + كلمة سر) ومزامنة اختيارية.
5. **إشعارات** (`termux-notification`) عند انتهاء جلسة أو طابور.
6. **اختبارات آلية** للكود (pytest): scan_qr، scan_grade، الطابور، قفل الجلسات.
7. **سجل تدقيق موحّد** وتصدير تقرير HTML/PDF للتدرج والقبول.
8. **تقسيم الملف** إلى وحدات (server / scan / jobs / ui) بدل ملف 300 ك.ب بسطر واحد للواجهة.
9. **وضع بدون اتصال**: نماذج Ollama + فحص OCR محلي فقط عند انقطاع الإنترنت.
