# مرجع فرمان‌ها

در ریشهٔ پروژه اجرا کن. `brain --version` نسخهٔ ابزار و `brain --help` فهرست فرمان‌ها را نشان می‌دهد. برای جزئیات هر فرمان به انتهای آن `--help` اضافه کن. براکت‌ها بخش اختیاری و آکولادها انتخاب یکی از مقادیر را نشان می‌دهند.

- [نصب و ارتقا](INSTALL.md) · [مثال‌های ثبت و تحویل](GUIDE.md) · [نمایشگر و ورودی تطبیق](VIEWER.md)
- `--scope core` برای هسته و `--scope WS-0001` برای فعالیت ثبت‌شده است. اگر شاخه ناشناخته است دامنه را صریح بده. `--all` فقط داده‌های موجود در همین نسخهٔ محلی را می‌بیند.
- در ثبت سند، `--actor` نام ثبت‌کننده، `--date` تاریخ به شکل YYYY-MM-DD و `--body -` خواندن متن از ورودی استاندارد است. برای چند رابطه یا موضوع، گزینه‌ها را تکرار کن. نمونهٔ رابطه `--link source=DM-SES-0001` است.
- برای دیدن نقشه از `brain viewer --demo` در پروژهٔ آماده استفاده کن. برای جست‌وجوی متن پیام‌ها و مقایسهٔ دو مسیر، نمایشگر را بدون demo باز کن.
- نمونهٔ خروجی خصوصی در پوستهٔ یونیکس `brain chat export --all > ../chat.json` است. پیش از اجرا مسیر تازه و مجوز خواندن را بررسی کن.

<!-- CLI -->
### `brain publish`

فهرست فایل‌های مجاز را با --dry-run ببین. با --audit بررسی کن و با --export خروجی تازه و مستقل بساز.

```text
brain publish [-h] (--dry-run | --audit | --export EXPORT)
```

### `brain handoff`

مسئول نوشتن فعالیت را با claim تعیین کن. برای تحویل با offer مقصد و کار بعد و با accept شناسهٔ کامیت و نقطهٔ ثبت را بده. status وضعیت را نمایش می‌دهد.

```text
brain handoff [-h] [--scope SCOPE] [--to TO] [--next NEXT] [--sha SHA] [--checkpoint CHECKPOINT] {status,claim,offer,accept}
```

### `brain recover`

برای بررسی عملیات ناتمام، دامنهٔ همان فعالیت را بده. پیش‌فرض پیش‌نمایش است. پس از بررسی با --apply وضعیت را از آخرین CP معتبر بازسازی کن.

```text
brain recover [-h] [--scope SCOPE] [--dry-run | --apply]
```

### `brain init`

برای نگهداری محلی --memory local و برای اشتراک --memory git بده. یک بار در ریشهٔ پروژهٔ تازه اجرا کن. پیشوند شناسه‌ها را پیش از ثبت نخستین سند انتخاب کن.

```text
brain init [-h] [--memory {local,git}] --name NAME --prefix PREFIX
```

### `brain profile`

با profile add راهنمای تخصصی را به تنظیمات پروژه اضافه کن. چند پروفایل می‌توانند هم‌زمان فعال باشند.

```text
brain profile [-h] {add} {software,scientific,multi-agent,product,business,personal}
```

### `brain workstream`

شناسه‌ای مثل WS-0001 را به شاخهٔ جاری یا نام مشخص وصل کن. مبنا باید در Git قابل بازیابی باشد. شاخه را ابتدا با Git بساز.

```text
brain workstream [-h] [--branch BRANCH] --base BASE id
```

### `brain resume`

وضعیت، نقطهٔ ثبت و درخواست‌های ناتمام را هنگام ورود به پروژه بخوان.

```text
brain resume [-h] [--scope SCOPE]
```

### `brain search`

عبارت یا شناسه را در اسناد جست‌وجو کن. برای بررسی همهٔ فعالیت‌ها از --all استفاده کن.

```text
brain search [-h] [--scope SCOPE] [--all] term
```

### `brain show`

متن سند و ارجاع‌های ورودی آن را با شناسهٔ کامل بخوان.

```text
brain show [-h] [--scope SCOPE] id
```

### `brain route`

مسیر راهنماهای عامل را به ترتیب اجرا چاپ می‌کند. رویدادها عبارت‌اند از bootstrap، message، request، choice، hypothesis، trial، branch، upgrade، context، milestone، transfer، reply.

```text
brain route [-h] [EVENT ...]
```

### `brain turn start`

پیش از اقدام، درخواست را ثبت کن. شناسهٔ SES چاپ‌شده را برای بستن نوبت نگه دار.

```text
brain turn start [-h] --actor ACTOR --title TITLE --body BODY [--link LINK] [--date DATE] [--scope SCOPE]
```

### `brain turn finish`

شناسهٔ SES همان دامنه را به همراه نتیجه، محدودیت‌ها و اقدام بعد بده. پاسخ DISC به درخواست متصل می‌شود.

```text
brain turn finish [-h] --actor ACTOR --title TITLE --body BODY [--link LINK] [--date DATE] [--scope SCOPE] request
```

### `brain record`

نوع سند را بعد از record بنویس. وضعیت پیش‌فرض recorded است. پیشنهاد را با proposed ثبت کن و منبعش را پیوند بده.

```text
brain record [-h] [--scope SCOPE] --title TITLE --body BODY --actor ACTOR [--date DATE] [--status {recorded,proposed,accepted,open,closed,perspective,hypothesis,derived,simulated,observed,reproduced,disputed,inconclusive,refuted}] [--link LINK] [--topic TOPIC] {DEC,SES,IDE,HYP,FND,EXP,EVD,QUE,COR,REF,TSK,CONF,FAIL,DISC}
```

### `brain checkpoint`

با checkpoint create نتیجهٔ قابل بازیابی، شاهد آزمون و گام بعد را در CP ثبت کن.

```text
brain checkpoint [-h] [--scope SCOPE] --title TITLE --body BODY --actor ACTOR [--date DATE] [--status {recorded,proposed,accepted,open,closed,perspective,hypothesis,derived,simulated,observed,reproduced,disputed,inconclusive,refuted}] [--link LINK] [--topic TOPIC] {create}
```

### `brain chat add`

هر پیام را با نقش، ترد و شناسهٔ سند ثبت کن. متن را از ورودی استاندارد می‌خواند. برای پاسخ، والد را بده. منشأ و خلاصه الزامی‌اند.

```text
brain chat add [-h] [--scope SCOPE] [--id ID] --thread THREAD --role {user,assistant} --event {root,reply,continue,fork,unknown} --mode {verbatim,redacted,summary,draft} [--parent PARENT] --record RECORD --summary SUMMARY [--body BODY] --origin ORIGIN
```

### `brain chat match`

فایل JSON زمینه را از ورودی استاندارد بخوان. ابتدا نتیجه را بررسی کن. برای ذخیرهٔ تطبیق معتبر با --apply، سند، خلاصه و منشأ لازم است.

```text
brain chat match [-h] [--scope SCOPE] [--apply] [--record RECORD] [--summary SUMMARY] [--origin ORIGIN] [--mode {verbatim,redacted,summary,draft}]
```

### `brain chat export`

آرشیو JSON را روی خروجی استاندارد می‌نویسد. آن را به مسیر خصوصی خارج از مخزن هدایت کن.

```text
brain chat export [-h] [--all | --scope SCOPE]
```

### `brain viewer`

نقشهٔ محلی را در مرورگر باز کن. برای نمونه از --demo و برای ذخیره بدون باز شدن از --no-open و نام فایل تازه استفاده کن.

```text
brain viewer [-h] [--scope SCOPE | --all | --demo] [--output OUTPUT] [--no-open]
```

### `brain doctor`

درخواست‌های ناتمام، موضوع تصمیم‌های نیازمند بازبینی، پروفایل‌ها و وضعیت Git را بررسی کن.

```text
brain doctor [-h]
```

### `brain validate`

ساختار و ارجاع‌ها را بررسی کن. با --closed نوبت ناتمام هم باعث شکست بررسی می‌شود.

```text
brain validate [-h] [--closed]
```

### `brain index`

نمایه‌های محلی را از اصل اسناد بازسازی کن. تغییر دستی نمایه‌ها در بازسازی از بین می‌رود.

```text
brain index [-h]
```

### `brain upgrade`

ابتدا پیش‌نمایش بگیر. پس از تهیهٔ پشتیبان و بررسی اختلاف‌ها با --apply تغییرات را اعمال کن. پس از وقفه با --resume ادامه بده یا با --rollback برگرد.

```text
brain upgrade [-h] [--apply | --resume | --rollback]
```
