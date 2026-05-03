import tkinter as tk
from tkinter import messagebox
from poultry_app.database import db

def create_auth_ui(ctx):
    ToplevelBase = ctx.get("ToplevelBase", tk.Toplevel)
    UIFrame = ctx.get("UIFrame", tk.Frame)
    UILabel = ctx.get("UILabel", tk.Label)
    UIButton = ctx.get("UIButton", tk.Button)
    UIEntry = ctx.get("UIEntry", tk.Entry)
    CLR = ctx.get("CLR", {})
    center_window = ctx.get("center_window")

    class LoginWindow(ToplevelBase):
        def __init__(self, master, on_success):
            super().__init__(master)
            self.title("تسجيل الدخول — منظومة الدواجن")
            self.geometry("400x450")
            if center_window: center_window(self)
            self.resizable(False, False)
            self.protocol("WM_DELETE_WINDOW", self._on_close)
            self.on_success = on_success
            
            self._build()
            self.grab_set()

        def _on_close(self):
            if messagebox.askyesno("خروج", "هل تريد إغلاق البرنامج بالكامل؟"):
                self.master.destroy()

        def _build(self):
            # Header
            hdr = UIFrame(self, bg="#1F4E79", pady=25)
            hdr.pack(fill="x")
            UILabel(hdr, text="🔐", font=("Arial", 48), bg="#1F4E79", fg="white").pack()
            UILabel(hdr, text="تسجيل دخول المستخدمين", font=("Arial", 14, "bold"), bg="#1F4E79", fg="white").pack(pady=5)

            body = UIFrame(self, padx=40, pady=30)
            body.pack(fill="both", expand=True)

            UILabel(body, text="اسم المستخدم:", font=("Arial", 11)).pack(anchor="e", pady=(0, 5))
            self.ent_user = UIEntry(body, font=("Arial", 12))
            self.ent_user.pack(fill="x", pady=(0, 15))
            self.ent_user.insert(0, "admin") # Default for convenience
            self.ent_user.focus_set()

            UILabel(body, text="كلمة المرور:", font=("Arial", 11)).pack(anchor="e", pady=(0, 5))
            self.ent_pass = UIEntry(body, font=("Arial", 12), show="*")
            self.ent_pass.pack(fill="x", pady=(0, 25))
            self.ent_pass.bind("<Return>", lambda e: self._login())

            self.btn_login = UIButton(body, text="تسجيل الدخول", command=self._login, bootstyle="primary")
            self.btn_login.pack(fill="x", ipady=5)

            UILabel(body, text="Developed by: Eng. Saleem Homi", font=("Arial", 8), fg="gray").pack(side="bottom", pady=10)

        def _login(self):
            u = self.ent_user.get().strip()
            p = self.ent_pass.get().strip()
            if not u or not p:
                return messagebox.showwarning("تنبيه", "يرجى إدخال اسم المستخدم وكلمة المرور")

            user = db.authenticate(u, p)
            if user:
                self.on_success(user)
                self.destroy()
            else:
                messagebox.showerror("خطأ", "اسم المستخدم أو كلمة المرور غير صحيحة!")

    class UserManagementWindow(ToplevelBase):
        def __init__(self, master):
            super().__init__(master)
            self.title("إدارة مستخدمي النظام")
            self.geometry("800x600")
            if center_window: center_window(self)
            self.grab_set()
            self._build()

        def _build(self):
            hdr = UIFrame(self, bg="#1F4E79", pady=15)
            hdr.pack(fill="x")
            UILabel(hdr, text="👥 إدارة المستخدمين والصلاحيات", font=("Arial", 14, "bold"), bg="#1F4E79", fg="white").pack()

            main = UIFrame(self, padx=20, pady=20)
            main.pack(fill="both", expand=True)

            # Form
            form = UIFrame(main, relief="solid", borderwidth=1, padx=15, pady=15)
            form.pack(fill="x", pady=(0, 20))

            UILabel(form, text="اسم المستخدم:").grid(row=0, column=3, padx=5, pady=5, sticky="e")
            self.ent_username = UIEntry(form, width=20)
            self.ent_username.grid(row=0, column=2, padx=5, pady=5)

            UILabel(form, text="كلمة المرور:").grid(row=0, column=1, padx=5, pady=5, sticky="e")
            self.ent_password = UIEntry(form, width=20, show="*")
            self.ent_password.grid(row=0, column=0, padx=5, pady=5)

            UILabel(form, text="الاسم الكامل:").grid(row=1, column=3, padx=5, pady=5, sticky="e")
            self.ent_fullname = UIEntry(form, width=20)
            self.ent_fullname.grid(row=1, column=2, padx=5, pady=5)

            UILabel(form, text="الصلاحية:").grid(row=1, column=1, padx=5, pady=5, sticky="e")
            self.cbo_role = ctx.get("ttkb").Combobox(form, values=["admin", "data_entry", "manager"], state="readonly", width=18)
            self.cbo_role.grid(row=1, column=0, padx=5, pady=5)
            self.cbo_role.set("manager")

            btn_frm = UIFrame(form)
            btn_frm.grid(row=2, column=0, columnspan=4, pady=10)
            UIButton(btn_frm, text="➕ إضافة مستخدم", command=self._add_user, bootstyle="success").pack(side="right", padx=5)
            UIButton(btn_frm, text="🗑 حذف المحدد", command=self._delete_user, bootstyle="danger").pack(side="right", padx=5)
            UIButton(btn_frm, text="🔄 تحديث", command=self._load_users, bootstyle="secondary").pack(side="right", padx=5)

            # Table
            cols = ("id", "username", "full_name", "role", "is_active")
            self.tree = ctx.get("ttkb").Treeview(main, columns=cols, show="headings")
            for c in cols: self.tree.heading(c, text=c); self.tree.column(c, width=100, anchor="center")
            self.tree.pack(fill="both", expand=True)
            self._load_users()

        def _load_users(self):
            self.tree.delete(*self.tree.get_children())
            users = db.fetch_all("SELECT * FROM users ORDER BY id")
            for u in users:
                self.tree.insert("", "end", iid=str(u["id"]), values=(u["id"], u["username"], u["full_name"], u["role"], u["is_active"]))

        def _add_user(self):
            u = self.ent_username.get().strip()
            p = self.ent_password.get().strip()
            f = self.ent_fullname.get().strip()
            r = self.cbo_role.get()
            
            if not u or not p:
                return messagebox.showwarning("تنبيه", "اسم المستخدم وكلمة المرور مطلوبة")
            
            try:
                import hashlib
                hpwd = hashlib.sha256(p.encode()).hexdigest()
                db.execute("INSERT INTO users (username, password, full_name, role) VALUES (?, ?, ?, ?)", (u, hpwd, f, r))
                self._load_users()
                self.ent_username.delete(0, "end")
                self.ent_password.delete(0, "end")
                self.ent_fullname.delete(0, "end")
                messagebox.showinfo("تم", "تمت إضافة المستخدم بنجاح")
            except Exception as e:
                messagebox.showerror("خطأ", f"تعذر إضافة المستخدم: {e}")

        def _delete_user(self):
            sel = self.tree.selection()
            if not sel: return
            uid = int(sel[0])
            if uid == 1: return messagebox.showwarning("تنبيه", "لا يمكن حذف المستخدم الرئيسي!")
            if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذا المستخدم؟"):
                db.execute("DELETE FROM users WHERE id=?", (uid,))
                self._load_users()

    return LoginWindow, UserManagementWindow
