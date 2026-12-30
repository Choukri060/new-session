# تثبيت أدوات الذكاء الاصطناعي لـ MathSpace Studio

> **لم يُختبر شيء من هذه الأوامر على ويندوز أو هاتف حقيقي** (لا أملك جهازًا). وجود حزم npm الثلاث في السجل تأكدتُ منه اليوم (`@anthropic-ai/claude-code` 2.1.337، `@openai/codex` 0.175.0، `opencode-ai` 1.19.6) — هذا يثبت وجود الحزمة فقط لا نجاح التثبيت على جهازك. معرّفات winget تحتاج تحققًا (`winget search …`).
> لا تضع مفاتيح API في أي ملف أو أمر هنا. تسجيل الدخول يتم تفاعليًا في الأدوات نفسها.

## أ) ويندوز (PowerShell)
السكربت `INSTALL-AI-TOOLS-WINDOWS.ps1` **يثبّت الناقص فقط** وافتراضيًا يعرض ما ينقص دون تثبيت:
```powershell
.\INSTALL-AI-TOOLS-WINDOWS.ps1                 # محاكاة: يعرض [OK] / [MANQUE]
.\INSTALL-AI-TOOLS-WINDOWS.ps1 -Apply          # يثبّت الناقص فقط
.\INSTALL-AI-TOOLS-WINDOWS.ps1 -Apply -WithOllama -Model qwen2.5:3b -WithPythonEnvs   # + Ollama ونموذج + venv-math-test
```
أو يدويًا (كتلة أوامر):
```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id OpenJS.NodeJS.LTS -e
# افتح PowerShell جديدًا ليظهر node/npm في PATH، ثم:
npm install -g @anthropic-ai/claude-code @openai/codex opencode-ai
winget install --id Google.PlatformTools -e          # adb
winget install --id UB-Mannheim.TesseractOCR -e      # OCR (أضف بيانات ara/fra عند التثبيت)
winget install --id Ollama.Ollama -e ; ollama pull qwen2.5:3b     # اختياري
```
تسجيل الدخول (مرة واحدة، تفاعلي): `claude` ثم اتبع الدخول · `codex login` · `opencode auth login`.
**ChatGPT** بلا CLI: إما رابط المحادثة داخل Studio، أو API بمتغيّرين تضبطهما أنت: `MATHSPACE_OPENAI_API_KEY` و`MATHSPACE_OPENAI_MODEL` (اشتراك Plus ≠ مفتاح API).

## ب) أندرويد — Termux (وضع Mobile Light)
Light = git + Python + OpenCV/Pillow/SymPy/QR + Tesseract + adb + Node + CLIs الثلاثة. **بدون** Ollama ولا Chromium ولا Docling/Paddle (اختيارية).
```bash
# F-Droid: ثبّت Termux و Termux:API. ثم في Termux:
termux-setup-storage
cp -r ~/storage/downloads/mathspace-v530 ~/ && cd ~/mathspace-v530
bash install-termux.sh --repo=<رابط مستودعك>        # Light (افتراضي)
# اختياري، أضف ما تحتاجه فقط:
#   --ollama  أو  --model=qwen2.5:1.5b     نماذج محلية على المعالج
#   --browser                               Chromium لالتقاط الموقع
#   --heavy                                 Docling + PaddleOCR (5–8 جيجابايت)
mathspace-shell                                      # طرفية Ubuntu: سجّل الدخول
  claude        # ثم
  codex login
  exit
mathspace-start                                      # يفتح http://127.0.0.1:8767/  (وصفحة المشاريع: /projects)
```
السبب في proot Ubuntu: أدوات Claude/Codex/OpenCode حزم أصلية glibc لا تعمل على Termux الأصلي.

## ج) التحقق بعد التثبيت (الحالة الحقيقية)
`claude --version` · `codex --version` · `opencode --version` · `ollama list` · `tesseract --version` · `adb version`.
شريط الأدوات في Studio يعرض «موجود/نسخة» فقط؛ **المصادقة لا تُعتبر ناجحة** حتى تجري جلسة اختبار فعلية (هذا بند MS-10، غير منجز بعد).
