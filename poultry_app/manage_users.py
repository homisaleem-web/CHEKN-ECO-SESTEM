"""
أداة إدارة المستخدمين — تشغيل من سطر الأوامر
مثال:
  python manage_users.py list
  python manage_users.py add --username ali --name "علي أحمد" --password 1234 --warehouses 1 2
  python manage_users.py reset-password --username ali --password newpass
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passlib.context import CryptContext
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "poultry_data.db")
pwd_ctx  = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def cmd_list(args):
    conn = get_conn()
    users = conn.execute("SELECT id, username, full_name, role, is_active FROM users").fetchall()
    print(f"\n{'ID':<5} {'المستخدم':<15} {'الاسم':<20} {'الدور':<12} {'نشط'}")
    print("-" * 60)
    for u in users:
        warehouses = conn.execute("""
            SELECT w.name FROM warehouses w
            JOIN user_warehouses uw ON w.id=uw.warehouse_id
            WHERE uw.user_id=?
        """, (u["id"],)).fetchall()
        wh_names = ", ".join([w["name"] for w in warehouses]) or "—"
        print(f"{u['id']:<5} {u['username']:<15} {u['full_name']:<20} {u['role']:<12} {'✅' if u['is_active'] else '❌'}")
        print(f"      العنابر: {wh_names}")
    conn.close()

def cmd_add(args):
    conn = get_conn()
    hashed = pwd_ctx.hash(args.password)
    try:
        cur = conn.execute(
            "INSERT INTO users (username, full_name, password, role) VALUES (?,?,?,?)",
            (args.username, args.name, hashed, args.role))
        uid = cur.lastrowid
        if args.warehouses:
            for wid in args.warehouses:
                conn.execute("INSERT OR IGNORE INTO user_warehouses VALUES (?,?)", (uid, wid))
        conn.commit()
        print(f"✅ تم إنشاء المستخدم «{args.username}» برقم {uid}")
    except sqlite3.IntegrityError:
        print(f"❌ اسم المستخدم «{args.username}» مستخدم مسبقاً")
    conn.close()

def cmd_reset_password(args):
    conn = get_conn()
    hashed = pwd_ctx.hash(args.password)
    cur = conn.execute("UPDATE users SET password=? WHERE username=?", (hashed, args.username))
    conn.commit()
    if cur.rowcount:
        print(f"✅ تم تغيير كلمة مرور «{args.username}»")
    else:
        print(f"❌ المستخدم «{args.username}» غير موجود")
    conn.close()

def cmd_deactivate(args):
    conn = get_conn()
    conn.execute("UPDATE users SET is_active=0 WHERE username=?", (args.username,))
    conn.commit()
    print(f"✅ تم إيقاف المستخدم «{args.username}»")
    conn.close()

parser = argparse.ArgumentParser(description="إدارة مستخدمي النظام")
sub = parser.add_subparsers(dest="cmd")

sub.add_parser("list", help="عرض المستخدمين")

p_add = sub.add_parser("add", help="إضافة مستخدم")
p_add.add_argument("--username", required=True)
p_add.add_argument("--name",     required=True)
p_add.add_argument("--password", required=True)
p_add.add_argument("--role",     default="supervisor", choices=["admin","supervisor"])
p_add.add_argument("--warehouses", nargs="*", type=int, default=[])

p_rp = sub.add_parser("reset-password", help="تغيير كلمة المرور")
p_rp.add_argument("--username", required=True)
p_rp.add_argument("--password", required=True)

p_de = sub.add_parser("deactivate", help="إيقاف مستخدم")
p_de.add_argument("--username", required=True)

args = parser.parse_args()
if   args.cmd == "list":           cmd_list(args)
elif args.cmd == "add":            cmd_add(args)
elif args.cmd == "reset-password": cmd_reset_password(args)
elif args.cmd == "deactivate":     cmd_deactivate(args)
else:                              parser.print_help()
