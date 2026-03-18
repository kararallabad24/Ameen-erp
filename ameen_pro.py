from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)

# محاكاة قاعدة بيانات الأمين (المخزن والمبيعات)
inventory = [
    {"id": 101, "name": "شاشة سامسونج", "price": 1200, "stock": 10},
    {"id": 102, "name": "كيبورد ميكانيكي", "price": 250, "stock": 25},
]
invoices = []

# واجهة المستخدم (HTML/CSS) بتصميم احترافي
HTML_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl">
<head>
    <title>نظام الأمين المطور - التجريبي</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #f4f4f9; }
        .container { max-width: 800px; margin: auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 12px; border: 1px solid #ddd; text-align: center; }
        th { background: #3498db; color: white; }
        .btn { background: #27ae60; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 5px; }
        .form-group { margin-bottom: 15px; }
        input { padding: 8px; width: 200px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>نظام الأمين (نسخة المبيعات السريعة)</h1>
        
        <h3>1. المخزن (Inventory)</h3>
        <table>
            <tr><th>كود الصنف</th><th>اسم الصنف</th><th>السعر</th><th>الكمية المتاحة</th></tr>
            {% for item in items %}
            <tr><td>{{ item.id }}</td><td>{{ item.name }}</td><td>{{ item.price }} ر.س</td><td>{{ item.stock }}</td></tr>
            {% endfor %}
        </table>

        <h3>2. إصدار فاتورة جديدة</h3>
        <form action="/sell" method="post">
            <div class="form-group">
                <input type="number" name="item_id" placeholder="كود الصنف (101 أو 102)" required>
                <input type="number" name="qty" placeholder="الكمية" required>
                <button type="submit" class="btn">إضافة للفاتورة</button>
            </div>
        </form>

        <h3>3. سجل الفواتير الأخيرة</h3>
        <table>
            <tr><th>رقم الفاتورة</th><th>الصنف</th><th>الكمية</th><th>الإجمالي</th></tr>
            {% for inv in invoices %}
            <tr><td>#{{ loop.index }}</td><td>{{ inv.name }}</td><td>{{ inv.qty }}</td><td>{{ inv.total }} ر.س</td></tr>
            {% endfor %}
        </table>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, items=inventory, invoices=invoices)

@app.route('/sell', methods=['POST'])
def sell():
    item_id = int(request.form.get('item_id'))
    qty = int(request.form.get('qty'))
    
    # البحث عن الصنف في المخزن
    for item in inventory:
        if item['id'] == item_id and item['stock'] >= qty:
            item['stock'] -= qty
            total_price = item['price'] * qty
            invoices.append({"name": item['name'], "qty": qty, "total": total_price})
            break
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
