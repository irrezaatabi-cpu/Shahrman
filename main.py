import flet as ft
try:
    import flet_geolocator as ftg
except ImportError:
    ftg = None
import json
import random
import string
from pathlib import Path
from datetime import datetime

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "reports.json"
NOTICE_FILE = APP_DIR / "notices.json"

BG = "#07111F"
PANEL = "#101F32"
PANEL2 = "#162941"
BLUE = "#168BFF"
CYAN = "#20D5D2"
WHITE = "#F4F8FF"
MUTED = "#9DB0C8"
GREEN = "#22C58B"
ORANGE = "#FFB547"
RED = "#FF647C"

PROVINCES = {
    "خوزستان": {
        "باوی": ["ملاثانی", "ویس", "شیبان"],
        "اهواز": ["اهواز", "حمیدیه"],
        "کارون": ["کوت عبدالله"],
        "دزفول": ["دزفول"],
    },
    "تهران": {"تهران": ["تهران"], "ری": ["شهرری"]},
    "اصفهان": {"اصفهان": ["اصفهان"], "کاشان": ["کاشان"]},
}
CATEGORIES = {
    "معابر و خیابان": ["خرابی آسفالت", "چاله خیابان", "خرابی پیاده‌رو"],
    "روشنایی": ["خاموشی چراغ خیابان", "خرابی تیر برق"],
    "آب و فاضلاب": ["نشتی آب", "گرفتگی فاضلاب"],
    "پسماند و نظافت": ["جمع‌آوری نشدن زباله", "آلودگی محیط"],
    "فضای سبز": ["خرابی پارک", "خشک شدن درختان"],
    "سایر موارد": ["سایر مشکلات شهری"],
}
STATUSES = ["ثبت شده", "در حال رسیدگی", "انجام شد", "رد شده"]


def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, type(default)) else default
    except Exception as ex:
        print("خطا در خواندن", path.name, repr(ex))
    return default


def save_json(path, data):
    temp = path.with_suffix(path.suffix + ".tmp")
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    temp.replace(path)


reports = load_json(DATA_FILE, [])
notices = load_json(NOTICE_FILE, [{
    "title": "به سامانه شهرمان خوش آمدید",
    "body": "هدف شهرمان، شفاف‌سازی و پیگیری مشکلات شهری است.",
    "date": datetime.now().strftime("%Y/%m/%d"),
}])


def tracking_code():
    return "SH-" + "".join(random.choices(string.digits, k=8))


def val(control):
    return (control.value or "").strip()


def main(page: ft.Page):
    page.title = "شهرمان | سامانه هوشمند گزارش مشکلات شهری"
    page.bgcolor = BG
    page.theme_mode = ft.ThemeMode.DARK
    page.rtl = True
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO
    state = {"role": "شهروند", "filter": "همه"}

    def safe(fn):
        def wrapped(e=None):
            try:
                fn(e)
            except Exception as ex:
                print("خطای برنامه:", repr(ex))
                show_error(ex)
        return wrapped

    def show_error(ex):
        page.controls.clear()
        page.add(ft.Column([
            ft.Text("این بخش نتوانست نمایش داده شود", size=22, color=RED, weight=ft.FontWeight.BOLD),
            ft.Text("خطای فنی:", color=WHITE),
            ft.Text(str(ex), color=ORANGE, selectable=True),
            ft.Button(content=ft.Text("بازگشت به داشبورد"), on_click=safe(lambda e: dashboard())),
            ft.Button(content=ft.Text("بازگشت به صفحه ورود"), on_click=safe(lambda e: role_page())),
        ], spacing=14, scroll=ft.ScrollMode.AUTO))
        page.update()

    def render(title, subtitle, controls):
        page.controls.clear()
        page.add(ft.Column(
            [
                ft.Text("شهرمان", size=28, color=CYAN, weight=ft.FontWeight.BOLD),
                ft.Text("سامانه شفافیت و گزارش مردمی", size=12, color=MUTED),
                ft.Divider(color="#30445E"),
                ft.Text(title, size=22, color=WHITE, weight=ft.FontWeight.BOLD),
                ft.Text(subtitle, size=12, color=MUTED),
                *controls,
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ))
        page.update()

    def field(label, hint=""):
        return ft.TextField(
            label=label, hint_text=hint, width=650,
            bgcolor=PANEL2, color=WHITE, border_color="#40536B",
            focused_border_color=CYAN, border_radius=10, text_size=14,
        )

    def drop(label, options):
        return ft.Dropdown(
            label=label, width=650,
            options=[ft.DropdownOption(key=x, text=x) for x in options],
            bgcolor=PANEL2, color=WHITE, border_color="#40536B",
            focused_border_color=CYAN, border_radius=10,
        )

    def button(label, action, color=BLUE):
        return ft.Button(
            content=ft.Text(label, weight=ft.FontWeight.BOLD),
            on_click=safe(action), bgcolor=color, color=WHITE,
            height=46,
        )

    def role_page():
        render("خوش آمدید", "برای ورود، نقش خود را انتخاب کنید", [
            ft.Container(content=ft.Column([
                ft.Text("تقدیم به ساحت مقدس شهید آیت‌الله سیدابراهیم رئیسی", color=CYAN, size=17, weight=ft.FontWeight.BOLD),
                ft.Text("«چه اشکالی دارد قراردادها پشت ویترین بیایند و همه بدانند؟»", color=WHITE, size=14),
                ft.Text("(نقل به مضمون)", color=MUTED, size=11),
                ft.Divider(color="#30445E"),
                ft.Text("شهرمان برای ثبت روشن مشکلات شهری، پیگیری روند رسیدگی و نمایش وضعیت گزارش‌ها طراحی شده است.", color=WHITE),
            ], spacing=10), bgcolor=PANEL, padding=18, border_radius=14),
            button("ورود به عنوان شهروند", lambda e: enter("شهروند")),
            button("ورود به عنوان کارشناس", lambda e: enter("کارشناس"), "#7655D9"),
            button("ورود به عنوان مدیر", lambda e: enter("مدیر"), "#168C74"),
        ])

    def enter(role):
        state["role"] = role
        dashboard()

    def dashboard():
        total = len(reports)
        pending = sum(1 for r in reports if r.get("status") == "ثبت شده")
        working = sum(1 for r in reports if r.get("status") == "در حال رسیدگی")
        done = sum(1 for r in reports if r.get("status") == "انجام شد")
        stats = []
        for label, number, color in [("کل گزارش‌ها", total, BLUE), ("ثبت شده", pending, ORANGE), ("در حال رسیدگی", working, CYAN), ("انجام شده", done, GREEN)]:
            stats.append(ft.Container(content=ft.Column([
                ft.Text(str(number), size=25, color=color, weight=ft.FontWeight.BOLD),
                ft.Text(label, color=WHITE, size=12),
            ], spacing=4), bgcolor=PANEL, padding=15, border_radius=12, width=300))
        render("داشبورد", "نقش فعال: " + state["role"], [
            ft.Row(stats, wrap=True, spacing=10),
            ft.Text("دسترسی سریع", color=CYAN, size=17, weight=ft.FontWeight.BOLD),
            button("ثبت گزارش جدید", lambda e: report_form(), BLUE),
            button("مشاهده همه گزارش‌ها", lambda e: reports_page(), "#245B91"),
            button("پیگیری گزارش", lambda e: tracking_page(), "#7655D9"),
            button("اطلاعیه‌ها", lambda e: notices_page(), "#168C74"),
            button("تغییر نقش / خروج", lambda e: role_page(), "#475569"),
        ])

    def report_form():
        first = field("نام")
        last = field("نام خانوادگی")
        phone = field("شماره تماس اجباری", "مثلاً 09123456789")
        province = drop("استان", list(PROVINCES.keys()))
        county = drop("شهرستان", [])
        city = drop("شهر / دهستان", [])
        street = field("خیابان یا محله")
        plaque = field("پلاک")
        postal = field("کد پستی", "۱۰ رقم")
        bill = field("شناسه قبض برق")
        latitude_value = {"value": ""}
        longitude_value = {"value": ""}
        location_status = ft.Text("موقعیت مکانی هنوز ثبت نشده است.", color=MUTED, size=12)
        title = field("عنوان گزارش")
        description = ft.TextField(label="توضیحات کامل مشکل", multiline=True, min_lines=4, max_lines=7,
                                   width=650, bgcolor=PANEL2, color=WHITE, border_color="#40536B",
                                   focused_border_color=CYAN, border_radius=10)
        category = drop("دسته‌بندی مشکل", list(CATEGORIES.keys()))
        issue = drop("نوع مشکل", [])
        priority = drop("اولویت", ["عادی", "متوسط", "فوری"])
        msg = ft.Text("", color=CYAN, size=13)

        async def get_location(e):
            if ftg is None:
                location_status.value = "بسته مکان‌یابی نصب نیست؛ دستور نصب را در CMD اجرا کنید."
                location_status.color = RED
                page.update()
                return
            try:
                location_status.value = "در حال دریافت موقعیت مکانی..."
                location_status.color = ORANGE
                page.update()
                geo = ftg.Geolocator(
                    configuration=ftg.GeolocatorConfiguration(
                        accuracy=ftg.GeolocatorPositionAccuracy.HIGH
                    )
                )
                permission = await geo.request_permission()
                permission_text = str(permission).lower()
                if "denied" in permission_text or "deniedforever" in permission_text:
                    location_status.value = "اجازه دسترسی به موقعیت مکانی داده نشد. مجوز Location را فعال کنید."
                    location_status.color = RED
                    page.update()
                    return
                position = await geo.get_current_position()
                latitude_value["value"] = str(position.latitude)
                longitude_value["value"] = str(position.longitude)
                accuracy = getattr(position, "accuracy", None)
                location_status.value = (
                    f"موقعیت دریافت شد: عرض {position.latitude:.6f} ، طول {position.longitude:.6f}"
                    + (f" | دقت حدود {accuracy:.0f} متر" if accuracy is not None else "")
                )
                location_status.color = GREEN
                page.update()
            except Exception as ex:
                print("خطا در دریافت موقعیت مکانی:", repr(ex))
                location_status.value = "موقعیت دریافت نشد: " + str(ex)
                location_status.color = RED
                page.update()

        def province_changed(e):
            names = list(PROVINCES.get(province.value, {}).keys())
            county.options = [ft.DropdownOption(key=x, text=x) for x in names]
            county.value = None
            city.options = []
            city.value = None
            page.update()

        def county_changed(e):
            names = PROVINCES.get(province.value, {}).get(county.value, [])
            city.options = [ft.DropdownOption(key=x, text=x) for x in names]
            city.value = None
            page.update()

        def category_changed(e):
            names = CATEGORIES.get(category.value, [])
            issue.options = [ft.DropdownOption(key=x, text=x) for x in names]
            issue.value = None
            page.update()

        province.on_select = safe(province_changed)
        county.on_select = safe(county_changed)
        category.on_select = safe(category_changed)

        def submit(e):
            fn, ln, ph = val(first), val(last), val(phone)
            if not fn or not ln:
                msg.value = "نام و نام خانوادگی را وارد کنید."
                msg.color = RED
                page.update(); return
            if len(ph) != 11 or not ph.startswith("09") or not ph.isdigit():
                msg.value = "شماره تماس باید ۱۱ رقم و با 09 شروع شود."
                msg.color = RED
                page.update(); return
            if not val(title) or not val(description):
                msg.value = "عنوان و توضیحات گزارش را تکمیل کنید."
                msg.color = RED
                page.update(); return
            if not province.value or not county.value or not city.value:
                msg.value = "استان، شهرستان و شهر را انتخاب کنید."
                msg.color = RED
                page.update(); return
            if val(postal) and (len(val(postal)) != 10 or not val(postal).isdigit()):
                msg.value = "کد پستی باید ۱۰ رقم باشد."
                msg.color = RED
                page.update(); return
            if not category.value or not issue.value:
                msg.value = "دسته‌بندی و نوع مشکل را انتخاب کنید."
                msg.color = RED
                page.update(); return
            report = {
                "tracking_code": tracking_code(), "first_name": fn, "last_name": ln,
                "phone": ph, "province": province.value, "county": county.value,
                "city": city.value, "street": val(street), "plaque": val(plaque),
                "postal": val(postal), "bill_id": val(bill),
                "latitude": latitude_value["value"],
                "longitude": longitude_value["value"], "title": val(title),
                "description": val(description), "category": category.value,
                "issue": issue.value, "priority": priority.value or "عادی",
                "status": "ثبت شده", "date": datetime.now().strftime("%Y/%m/%d - %H:%M"),
                "history": ["ثبت گزارش توسط " + fn + " " + ln],
            }
            try:
                reports.append(report)
                save_json(DATA_FILE, reports)
            except Exception:
                reports.pop()
                raise
            render("گزارش ثبت شد", "گزارش شما با موفقیت ذخیره شد. کد پیگیری را نگه دارید.", [
                ft.Text(report["tracking_code"], size=28, color=CYAN, weight=ft.FontWeight.BOLD),
                button("بازگشت به داشبورد", lambda e: dashboard()),
                button("مشاهده گزارش‌ها", lambda e: reports_page(), "#245B91"),
            ])

        render("ثبت گزارش جدید", "تمام اطلاعات ضروری را تکمیل کنید", [
            ft.Text("مشخصات گزارش‌دهنده", color=CYAN, weight=ft.FontWeight.BOLD),
            first, last, phone,
            ft.Divider(color="#30445E"),
            ft.Text("محل وقوع مشکل", color=CYAN, weight=ft.FontWeight.BOLD),
            province, county, city, street, plaque, postal, bill,
            ft.Text("موقعیت مکانی محل مشکل", color=CYAN, weight=ft.FontWeight.BOLD),
            ft.Text("برای ثبت مختصات دقیق، اجازه دسترسی به مکان دستگاه را بدهید.", color=MUTED, size=12),
            ft.Button(content=ft.Text("دریافت موقعیت مکانی من"), on_click=get_location,
                      bgcolor=BLUE, color=WHITE, height=44),
            location_status,
            ft.Divider(color="#30445E"),
            ft.Text("جزئیات مشکل", color=CYAN, weight=ft.FontWeight.BOLD),
            title, description, category, issue, priority,
            ft.Container(content=ft.Column([
                ft.Text("توجه و مسئولیت قانونی", color=ORANGE, weight=ft.FontWeight.BOLD),
                ft.Text("ثبت گزارش خلاف واقع، انتشار اخبار کذب یا ارائه اطلاعات گمراه‌کننده که موجب اتلاف وقت مسئولان مربوطه و کادر اجرایی شود، حسب قوانین و مقررات مربوط می‌تواند پیگرد قانونی داشته باشد. مسئولیت صحت اطلاعات بر عهده ثبت‌کننده است.", color=WHITE, size=12),
            ], spacing=7), bgcolor="#352B1C", padding=14, border_radius=10),
            msg,
            button("ثبت نهایی گزارش", submit, GREEN),
            button("بازگشت به داشبورد", lambda e: dashboard(), "#475569"),
        ])

    def report_card(r):
        controls = [
            ft.Text(r.get("title", "بدون عنوان"), size=17, color=CYAN, weight=ft.FontWeight.BOLD),
            ft.Text("کد پیگیری: " + r.get("tracking_code", "-"), color=WHITE),
            ft.Text("محل: " + " / ".join([r.get("province", ""), r.get("county", ""), r.get("city", "")]), color=MUTED),
            ft.Text("نوع: " + r.get("category", "") + " - " + r.get("issue", ""), color=MUTED),
            ft.Text("شرح: " + r.get("description", ""), color=WHITE),
            ft.Text("شناسه قبض برق: " + (r.get("bill_id") or "ثبت نشده"), color=MUTED),
            ft.Text("مختصات مکانی: " + (f'{r.get("latitude")}, {r.get("longitude")}' if r.get("latitude") and r.get("longitude") else "ثبت نشده"), color=MUTED),
            ft.Text("وضعیت: " + r.get("status", "ثبت شده"), color=GREEN if r.get("status") == "انجام شد" else ORANGE),
            ft.Text("تاریخ: " + r.get("date", "-"), color=MUTED, size=11),
        ]
        if state["role"] in ["مدیر", "کارشناس"]:
            dd = drop("تغییر وضعیت", STATUSES)
            dd.value = r.get("status", "ثبت شده")
            def change(e):
                r["status"] = dd.value
                r.setdefault("history", []).append("تغییر وضعیت به " + dd.value + " در " + datetime.now().strftime("%Y/%m/%d %H:%M"))
                save_json(DATA_FILE, reports)
                reports_page()
            dd.on_select = safe(change)
            controls.append(dd)
        return ft.Container(content=ft.Column(controls, spacing=7), bgcolor=PANEL, padding=15, border_radius=12, width=650)

    def reports_page():
        dd = drop("فیلتر وضعیت", ["همه"] + STATUSES)
        dd.value = state["filter"]
        listing = []
        selected = state["filter"]
        data = reports if selected == "همه" else [r for r in reports if r.get("status") == selected]
        if not data:
            listing.append(ft.Text("هنوز گزارشی برای نمایش وجود ندارد.", color=MUTED))
        else:
            for r in reversed(data):
                listing.append(report_card(r))
        def filter_changed(e):
            state["filter"] = dd.value or "همه"
            reports_page()
        dd.on_select = safe(filter_changed)
        render("گزارش‌های شهروندان", "نمایش گزارش‌ها و وضعیت رسیدگی", [dd, *listing, button("بازگشت به داشبورد", lambda e: dashboard(), "#475569")])

    def tracking_page():
        code = field("کد پیگیری", "مثلاً SH-12345678")
        result = ft.Column(spacing=10)
        def search(e):
            result.controls.clear()
            found = next((r for r in reports if r.get("tracking_code", "").upper() == val(code).upper()), None)
            if found:
                result.controls.append(report_card(found))
                result.controls.append(ft.Text("تاریخچه وضعیت", color=CYAN, weight=ft.FontWeight.BOLD))
                for item in found.get("history", []):
                    result.controls.append(ft.Text("• " + item, color=MUTED))
            else:
                result.controls.append(ft.Text("گزارشی با این کد پیدا نشد.", color=RED))
            page.update()
        render("پیگیری گزارش", "کد پیگیری را وارد کنید", [code, button("جستجو", search), result, button("بازگشت به داشبورد", lambda e: dashboard(), "#475569")])

    def notices_page():
        items = []
        for n in reversed(notices):
            items.append(ft.Container(content=ft.Column([
                ft.Text(n.get("title", ""), size=17, color=CYAN, weight=ft.FontWeight.BOLD),
                ft.Text(n.get("body", ""), color=WHITE),
                ft.Text(n.get("date", ""), color=MUTED, size=11),
            ], spacing=7), bgcolor=PANEL, padding=15, border_radius=12, width=650))
        if not items:
            items.append(ft.Text("اطلاعیه‌ای ثبت نشده است.", color=MUTED))
        render("اطلاعیه‌ها", "آخرین اطلاعیه‌های سامانه", [*items, button("بازگشت به داشبورد", lambda e: dashboard(), "#475569")])

    role_page()


if __name__ == "__main__":
    ft.run(main)
