#!/usr/bin/env python3
import hashlib

# يجب أن يكون هذا المفتاح مطابقاً تماماً للمفتاح الموجود في البرنامج الرئيسي
SECRET_SALT = "POULTRY_PROTECTION_2026_V1"

def generate_key(hwid):
    """توليد كود التفعيل بناءً على هوية الجهاز والمفتاح السري"""
    hwid = hwid.strip().upper()
    return hashlib.sha256((hwid + SECRET_SALT).encode()).hexdigest()[:12].upper()

def main():
    print("========================================")
    print("   مولد مفاتيح نظام إدارة الدواجن V1.0  ")
    print("========================================")
    
    while True:
        hwid = input("\nأدخل كود الجهاز (Hardware ID): ").strip()
        if not hwid:
            break
            
        key = generate_key(hwid)
        
        print("-" * 40)
        print(f"كود التفعيل هو: {key}")
        print("-" * 40)
        
        cont = input("هل تريد توليد كود آخر؟ (نعم/لا): ").strip().lower()
        if cont not in ['ن', 'نعم', 'y', 'yes', '']:
            break

if __name__ == "__main__":
    main()
