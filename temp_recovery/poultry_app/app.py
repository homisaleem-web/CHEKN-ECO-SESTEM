from .core import ActivationWindow, LicenseManager, WindowBase, messagebox
from .ui import MainWindow


def check_and_run():
    status, val = LicenseManager.check_license()

    if status == "ACTIVE":
        app = MainWindow()
        app.mainloop()
    elif status == "TRIAL":
        res = messagebox.askyesno(
            "فترة تجريبية",
            f"أنت تعمل حالياً في الفترة التجريبية. متبقي لك {val} أيام.\nهل تريد متابعة العمل بالنسخة التجريبية؟",
            icon="info",
        )
        if res:
            app = MainWindow()
            app.mainloop()
        else:
            root = WindowBase()
            root.withdraw()
            win = ActivationWindow(root, LicenseManager.get_hwid(), status="TRIAL_REMAINING")
            root.wait_window(win)
            if win.success:
                app = MainWindow()
                app.mainloop()
            else:
                root.destroy()
    else:
        root = WindowBase()
        root.withdraw()
        win = ActivationWindow(root, LicenseManager.get_hwid(), status=status)
        root.wait_window(win)
        if win.success:
            app = MainWindow()
            app.mainloop()
        else:
            root.destroy()
