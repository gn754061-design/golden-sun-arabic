![Golden Sun — Arabic Localization Banner](screenshots/repo_banner.png)

# Golden Sun (GBA) — Arabic Localization (تعريب الشمس الذهبية)

[![Release v1.0.0](https://img.shields.io/badge/Download_BPS_Patch-v1.0.0-D4A017?style=for-the-badge&logo=github)](https://github.com/gn754061-design/golden-sun-arabic/releases/tag/v1.0.0)
[![Platform](https://img.shields.io/badge/Platform-Game_Boy_Advance-4B3B99?style=for-the-badge)](docs/TECHNICAL_NOTES.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-2E8B57?style=for-the-badge)](LICENSE)

تعريب عربي متكامل وهندسة عكسية للعبة **Golden Sun (الجزء الأول — 2001)** لجهاز **Game Boy Advance (GBA)**، مبني وفق مسار بوابات التحقق (`G0–G5`)، يتضمن ترجمة كاملة للحوارات والنصوص (**10,701** سلسلة مترجمة من أصل **10,722** بتحقق عكسي **100%**)، خط **Rooyin** العربي المتصل مع جدول عروض **VWF** وضغط **Huffman**، ورقعة **BPS1** قانونية مدمجة ومضغوطة (`220 KB`) جاهزة للتطبيق المباشر.

> **⬇️ التحميل المباشر للباتش / Direct Patch Download:**
> - من صفحة الإصدارات: **[Golden Sun Arabic Patch `v1.0.0` (golden_sun_ar.bps)](https://github.com/gn754061-design/golden-sun-arabic/releases/download/v1.0.0/golden_sun_ar.bps)**
> - أو من داخل المستودع مباشرة: [patch/golden_sun_ar.bps](patch/golden_sun_ar.bps)

Comprehensive Arabic fan localization for *Golden Sun* (`AGSE`, USA/Europe, Game Boy Advance) following verified `G0–G5` localization gates: full RTL contextual shaping & modified Huffman re-encoding (`10,722 / 10,722` round-trip verified), connected **Rooyin** Arabic pixel font + VWF width table, automated **mGBA** visual QA, and a compact spec-compliant **BPS1** delta patch (`225,328` bytes).

---

## 📸 معاينات حية من داخل اللعبة / Live In-Game Screenshots (mGBA)

| المشهد الافتتاحي 1 (Opening Prompt) | المشهد الافتتاحي 2 (Wake-Up Call) |
|:---:|:---:|
| <img src="screenshots/01_intro_wakeup.png" width="420" alt="إسحاق استيقظ" /><br><sub>**بداية القصة:** «إسحاق استيقظ!» بخط عربي متصل واضح واتجاه RTL سليم</sub> | <img src="screenshots/02_intro_please.png" width="420" alt="من فضلك استيقظ" /><br><sub>**استكمال المقدمة:** «من فضلك، استيقظ!» بترقيم عربي سليم وعرض VWF متزن</sub> |

| حوار دورا وإسحاق 1 (Bedroom Dialogue) | حوار دورا وإسحاق 2 (Story Dialogue) |
|:---:|:---:|
| <img src="screenshots/03_dialogue_dora_1.png" width="420" alt="حوار دورا وإسحاق" /><br><sub>**مربعات الحوار:** ظهور اسم «إسحاق» المتغير ديناميكياً داخل الجملة العربية</sub> | <img src="screenshots/04_dialogue_dora_2.png" width="420" alt="حوار القصة بالعربية" /><br><sub>**التفاف الأسطر:** عرض متناسق داخل صندوق الحوار بدون تداخل أو قص</sub> |

---

## 🌟 مميزات المشروع / Project Highlights

1. **خط عربي متصل مع جدول عروض VWF (`0x031E24` + `0x0370D4`):**
   - جليفات عربية سياقية متصلة مبنية على خط **Rooyin** البكسلي، مع حماية الصف 0 (حقل العرض الداخلي للمحرك) وتوسيع حد العارض (`0x0155F0`: `E35C006F → E35C00DF`).
   - تفادي الرموز المحجوزة داخلياً (`0xDE`/`0xDF`) ونقل «ة» إلى خانات آمنة لمنع ظهور رموز خاطئة.
2. **محرك تشكيل واتجاه RTL وإعادة ضغط Huffman (`10,722 / 10,722`):**
   - حماية كاملة لجميع أكواد التحكم الثنائية والهيكلية (`{01}`, `{02}`, `{03}`, `{11}{01}`, `{12}{01}`, `{14}{01}`, `{1E}`) وعلامات الترقيم العربية (`،` و`؟`).
   - توسيع نظيف للروم (`8 MB → 32 MB`) لنقل كتل النصوص المضغوطة بأمان دون المساس ببيانات المحرك الأصلية.
3. **باتش BPS1 مدمج ومضغوط (`220 KB` فقط):**
   - تطبيق ضغط RLE عبر `TargetCopy` لمنطقة التوسعة (`0xFF`) مما قلّص حجم الباتش من `25.17 MB` إلى **`225,328` بايت فقط** مع مطابقة تامة 100% بت-ببت (`SHA-256` مطابق).

---

## ✅ بوابات التحقق / Verification Gates (`G0–G5`)

| البوابة | المعيار | الحالة | الدليل |
|---|---|---|---|
| **G0** | مطابقة بصمة الروم الأساسي | ✅ Verified | `python scripts/verify_base.py` → `exit 0` (`SHA-1: 5c4695205413df7db52b9a184815a07783999971`) |
| **G1** | فك وإعادة ضغط النصوص | ✅ Verified | `10,722 / 10,722` سلسلة بتحقق عكسي `0` اختلاف |
| **G2** | الخط العربي وVWF وRTL | ✅ Verified | عرض متصل واتجاه سليم في لقطات `mGBA` أعلاه |
| **G3** | القاموس الاصطلاحي الموحّد | ✅ Verified | [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| **G4** | الحقن والإقلاع والاستقرار | ✅ Verified | إقلاع نظيف وتشغيل المشاهد والحوارات داخل `mGBA` |
| **G5** | مطابقة باتش BPS على نسخة نظيفة | ✅ Verified | تطبيق `patch/golden_sun_ar.bps` يعطي `SHA-256` مطابقاً 100% |

---

## 🎯 دليل تطبيق الباتش / Patching Guide

الرقعة بصيغة **BPS1 (Beat Patch System)** القياسية وتحتوي حصراً على الفروقات الثنائية دون أي ملفات محمية بحقوق النشر.

### 1. بيانات الروم الأصلي النظيف (Base ROM — USA, Europe)
- **الملف:** `Golden Sun (USA, Europe).gba` (Game Code: `AGSE`)
- **الحجم:** `8,388,608` بايت (8 MB)
- **CRC-32:** `E1FB68E8`
- **SHA-1:** `5c4695205413df7db52b9a184815a07783999971`
- **SHA-256:** `c14f1151897e8d73f25ffdd67e21eebb6dc57973ff2458872ee89fa9060aaca1`

### 2. خطوات التطبيق
1. استخدم **Floating IPS (FLIPS)** أو **Rom Patcher JS** (في المتصفح) أو أداة المشروع:
   ```bash
   # التحقق من الروم الأساسي (Gate G0)
   python scripts/verify_base.py --rom "roms/base/Golden Sun (USA, Europe).gba"

   # تطبيق الباتش والتحقق التلقائي من CRC32 (Gate G5)
   python tools/bps_tool.py apply \
     --base "roms/base/Golden Sun (USA, Europe).gba" \
     --patch patch/golden_sun_ar.bps \
     --out build/GoldenSun_Arabic_v1.0.0.gba
   ```
2. بصمة الروم المعرّب الناتج (انظر [checksums.sha256](checksums.sha256)):
   - **الحجم:** `33,554,432` بايت (32 MB)
   - **CRC-32:** `A84F2821`
   - **SHA-1:** `0af9e040f77ce777f45955b89edebb89827dcc91`
   - **SHA-256:** `851d817a6a1e68d15727b43ced55f6fecf518fc506aa06417e6d944e3738049c`

---

## 🛠️ هيكلية المستودع / Repository Layout

```text
golden-sun-arabic/
├── docs/
│   ├── GLOSSARY.md            # المسرد الاصطلاحي الموحّد للشخصيات والمواقع والمصطلحات
│   └── TECHNICAL_NOTES.md     # التوثيق التقني (العناوين، الترميز، وبوابات G0–G5)
├── font/
│   └── Rooyin-OFL.txt         # رخصة SIL Open Font License 1.1 لخط Rooyin البكسلي
├── patch/
│   └── golden_sun_ar.bps      # رقعة BPS1 القياسية المدمجة (220 KB) المتحقّق منها
├── screenshots/
│   ├── repo_banner.png        # صورة الغلاف الرسمية للمستودع (1280×640 PNG)
│   └── 01..04_*.png           # لقطات شاشة حية من محاكي mGBA
├── scripts/
│   ├── verify_base.py         # بوابة G0: التحقق الإلزامي من بصمة الروم الأساسي
│   └── prepare_arabic.py      # تشكيل/RTL مع حماية أكواد التحكم وترميز UTF-8 آمن
├── tools/
│   ├── bps_tool.py            # إنشاء وتطبيق والتحقق من باتشات BPS1 مع ضغط RLE
│   └── capture_gs_shots.py    # أتمتة التقاط لقطات الفحص البصري في mGBA
├── .gitignore                 # استبعاد build/ وroms/ وكل الملفات الثنائية المحمية
├── checksums.sha256           # بصمات SHA-256 المعتمدة للروم الأساسي والباتش والناتج
├── gba-localization.json      # إعدادات المشروع وبصمات التحقق المثبتة
├── LICENSE                    # رخصة MIT للأدوات والتوثيق
├── README.md
└── requirements.txt           # متطلبات بايثون
```

---

## ⚖️ إخلاء مسؤولية قانوني / Legal Disclaimer

هذا المشروع عبارة عن عمل تعريب غير تجاري ومفتوح المصدر موجّه لهواة ومجتمع ألعاب الريترو.
**المستودع لا يحتوي على أي ملفات ROM أو BIOS أو أدوات طرف ثالث أو نصوص أو خطوط ثنائية محمية بحقوق النشر.**
جميع الحقوق والعلامات التجارية للعبة *Golden Sun* مملوكة لشركتي **Nintendo** و **Camelot Software Planning**. لاستخدام الباتش يجب أن تمتلك نسختك القانونية الأصلية من اللعبة.

---

## 📜 الترخيص / License

- جميع السكربتات والأدوات والتوثيق في هذا المستودع مرخصة تحت رخصة **MIT License** (انظر [LICENSE](LICENSE)).
- أصول خط **Rooyin** البكسلي مرخصة تحت رخصة **SIL Open Font License 1.1** (انظر [font/Rooyin-OFL.txt](font/Rooyin-OFL.txt)).
