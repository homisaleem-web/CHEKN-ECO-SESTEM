import os
import tempfile
import webbrowser
import json
from datetime import datetime

def print_contract(contract_data):
    """
    يقوم بتوليد عقد الشراكة كملف HTML وتجهيزه للطباعة نسختين.
    """
    
    # Try to load the logo from the JSON template if it exists
    logo_html = '<h1>عقد شراكة</h1>'
    json_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "عقد_شراكة_contract.json")
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as jf:
                template_data = json.load(jf)
                if template_data.get('header', {}).get('has_logo') and template_data['header'].get('logo_image', {}).get('base64'):
                    base64_str = template_data['header']['logo_image']['base64']
                    mime_type = template_data['header']['logo_image'].get('content_type', 'image/jpeg')
                    logo_html = f'<div class="header-logo"><img src="data:{mime_type};base64,{base64_str}" alt="Logo"></div>'
        except Exception as e:
            print(f"Error loading logo from JSON: {e}")
            
    html_template = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>عقد شراكة تشغيلية - {{contract_data['partner_name']}}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
        body {{
            font-family: 'Tajawal', Arial, sans-serif;
            margin: 0;
            padding: 0;
            background: #fff;
            color: #000;
        }}
        .page {{
            width: 21cm;
            min-height: 29.7cm;
            padding: 2cm;
            margin: 1cm auto;
            background: white;
            box-sizing: border-box;
            position: relative;
        }}
        @media print {{
            body, page {{ margin: 0; padding: 0; }}
            .page {{ width: 100%; min-height: 100vh; margin: 0; page-break-after: always; padding: 1.5cm; }}
            .no-print {{ display: none !important; }}
        }}
        h1 {{
            text-align: center;
            text-decoration: underline;
            margin-bottom: 20px;
            font-size: 24px;
        }}
        .header-logo {{
            text-align: center;
            margin-bottom: 20px;
        }}
        .header-logo img {{
            max-width: 100%;
            height: auto;
        }}
        .header-date {{
            font-size: 16px;
            margin-bottom: 30px;
            text-align: center;
        }}
        .party {{
            margin-bottom: 15px;
            font-size: 16px;
            line-height: 1.8;
        }}
        .clauses {{
            font-size: 16px;
            line-height: 1.8;
            margin-top: 20px;
        }}
        .signatures {{
            margin-top: 50px;
            display: flex;
            justify-content: space-between;
            font-size: 18px;
            font-weight: bold;
        }}
        .signatures div {{
            text-align: center;
            width: 45%;
        }}
        .sign-line {{
            margin-top: 40px;
            border-top: 1px solid #000;
            width: 80%;
            margin-left: auto;
            margin-right: auto;
        }}
        .val {{
            font-weight: bold;
            text-decoration: underline;
        }}
        .btn-print {{
            display: block;
            width: 200px;
            margin: 20px auto;
            padding: 15px;
            background: #28a745;
            color: white;
            text-align: center;
            text-decoration: none;
            font-size: 18px;
            border-radius: 5px;
            cursor: pointer;
            border: none;
        }}
    </style>
</head>
<body>
    <button class="no-print btn-print" onclick="window.print()">🖨️ طباعة العقد</button>
    """

    contract_content = f"""
    <div class="page">
        {logo_html}
        <div class="header-date">
            انه في يوم: <span class="val">{datetime.now().strftime('%A')}</span> الموافق <span class="val">{contract_data.get('date_from', datetime.now().strftime('%Y-%m-%d'))}</span> م اتفق كل من الطرفين وهم: ـ
        </div>
        
        <div class="party">
            <strong>الطرف الاول /</strong> شركة آفاق الريف للتجارة والدواجن- ويمثلها بهذا العقد الدكتور/حمير صالح صالح وحيش- المدير العام ويسمى الشريك الأول.
        </div>
        <div class="party">
            <strong>الطرف الثاني /</strong> <span class="val">{contract_data['partner_name']}</span> - يحمل بطاقة شخصيه رقم (<span class="val">{contract_data.get('partner_id_no', '__________')}</span>) ويسمى الشريك الثاني.
        </div>
        
        <div class="clauses">
            وقد اتفق الطرفان وهما بكامل اهليتهم المعتبرة قانونا للتعاقد على التالي:<br><br>
            
            <strong>أولا:</strong> الشراكة بين الاطراف -الطرف الأول (<span class="val">{contract_data.get('company_profit_percent', '50')}</span>%) والطرف الثاني (<span class="val">{contract_data.get('partner_profit_percent', '50')}</span>%) في الربح والخسارة.<br><br>
            
            <strong>ثانيا:</strong> العنبر في إيجار/ملك الطرف (الثاني) ويعتبر بجميع ما فيه عهدة مسلمة للطرف (الثاني) ويعتمد إيجار للعنبر <span class="val">{contract_data.get('rent_amount', '__________')}</span> للدفعة/سنة.<br><br>
            
            <strong>ثالثا:</strong> الطرف الثاني مسؤول عن الاشراف والتربية والمتابعة ويلتزم برفع التقارير والإبلاغ يوميا إلى مجموعة الإدارة الفنية ويتم تسليم دفتر (سند إخراج من العنبر) تقيد فيه عمليات البيع والتحميل والنقل والتوريد من الشركة حسب النظام.<br><br>
            
            <strong>رابعا:</strong> الطرف الاول مسؤول عن بيع الكتاكيت والعلف والعلاجات والغاز والنشارة للعنبر موضع الشراكة وكذلك الاشراف الطبي ومتابعة البيع والتحصيل.<br><br>
            
            <strong>خامسا:</strong> يتم التصفية في إدارة الحسابات للشركة ويخول المحاسب إلى جانب الشريك التوقيع على محضر خلاصة التكاليف والإيرادات، وتعتبر التصفية مصادقة مبدئية لنتيجة الدفعة.<br><br>
            
            <strong>سادسا:</strong> يقيد الربح والخسارة بحسب النسب كلا إلى حسابه على أن يتم فتح حساب لكل شريك لقيد العمليات المحاسبية الخاصة بالعنبر تحت تصرفه وحصته من الربح أو الخسارة.<br><br>
            
            <strong>سابعا:</strong> يعتبر العقد ساريا ولا يحق لطرف إخراج الطرف الآخر إلا بعد التصفية وتسليم ما عليه للطرف الآخر او وجود سبب مقنع ومنطقي لفض الشراكة.<br><br>
            
            <strong>ثامنا:</strong> يفوض مشرف الشركة بالمتابعة واستلام البيع النقدي وبيع الذبيل ورفع ملاحظات على التربية وأدراه العنبر من قبل الشريك.<br><br>
            
            <strong>تاسعا:</strong> يعتمد مصاريف العنبر على النحو الآتي: -
            <ul>
                <li>اعتماد 25 ريال لمشرف البيع بعد كل حبة بيع بنظرة و10 ريال أتعاب إدارية ومحاسبية على كل حبة تباع.</li>
                <li>أجور المربيين لعدد 2 مربيين مبلغ 340,000 ريال.</li>
                <li>للشريك (70,000) ريال مقابل إدارة العنبر ومشرف الشركة (50,000) مقابل اشراف ومتابعة.</li>
                <li>مصاريف البيت اكل وسبار + مصاريف البقالة (200,000).</li>
                <li>مصاريف قات المربيين يسجل كل يوم بسعرة بحيث لا يتجاوز (1500) ريال للمربي الواحد.</li>
                <li>يتم احتساب تكلفة المــاء حسب الاستهلاك وحسب سعر المنطقة بالزفة او بالوحدة.</li>
                <li>يعتمد بدل توصيل خدمات مبلغ (50,000).</li>
                <li>يعتمد أجور نقل علف للطن الواحد مبلغ (<span class="val">{contract_data.get('feed_trans_ton_rate', '__________')}</span>) ريال.</li>
                <li>يعتمد أجور عمال تغسيل العنبر (40,000).</li>
                <li>اعتماد (80) حبة دجاج اكل وتحميل وصدقة ومربيين.</li>
            </ul>
            
            <strong>عاشرا:</strong> التزامات الشريك امام للشركة:
            <ul>
                <li>ان يكون أحد المربيين من قبل الشركة.</li>
                <li>لا يحق للشريك تقديم نشارة او غاز او علاجات من خارج الشركة الا إذا وافقت الادارة على ذلك قبل التقديم.</li>
                <li>يخصم من مقدمات الشريك في الدفعة سداد من حال المديونية ايجار العنبر وايجار الاشراف.</li>
                <li>يخصم بنسبة 50% من اجور نقل العلف+30% من قيمة الماء+20% من مصاريف التغذية سداد من حال المديونية.</li>
                <li>تحتجز الارباح المحققة للشريك في حسابة لدى الشركة حتى تصفية وفض الشراكة.</li>
                <li>في حال مخالفة الشريك هذه الشروط المتفق عليها باطن هذا العقد يحق للشركة استكمال ادارة العنبر وتعيين من تراه من قبلها على ان يتحمل الشريك اتعاب المشرف المعين وتخصم علية.</li>
            </ul>
            
            والله الموفق
        </div>
        
        <div class="signatures">
            <div>
                الطرف الأول (الشركة)<br>
                <div class="sign-line"></div>
            </div>
            <div>
                الطرف الثاني (الشريك)<br>
                <div class="sign-line"></div>
            </div>
        </div>
    </div>
    """

    # We want 2 copies (one for company, one for partner)
    html_content = html_template + contract_content + contract_content + "</body></html>"
    
    # Save to a temporary file
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"contract_{contract_data['partner_name']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.html")
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    webbrowser.open(f"file://{file_path}")
