import customtkinter as ctk
from tkcalendar import DateEntry
from datetime import datetime, timedelta
from crawler import CattrAPICrawler
import threading
import jdatetime

BASE_URL = "https://remote.last-second.ir"

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class CattrApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cattr Time Tracker")
        self.geometry("900x600")

        self.crawler = None

        self._build_ui()

    def _build_ui(self):
        # ========== LEFT PANEL ==========
        self.sidebar = ctk.CTkFrame(self, width=260)
        self.sidebar.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(
            self.sidebar,
            text="Login",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(10, 5))

        self.email_input = ctk.CTkEntry(self.sidebar, placeholder_text="Email")
        self.email_input.pack(fill="x", padx=10, pady=5)

        self.password_input = ctk.CTkEntry(
            self.sidebar,
            placeholder_text="Password",
            show="*"
        )
        self.password_input.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            self.sidebar,
            text="Date Range",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(20, 5))

        self.start_date = DateEntry(self.sidebar)
        self.start_date.pack(fill="x", padx=10, pady=5)

        self.end_date = DateEntry(self.sidebar)
        self.end_date.pack(fill="x", padx=10, pady=5)

        self.fetch_btn = ctk.CTkButton(
            self.sidebar,
            text="Fetch Time Logs",
            command=self.fetch_data
        )
        self.fetch_btn.pack(fill="x", padx=10, pady=20)

        # ========== MAIN PANEL ==========
        self.main = ctk.CTkFrame(self)
        self.main.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        self.status_label = ctk.CTkLabel(
            self.main,
            text="Ready",
            anchor="w"
        )
        self.status_label.pack(fill="x", padx=10, pady=5)

        self.output = ctk.CTkTextbox(self.main)
        self.output.pack(expand=True, fill="both", padx=10, pady=10)

    def log(self, text):
        self.output.insert("end", text + "\n")
        self.output.see("end")

    def set_status(self, text):
        self.status_label.configure(text=text)

    def fetch_data(self):
        email = self.email_input.get()
        password = self.password_input.get()

        if not email or not password:
            self.log("❌ Email and password required")
            return

        start = self.start_date.get_date().strftime("%Y-%m-%d")
        end = self.end_date.get_date().strftime("%Y-%m-%d")

        self.fetch_btn.configure(state="disabled")
        self.output.delete("1.0", "end")

        thread = threading.Thread(
            target=self._fetch_data_thread,
            args=(email, password, start, end),
            daemon=True
        )
        thread.start()

    def _fetch_data_thread(self, email, password, start, end):
        try:
            self.set_status("Logging in...")
            self.crawler = CattrAPICrawler(BASE_URL)

            if not self.crawler.login(email, password):
                self.log("❌ Login failed")
                self.fetch_btn.configure(state="normal")
                return

            self.log("✅ Login successful")

            self.set_status("Fetching data...")
            intervals = self.crawler.get_all_intervals(start, end)

            if not intervals:
                self.log("⚠️ No data found")
            else:
                self.log(f"📊 {len(intervals)} intervals loaded")

                summary = self.crawler.generate_summary_report(intervals)

                # ===== SUMMARY =====
                self.log("\n===== SUMMARY =====")
                self.log(f"Total Hours: {summary['total_duration_hours']}")
                self.log(f"Average Activity: {summary['average_activity']}%")

                # ===== DAILY WORK TIME (8h) =====
                self.log("\n===== DAILY WORK TIME (8h) =====")
                DAILY_TARGET = 8
                total_overtime = 0
                total_deficit = 0

                for date, data in summary["dates"].items():
                    hours = data["hours"]

                    # محاسبه اضافه‌کاری و کسری
                    if hours > DAILY_TARGET:
                        overtime = hours - DAILY_TARGET
                        deficit = 0
                    elif hours < DAILY_TARGET:
                        overtime = 0
                        deficit = DAILY_TARGET - hours
                    else:
                        overtime = 0
                        deficit = 0

                    total_overtime += overtime
                    total_deficit += deficit

                    # تاریخ شمسی
                    dt = datetime.strptime(date, "%Y-%m-%d")
                    persian_date = jdatetime.date.fromgregorian(date=dt).strftime("%Y-%-m-%-d")

                    # وضعیت روزانه
                    if hours > DAILY_TARGET:
                        status = "⬆️"
                        msg = f"+{round(overtime,2)}"
                    elif hours < DAILY_TARGET:
                        status = "❌"
                        msg = f"-{round(deficit,2)}"
                    else:
                        status = "✅"
                        msg = "OK"

                    self.log(
                        f"{date} - {persian_date} : {round(hours,2)} h  {status}  ({msg} h)"
                    )

                # ===== TOTAL OVERTIME & DEFICIT =====
                self.log("\n===== TOTAL SUMMARY =====")
                self.log(f"Total Overtime: {round(total_overtime,2)} h")
                self.log(f"Total Deficit: {round(total_deficit,2)} h")

                # محاسبه اضافه‌کاری خالص
                net_overtime = total_overtime - total_deficit

                if net_overtime > 0:
                    self.log(f"✅ Net Overtime: {round(net_overtime,2)} h")
                elif net_overtime < 0:
                    self.log(f"❌ Net Deficit: {round(-net_overtime,2)} h")
                else:
                    self.log("✅ Net Overtime: 0 h (Perfect)")

            self.set_status("Done")

        except Exception as e:
            self.log(f"❌ Error: {e}")

        finally:
            self.fetch_btn.configure(state="normal")


if __name__ == "__main__":
    app = CattrApp()
    app.mainloop()
