from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import json, os, datetime, hashlib

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), '..', 'static')
)
app.secret_key = os.environ.get('SECRET_KEY', 'kasir-toko-secret-2024')

# ============================================================
# DATA (In-memory storage – replace with DB for production)
# ============================================================
USERS = {
    "admin": {"password": hashlib.sha256("admin123".encode()).hexdigest(), "role": "admin", "name": "Administrator"},
    "kasir1": {"password": hashlib.sha256("kasir123".encode()).hexdigest(), "role": "kasir", "name": "Kasir Satu"},
}

PRODUCTS = [
    {"id": 1, "name": "Aqua 600ml", "price": 4000, "stock": 100, "category": "Minuman", "barcode": "8999999000001"},
    {"id": 2, "name": "Indomie Goreng", "price": 3500, "stock": 200, "category": "Makanan", "barcode": "8999999000002"},
    {"id": 3, "name": "Teh Botol 350ml", "price": 5000, "stock": 80, "category": "Minuman", "barcode": "8999999000003"},
    {"id": 4, "name": "Roti Tawar", "price": 12000, "stock": 50, "category": "Makanan", "barcode": "8999999000004"},
    {"id": 5, "name": "Sabun Mandi Lifebuoy", "price": 8500, "stock": 60, "category": "Kebersihan", "barcode": "8999999000005"},
    {"id": 6, "name": "Shampo Pantene 170ml", "price": 18000, "stock": 40, "category": "Kebersihan", "barcode": "8999999000006"},
    {"id": 7, "name": "Beras 1kg", "price": 14000, "stock": 150, "category": "Sembako", "barcode": "8999999000007"},
    {"id": 8, "name": "Minyak Goreng 1L", "price": 22000, "stock": 70, "category": "Sembako", "barcode": "8999999000008"},
    {"id": 9, "name": "Gula Pasir 1kg", "price": 16000, "stock": 90, "category": "Sembako", "barcode": "8999999000009"},
    {"id": 10, "name": "Kopi Kapal Api Sachet", "price": 2500, "stock": 300, "category": "Minuman", "barcode": "8999999000010"},
]

TRANSACTIONS = []
next_product_id = [11]

# ============================================================
# HELPERS
# ============================================================
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_product(pid):
    return next((p for p in PRODUCTS if p['id'] == pid), None)

def format_rupiah(n):
    return f"Rp {n:,.0f}".replace(",", ".")

# ============================================================
# AUTH
# ============================================================
@app.route('/', methods=['GET'])
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('kasir'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        user = USERS.get(username)
        if user and user['password'] == hash_pw(password):
            session['user'] = username
            session['role'] = user['role']
            session['name'] = user['name']
            return jsonify({"ok": True, "role": user['role']})
        return jsonify({"ok": False, "msg": "Username atau password salah"}), 401
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ============================================================
# PAGES
# ============================================================
@app.route('/kasir')
@login_required
def kasir():
    return render_template('kasir.html', user=session.get('name'), role=session.get('role'))

@app.route('/produk')
@login_required
def produk():
    return render_template('produk.html', user=session.get('name'), role=session.get('role'))

@app.route('/riwayat')
@login_required
def riwayat():
    return render_template('riwayat.html', user=session.get('name'), role=session.get('role'))

@app.route('/laporan')
@login_required
def laporan():
    if session.get('role') != 'admin':
        return redirect(url_for('kasir'))
    return render_template('laporan.html', user=session.get('name'), role=session.get('role'))

# ============================================================
# API – PRODUCTS
# ============================================================
@app.route('/api/products', methods=['GET'])
@login_required
def api_products():
    q = request.args.get('q', '').lower()
    cat = request.args.get('category', '')
    result = PRODUCTS
    if q:
        result = [p for p in result if q in p['name'].lower() or q in p['barcode']]
    if cat:
        result = [p for p in result if p['category'] == cat]
    return jsonify(result)

@app.route('/api/products', methods=['POST'])
@login_required
def add_product():
    if session.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    data = request.get_json()
    p = {
        "id": next_product_id[0],
        "name": data['name'],
        "price": int(data['price']),
        "stock": int(data['stock']),
        "category": data.get('category', 'Lainnya'),
        "barcode": data.get('barcode', str(next_product_id[0]))
    }
    next_product_id[0] += 1
    PRODUCTS.append(p)
    return jsonify(p), 201

@app.route('/api/products/<int:pid>', methods=['PUT'])
@login_required
def update_product(pid):
    if session.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    p = get_product(pid)
    if not p:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    p.update({k: data[k] for k in ('name', 'price', 'stock', 'category', 'barcode') if k in data})
    return jsonify(p)

@app.route('/api/products/<int:pid>', methods=['DELETE'])
@login_required
def delete_product(pid):
    if session.get('role') != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    global PRODUCTS
    PRODUCTS = [p for p in PRODUCTS if p['id'] != pid]
    return jsonify({"ok": True})

# ============================================================
# API – TRANSACTIONS
# ============================================================
@app.route('/api/checkout', methods=['POST'])
@login_required
def checkout():
    data = request.get_json()
    items = data.get('items', [])
    bayar = int(data.get('bayar', 0))
    diskon = int(data.get('diskon', 0))

    if not items:
        return jsonify({"error": "Keranjang kosong"}), 400

    detail = []
    subtotal = 0
    for item in items:
        p = get_product(item['id'])
        if not p:
            return jsonify({"error": f"Produk ID {item['id']} tidak ditemukan"}), 404
        qty = int(item['qty'])
        if p['stock'] < qty:
            return jsonify({"error": f"Stok {p['name']} tidak cukup (sisa {p['stock']})"}), 400
        p['stock'] -= qty
        total_item = p['price'] * qty
        subtotal += total_item
        detail.append({"id": p['id'], "name": p['name'], "price": p['price'], "qty": qty, "total": total_item})

    total = subtotal - diskon
    kembalian = bayar - total

    if kembalian < 0:
        return jsonify({"error": "Uang bayar kurang"}), 400

    trx = {
        "id": f"TRX{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}{len(TRANSACTIONS)+1:03d}",
        "datetime": datetime.datetime.now().isoformat(),
        "kasir": session.get('name'),
        "items": detail,
        "subtotal": subtotal,
        "diskon": diskon,
        "total": total,
        "bayar": bayar,
        "kembalian": kembalian
    }
    TRANSACTIONS.append(trx)
    return jsonify(trx)

@app.route('/api/transactions', methods=['GET'])
@login_required
def api_transactions():
    date_filter = request.args.get('date', '')
    result = TRANSACTIONS
    if date_filter:
        result = [t for t in result if t['datetime'].startswith(date_filter)]
    return jsonify(list(reversed(result)))

@app.route('/api/summary', methods=['GET'])
@login_required
def api_summary():
    today = datetime.date.today().isoformat()
    today_trx = [t for t in TRANSACTIONS if t['datetime'].startswith(today)]
    total_pendapatan = sum(t['total'] for t in today_trx)
    total_transaksi = len(today_trx)
    total_item = sum(sum(i['qty'] for i in t['items']) for t in today_trx)
    # Category breakdown all time
    cat_sales = {}
    for t in TRANSACTIONS:
        for it in t['items']:
            p = get_product(it['id'])
            cat = p['category'] if p else 'Lainnya'
            cat_sales[cat] = cat_sales.get(cat, 0) + it['total']
    return jsonify({
        "total_pendapatan": total_pendapatan,
        "total_transaksi": total_transaksi,
        "total_item": total_item,
        "low_stock": [p for p in PRODUCTS if p['stock'] < 10],
        "cat_sales": cat_sales
    })

if __name__ == '__main__':
    app.run(debug=True)
