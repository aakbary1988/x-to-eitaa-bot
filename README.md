# ربات انتقال خودکار توییت به کانال ایتا

این ربات به‌صورت خودکار توییت‌های **پربازدید و روزمره** را از X (توییتر) پیدا می‌کند،
محتوای **سیاسی و جنسی/غیراخلاقی** را حذف می‌کند، متن را **به فارسی ترجمه** می‌کند و
همراه با **عکس‌ها** در کانال ایتا منتشر می‌کند. رشته‌توییت‌ها هم به‌صورت یک پست یکپارچه
منتشر می‌شوند.

- ارسال به ایتا: API رایگان [ایتایار](https://eitaayar.ir) (`sendMessage` / `sendFile`)
- خواندن X: کتابخانه [twifork](https://pypi.org/project/twifork/) (نسخه نگهداری‌شده‌ی twikit) با کوکی اکانت (بدون کلید پولی)
- سردبیر هوشمند و ترجمه: Gemini (سطح رایگان)
- اجرا: GitHub Actions هر ۳ ساعت + تریگر دقیق از cron-job.org

---

## ۰) پیش‌نیازها (۴ چیز)

| مورد | از کجا |
|---|---|
| `EITAA_TOKEN` | eitaayar.ir → بخش API |
| `EITAA_CHAT_ID` | آیدی کانال ایتا **بدون @** |
| `X_COOKIES` | خروجی JSON افزونه Cookie-Editor در x.com |
| `GEMINI_API_KEY` | aistudio.google.com → Get API key |

> پیشنهاد جدی: دو روز اول `EITAA_CHAT_ID` را روی یک **کانال خصوصی آزمایشی** بگذارید تا
> خروجی فیلتر و ترجمه را ببینید، بعد آیدی کانال اصلی را جایگزین کنید.

---

## ۱) کانال ایتا و توکن ایتایار

1. وارد [eitaayar.ir](https://eitaayar.ir) شوید و ثبت‌نام کنید.
2. در بخش **API** توکن را کپی کنید → این می‌شود `EITAA_TOKEN`.
3. ربات ایتایار (`@sender`) را به کانال اضافه و **ادمین** کنید (بدون این کار ارسال ممکن نیست).
4. آیدی کانال را از بخش «کانال‌ها» در ایتایار بردارید → `EITAA_CHAT_ID` (بدون `@`).
5. تست سریع توکن (اختیاری، در مرورگر):
   `https://eitaayar.ir/api/TOKEN/getMe` → باید `"ok": true` بدهد.

---

## ۲) کوکی اکانت X (مهم‌ترین گام)

1. در کروم/اج با یک **اکانت فرعی X** وارد `x.com` شوید (اکانت اصلی نباشد).
2. افزونه **Cookie-Editor** را نصب کنید.
3. در صفحه `x.com` روی آیکون افزونه → **Export → Export as JSON**.
4. کل متن JSON را کپی کنید → این می‌شود `X_COOKIES`.

نکات:
- اگر در ایران هستید، برای گرفتن کوکی به فیلترشکن نیاز دارید.
- کوکی‌ها معمولاً چند هفته تا چند ماه کار می‌کنند؛ اگر ربات خطای **401** داد، همین مرحله را تکرار کنید.
- هرگز رمز اکانت را جایی وارد نکنید؛ فقط کوکی.

---

## ۳) کلید Gemini (سردبیر هوشمند + ترجمه)

1. با فیلترشکن وارد [aistudio.google.com](https://aistudio.google.com) شوید.
2. **Get API key → Create API key** و کپی کنید → `GEMINI_API_KEY`.

بدون این کلید، ربات برای حفظ امنیت کانال **هیچ چیز منتشر نمی‌کند**.
(اگر واقعاً نمی‌خواهید از هوش مصنوعی استفاده کنید، متغیر `ALLOW_WITHOUT_AI=true` را
تنظیم کنید؛ ولی فیلتر سیاسی/جنسی آن‌وقت فقط با لیست کلمات است و **توصیه نمی‌شود**.)

---

## ۴) ساخت مخزن در گیت‌هاب

روش الف (خط فرمان، اگر `gh` نصب و لاگین است):

```bash
gh repo create x-to-eitaa-bot --private --source . --remote origin --push
```

روش ب (وب): در گیت‌هاب **New repository** → نام `x-to-eitaa-bot` → **Private** →
بدون README → Create. بعد فایل‌های این پوشه را آپلود کنید:

```
main.py
requirements.txt
sent_tweets.json
.gitignore
.env.example
run_local.bat
README.md
.github/workflows/bot.yml
```

> نکته اسم پوشه: در وب گیت‌هاب برای ساختن `.github/workflows/bot.yml` لازم نیست مسیر را
> دستی تایپ کنید؛ از تب **Actions → set up a workflow yourself** استفاده کنید، یا از
> خط فرمان push کنید. در ویندوز هم پوشه `.github` را با نام `.github.` بسازید
> (ویندوز نقطه آخر را حذف می‌کند).

---

## ۵) ثبت Secretها

در مخزن: **Settings → Secrets and variables → Actions → New repository secret**

| نام | مقدار |
|---|---|
| `EITAA_TOKEN` | توکن ایتایار |
| `EITAA_CHAT_ID` | آیدی کانال بدون @ |
| `X_COOKIES` | کل JSON کوکی‌ها |
| `GEMINI_API_KEY` | کلید Gemini |

اختیاری (در تب **Variables**، نه Secrets):

| نام | پیش‌فرض | توضیح |
|---|---|---|
| `CHANNEL_FOOTER` | خالی | امضای پایین هر پست، مثل `\n\n🆔 @MyChannel` |
| `MAX_POSTS_PER_RUN` | `3` | سقف پست در هر اجرا |
| `TARGET_ACCOUNTS` | خالی | اگر پر شود، به‌جای جستجو فقط همین اکانت‌ها رصد می‌شوند (با کاما) |
| `GEMINI_MODEL` | `gemini-3.6-flash` | مدل ترجمه/فیلتر (اگر شلوغ بود، مدل‌های بعدی خودکار امتحان می‌شوند) |

---

## ۶) مجوز نوشتن برای Actions

**Settings → Actions → General → Workflow permissions** →
**Read and write permissions** → Save.

بدون این تیک، فایل `sent_tweets.json` ذخیره نمی‌شود و پست‌ها **تکراری** می‌شوند.

---

## ۷) اولین اجرای دستی

**Actions → X to Eitaa Bot → Run workflow**

- اگر `✅ منتشر شد` دیدید: پست در کانال نشسته است.
- اگر `🚫 ...` دیدید: فیلتر کار می‌کند و دلیلش در لاگ نوشته شده.
- اگر `⛔ کوکی X معتبر نیست (401)`: کوکی را دوباره Export کنید.
- اگر `⛔ ... (403)`: آی‌پی گیت‌هاب توسط X مسدود شده؛ راه‌حل در بخش عیب‌یابی.

---

## ۸) اجرای دقیق هر ۳ ساعت (رفع تأخیر گیت‌هاب)

زمان‌بندی داخلی گیت‌هاب همیشه دقیق نیست. یک تریگر خارجی رایگان بگذارید:

1. گیت‌هاب → **Settings → Developer settings → Personal access tokens → Fine-grained tokens**
   → توکن فقط برای همین مخزن با مجوز **Actions: Read and write**.
2. در [cron-job.org](https://cron-job.org) ثبت‌نام و **Create cronjob**:
   - URL:
     `https://api.github.com/repos/USERNAME/REPO/actions/workflows/bot.yml/dispatches`
   - Schedule: **Every 3 hours**
   - Advanced → Method: `POST`
   - Headers:
     - `Authorization: Bearer <TOKEN>`
     - `Accept: application/vnd.github+json`
   - Body: `{"ref":"main"}`
3. **Test run** → کد `204` یعنی موفق.

> زمان‌بندی داخلی `23 */3 * * *` هم به‌عنوان پشتیبان باقی می‌ماند.

---

## تنظیمات محتوایی

| متغیر | پیش‌فرض | کار |
|---|---|---|
| `MAX_POSTS_PER_RUN` | `3` | چند پست در هر نوبت |
| `LOOKBACK_DAYS` | `2` | فقط توییت‌های چند روز اخیر |
| `SEARCH_QUERIES` | دو کوئری پیش‌فرض | JSON آرایه‌ای از `{query, min_likes}` |
| `MAX_THREAD_TWEETS` | `12` | حداکثر بخش رشته‌توییت |
| `MAX_PHOTOS_PER_POST` | `4` | حداکثر عکس هر پست |
| `INCLUDE_REPLIES` | `false` | ارسال پاسخ‌های تکی |
| `SKIP_QUOTES` | `true` | رد کوت‌توییت‌ها |
| `MIN_TEXT_CHARS_NO_PHOTO` | `80` | حداقل طول متن برای پست بدون عکس |
| `MIN_TEXT_CHARS_WITH_PHOTO` | `15` | حداقل طول متن برای پست عکس‌دار |

مثال سفارشی‌سازی جستجو (فقط فارسی، بدون بخش انگلیسی):

```json
[{"query":"lang:fa min_faves:500 filter:safe -filter:replies -filter:retweets","min_likes":500}]
```

---

## تست روی سیستم شخصی

```bat
py -3.11 -m venv .venv
.venv\Scripts\pip install -r requirements.txt

set X_COOKIES=<json>
set GEMINI_API_KEY=<key>
set EITAA_TOKEN=<token>
set EITAA_CHAT_ID=<chat_id>
set X_PROXY=http://127.0.0.1:10809

python main.py --dry-run
```

- `--dry-run`: هیچ پیامی به ایتا نمی‌رود، فقط متن نهایی چاپ می‌شود.
- `--test-eitaa`: یک پیام تست می‌فرستد و نشان می‌دهد `chat_id` واقعاً «کانال» است یا نه.
- `--loop 1800`: اجرای مداوم هر ۳۰ دقیقه (روی سیستم خودتان).
- `--selftest`: تست‌های آفلاین فیلترها.

---

## عیب‌یابی

| خطا | علت | راه‌حل |
|---|---|---|
| `401 Unauthorized` | کوکی X منقضی | Export مجدد کوکی |
| `403 Forbidden` | IP سرور (گیت‌هاب) مسدود یا اکانت محدود | اکانت فرعی دیگر، یا اجرا روی سیستم خودتان با `X_PROXY` |
| `429 Too Many Requests` | سقف جستجوی X | فاصله اجراها را بیشتر کنید (۴–۶ ساعت) |
| `⛔ GEMINI_API_KEY ...` | کلید تنظیم نشده | Secret را اضافه کنید |
| `خطای API گوگل (429)` | سهمیه رایگان Gemini | یک ساعت بعد یا مدل `gemini-3.1-flash-lite` |
| `ارسال ... ناموفق: chat not found` | ربات ادمین نیست / آیدی غلط | ربات را ادمین کنید |
| پست‌ها تکراری می‌شوند | مجوز Actions فقط Read | بخش ۶ |
| هیچ پستی نمی‌رود | همه رد می‌شوند | `MAX_POSTS_PER_RUN`/`min_faves` را کم کنید و لاگ دلیل رد را ببینید |

---

## نکات مهم

- این ربات فقط **متن و عکس** می‌فرستد؛ ویدیو و گیف عمداً ارسال نمی‌شوند.
- محتوای سیاسی و جنسی به‌صورت دولایه (لیست کلمات + سردبیر Gemini) فیلتر می‌شود؛
  سردبیر در صورت شک، پست را رد می‌کند.
- کانال شما مسئول محتوای منتشرشده است؛ دو روز اول را با کانال آزمایشی کار کنید.
- رعایت حق نشر: منبع هر پست (`x.com/i/status/...`) در لاگ ذخیره می‌شود و در صورت
  نیاز می‌توانید خط `source_line` را به متن پست اضافه کنید.
