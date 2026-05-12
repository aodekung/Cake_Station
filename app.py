from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
DATABASE = 'cake_store.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# ================== CATEGORIES ROUTES ==================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/categories')
def categories():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('categories.html', categories=categories)

@app.route('/category/add', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form['name'].strip()
        
        if not name:
            flash('กรุณากรอกชื่อหมวดหมู่', 'error')
            return redirect(url_for('add_category'))
        
        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO Categories (name) VALUES (?)', (name,))
            conn.commit()
            conn.close()
            flash(f'เพิ่มหมวดหมู่ "{name}" เสร็จสิ้น', 'success')
            return redirect(url_for('categories'))
        except sqlite3.IntegrityError:
            flash('หมวดหมู่นี้มีอยู่แล้ว', 'error')
    
    return render_template('add_category.html')

@app.route('/category/<int:id>/edit', methods=['GET', 'POST'])
def edit_category(id):
    conn = get_db_connection()
    category = conn.execute('SELECT * FROM Categories WHERE id = ?', (id,)).fetchone()
    
    if not category:
        flash('ไม่พบหมวดหมู่', 'error')
        return redirect(url_for('categories'))
    
    if request.method == 'POST':
        name = request.form['name'].strip()
        
        if not name:
            flash('กรุณากรอกชื่อหมวดหมู่', 'error')
            return redirect(url_for('edit_category', id=id))
        
        try:
            conn.execute('UPDATE Categories SET name = ? WHERE id = ?', (name, id))
            conn.commit()
            flash(f'แก้ไขหมวดหมู่เป็น "{name}" เสร็จสิ้น', 'success')
        except sqlite3.IntegrityError:
            flash('หมวดหมู่นี้มีอยู่แล้ว', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('categories'))
    
    conn.close()
    return render_template('edit_category.html', category=category)

@app.route('/category/<int:id>/delete', methods=['POST'])
def delete_category(id):
    conn = get_db_connection()
    
    # ตรวจสอบว่ามีสินค้าในหมวดหมู่นี้หรือไม่
    cake_count = conn.execute('SELECT COUNT(*) FROM Cakes WHERE category_id = ?', (id,)).fetchone()[0]
    
    if cake_count > 0:
        flash(f'ไม่สามารถลบหมวดหมู่ได้ มีสินค้า {cake_count} รายการอยู่ในหมวดหมู่นี้', 'error')
        conn.close()
        return redirect(url_for('categories'))
    
    conn.execute('DELETE FROM Categories WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('ลบหมวดหมู่เสร็จสิ้น', 'success')
    return redirect(url_for('categories'))

# ================== CAKES ROUTES ==================

@app.route('/cakes')
def cakes():
    conn = get_db_connection()
    cakes = conn.execute('''
        SELECT c.id, c.name, c.price, c.stock, cat.id as cat_id, cat.name as category_name
        FROM Cakes c
        JOIN Categories cat ON c.category_id = cat.id
        ORDER BY c.id DESC
    ''').fetchall()
    conn.close()
    return render_template('cakes.html', cakes=cakes)

@app.route('/cake/add', methods=['GET', 'POST'])
def add_cake():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    
    if request.method == 'POST':
        name = request.form['name'].strip()
        price = request.form['price']
        stock = request.form['stock']
        category_id = request.form['category_id']
        
        errors = []
        if not name:
            errors.append('กรุณากรอกชื่อสินค้า')
        if not price or float(price) <= 0:
            errors.append('กรุณากรอกราคา (ต้องมากกว่า 0)')
        if not stock or int(stock) < 0:
            errors.append('กรุณากรอกจำนวนสต็อก')
        if not category_id:
            errors.append('กรุณาเลือกหมวดหมู่')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            conn.close()
            return redirect(url_for('add_cake'))
        
        try:
            conn.execute(
                'INSERT INTO Cakes (name, price, stock, category_id) VALUES (?, ?, ?, ?)',
                (name, float(price), int(stock), category_id)
            )
            conn.commit()
            flash(f'เพิ่มสินค้า "{name}" เสร็จสิ้น', 'success')
        except Exception as e:
            flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('cakes'))
    
    conn.close()
    return render_template('add_cake.html', categories=categories)

@app.route('/cake/<int:id>/edit', methods=['GET', 'POST'])
def edit_cake(id):
    conn = get_db_connection()
    cake = conn.execute('SELECT * FROM Cakes WHERE id = ?', (id,)).fetchone()
    
    if not cake:
        flash('ไม่พบสินค้า', 'error')
        return redirect(url_for('cakes'))
    
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    
    if request.method == 'POST':
        name = request.form['name'].strip()
        price = request.form['price']
        stock = request.form['stock']
        category_id = request.form['category_id']
        
        errors = []
        if not name:
            errors.append('กรุณากรอกชื่อสินค้า')
        if not price or float(price) <= 0:
            errors.append('กรุณากรอกราคา (ต้องมากกว่า 0)')
        if not stock or int(stock) < 0:
            errors.append('กรุณากรอกจำนวนสต็อก')
        if not category_id:
            errors.append('กรุณาเลือกหมวดหมู่')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            conn.close()
            return redirect(url_for('edit_cake', id=id))
        
        try:
            conn.execute(
                'UPDATE Cakes SET name = ?, price = ?, stock = ?, category_id = ? WHERE id = ?',
                (name, float(price), int(stock), category_id, id)
            )
            conn.commit()
            flash(f'แก้ไขสินค้า "{name}" เสร็จสิ้น', 'success')
        except Exception as e:
            flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('cakes'))
    
    conn.close()
    return render_template('edit_cake.html', cake=cake, categories=categories)

@app.route('/cake/<int:id>/delete', methods=['POST'])
def delete_cake(id):
    conn = get_db_connection()
    cake = conn.execute('SELECT name FROM Cakes WHERE id = ?', (id,)).fetchone()
    
    if not cake:
        flash('ไม่พบสินค้า', 'error')
        return redirect(url_for('cakes'))
    
    conn.execute('DELETE FROM Cakes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash(f'ลบสินค้า "{cake["name"]}" เสร็จสิ้น', 'success')
    return redirect(url_for('cakes'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
