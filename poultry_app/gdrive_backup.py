import os
import logging
from datetime import datetime

logger = logging.getLogger("poultry_app")

def check_auto_backup(db, make_backup_func):
    """
    يقوم بالتحقق مما إذا كان قد حان موعد النسخ السحابي التلقائي
    بناءً على إعدادات المستخدم.
    """
    try:
        freq_str = db.get_setting("gdrive_backup_freq", "0")
        freq = int(freq_str)
        if freq <= 0:
            return # Auto backup disabled
            
        last_backup_str = db.get_setting("gdrive_last_backup", "")
        today = datetime.now().date()
        
        needs_backup = False
        if not last_backup_str:
            needs_backup = True
        else:
            try:
                last_backup = datetime.strptime(last_backup_str, "%Y-%m-%d").date()
                days_passed = (today - last_backup).days
                if days_passed >= freq:
                    needs_backup = True
            except:
                needs_backup = True
                
        if needs_backup:
            logger.info("Auto-triggering Google Drive backup...")
            path = make_backup_func()
            if path:
                folder_id = db.get_setting("gdrive_folder_id", "")
                success, msg = backup_to_gdrive(path, folder_id)
                if success:
                    db.set_setting("gdrive_last_backup", today.strftime("%Y-%m-%d"))
                    logger.info("Auto Google Drive backup completed.")
                else:
                    logger.error(f"Auto Google Drive backup failed: {msg}")
    except Exception as e:
        logger.error(f"Error in check_auto_backup: {e}")

def backup_to_gdrive(file_path, folder_id=""):
    """
    يرفع الملف إلى Google Drive باستخدام مكتبة PyDrive2
    """
    try:
        from pydrive2.auth import GoogleAuth
        from pydrive2.drive import GoogleDrive
    except ImportError:
        return False, "مكتبة 'PyDrive2' غير مثبتة.\nيرجى فتح موجّه الأوامر وكتابة:\npip install pydrive2\nثم إعادة المحاولة."
        
    try:
        if not os.path.exists("client_secrets.json"):
            msg = (
                "ملف 'client_secrets.json' مفقود!\n"
                "لربط النظام بـ Google Drive يجب تفعيل Google Drive API من حسابك:\n"
                "1. اذهب إلى Google Cloud Console.\n"
                "2. قم بإنشاء مشروع وتفعيل Drive API.\n"
                "3. قم بإنشاء OAuth Client ID (Desktop App) وحمل الملف باسم client_secrets.json\n"
                "4. ضعه في نفس مجلد البرنامج."
            )
            return False, msg

        gauth = GoogleAuth()
        
        # Try to load saved client credentials
        gauth.LoadCredentialsFile("mycreds.txt")
        if gauth.credentials is None:
            # Authenticate if they're not there
            gauth.LocalWebserverAuth()
        elif gauth.access_token_expired:
            # Refresh them if expired
            gauth.Refresh()
        else:
            # Initialize the saved creds
            gauth.Authorize()
            
        # Save the current credentials to a file
        gauth.SaveCredentialsFile("mycreds.txt")
        
        drive = GoogleDrive(gauth)
        
        file_name = os.path.basename(file_path)
        file_metadata = {'title': file_name}
        if folder_id:
            file_metadata['parents'] = [{'id': folder_id}]
            
        f = drive.CreateFile(file_metadata)
        f.SetContentFile(file_path)
        f.Upload()
        
        return True, "تم الرفع بنجاح"
        
    except Exception as e:
        logger.error(f"GDrive backup error: {e}")
        return False, f"حدث خطأ أثناء الرفع السحابي:\n{e}"
