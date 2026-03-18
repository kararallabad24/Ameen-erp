import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for
from datetime import datetime

app = Flask(__name__)

# ==========================================
# 1. إعداد قاعدة البيانات (إصلاح منطق الجداول)
# ==========================================
def init_db():
    conn = sqlite3.connect('ameen_erp.db')
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS products 
                  (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, buy_price REAL, sell_price REAL, stock INTEGER)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS invoices 
                  (id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT, total REAL, date TEXT)''')
    
    # إضافة بيانات أولية إذا كان الجدول فارغاً لتجنب خطأ الـ None
    cur.execute("SELECT count(*) FROM products")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO products (name, buy_price, sell_price, stock) VALUES (?,?,?,?)", 
                    ('صنف تجريبي', 100, 150, 10))
    conn.commit()
    conn.close()

# ==========================================
# 2. الواجهة (تصميم نظيف ومباشر)
# ==========================================
HTML_PAGE = """
<!DOCTYPE html>
<html dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>نظام الأمين ERP</title>
    <style>
        body { font-family: sans-serif; background: #f0f2f5; padding: 20px; }
        .card { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 20px; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px; border: 1px solid #ddd; text-align: center; }
        th { background: #3498db; color: white; }
        .stat { display: inline-block; padding: 20px; background: #27ae60; color: white; border-radius: 8px; margin-left: 10px; }
        .btn { background: #2980b9; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 5px; }
    </style>
</head>
<body>
    <h1>نظام الأمين - لوحة الإدارة</h1>
    
    <div class="card">
        <div class="stat">إجمالي المبيعات: {{ total_sales or 0 }} ر.س</div>
        <div class="stat" style="background:#8e44ad">عدد الأصناف: {{ prod_count }}</div>
    </div>

    <div class="card">
        <h2>إصدار فاتورة بيع</h2>
        <form action="/sell" method="post">
            <select name="p_id" style="padding:10px;">
                {% for p in products %}
                <option value="{{ p[0] }}">{{ p[1] }} (السعر: {{ p[3] }} | المخزن: {{ p[4] }})</option>
                {% endfor %}
            </select>
            <input type="number" name="qty" placeholder="الكمية" value="1" style="padding:10px;">
            <button type="submit" class="btn">إتمام البيع</button>
        </form>
    </div>

    <div class="card">
        <h2>المخزن والمبيعات</h2>
        <table>
            <tr><th>الكود</th><th>الاسم</th><th>سعر البيع</th><th>الكمية</th></tr>
            {% for p in products %}
            <tr><td>{{ p[0] }}</td><td>{{ p[1] }}</td><td>{{ p[3] }}</td><td>{{ p[4] }}</td></tr>
            {% endfor %}
        </table>
    </div>
</body>
</html>
"""

# ==========================================
# 3. التشغيل والتحكم
# ==========================================
@app.route('/')
def index():
    conn = sqlite3.connect('ameen_erp.db')
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM products")
    products = cur.fetchall()
    
    cur.execute("SELECT SUM(total) FROM invoices WHERE type='sell'")
    total_sales = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM products")
    prod_count = cur.fetchone()[0]
    
    conn.close()
    return render_template_string(HTML_PAGE, products=products, total_sales=total_sales, prod_count=prod_count)

@app.route('/sell', methods=['POST'])
def sell():
    p_id = int(request.form['p_id'])
    qty = int(request.form['qty'])
    
    conn = sqlite3.connect('ameen_erp.db')
    cur = conn.cursor()
    
    cur.execute("SELECT sell_price, stock FROM products WHERE id=?", (p_id,))
    res = cur.fetchone()
    
    if res and res[1] >= qty:
        total = res[0] * qty
        cur.execute("UPDATE products SET stock = stock - ? WHERE id=?", (qty, p_id))
        cur.execute("INSERT INTO invoices (type, total, date) VALUES ('sell', ?, ?)", 
                    (total, datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True) # تفعيل الـ debug لمعرفة الخطأ بدقة
