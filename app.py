from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'BU-Flower-Secret-Key-2026'

# Database path - works on both Windows and PythonAnywhere
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flowers_store.db')

def get_db_connection():
    """Create database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create Categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL
        )
    ''')
    
    # Create Flowers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flowers (
            flower_id INTEGER PRIMARY KEY AUTOINCREMENT,
            flower_name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL,
            quantity_in_stock INTEGER NOT NULL,
            color TEXT NOT NULL,
            description TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories (category_id) ON DELETE CASCADE
        )
    ''')
    
    # Check if categories exist, if not insert sample data
    cursor.execute('SELECT COUNT(*) FROM categories')
    if cursor.fetchone()[0] == 0:
        # Insert sample categories
        sample_categories = [
            ('ดอกไม้สด', 'ดอกไม้สดใจสำหรับงานประเพณีและการจัดแสดง'),
            ('ดอกไม้ผ้า', 'ดอกไม้ผ้าที่ทนทานและสวยงาม'),
            ('ดอกไม้ปลอม', 'ดอกไม้เทียมคุณภาพสูง'),
            ('ช่อดอกไม้', 'ช่อดอกไม้สำเร็จรูปพร้อมแจกฉัน'),
        ]
        
        for name, desc in sample_categories:
            cursor.execute('''
                INSERT INTO categories (category_name, description)
                VALUES (?, ?)
            ''', (name, desc))
        
        # Insert sample flowers
        sample_flowers = [
            ('กุหลาบแดง', 1, 150.00, 25, 'แดง', 'กุหลาบแดงสดใจ สัญลักษณ์ของความรักและหวังดี'),
            ('ลิลลี่ขาว', 1, 120.00, 18, 'ขาว', 'ลิลลี่ขาวมุกหลวง ดอกไม้สวยทรงคุณค่า'),
            ('ดอกแดนดิไลอัน', 1, 85.00, 30, 'เหลือง', 'ดอกแดนดิไลอัน สัญลักษณ์ของสุขสันต์'),
            ('ดอกโบตั่น', 1, 110.00, 20, 'ชมพู', 'ดอกโบตั่นชมพู สัญลักษณ์ของความรัก'),
            ('ทิวลิปสีม่วง', 1, 95.00, 22, 'ม่วง', 'ทิวลิปสีม่วง สวยงามและหรูหรา'),
        ]
        
        for flower_name, cat_id, price, qty, color, desc in sample_flowers:
            cursor.execute('''
                INSERT INTO flowers (flower_name, category_id, price, quantity_in_stock, color, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (flower_name, cat_id, price, qty, color, desc))
    
    conn.commit()
    conn.close()

def get_all_flowers():
    """Get all flowers from database"""
    conn = get_db_connection()
    flowers = conn.execute('''
        SELECT f.flower_id, f.flower_name, c.category_name, f.price, 
               f.quantity_in_stock, f.color, f.description
        FROM flowers f
        LEFT JOIN categories c ON f.category_id = c.category_id
        ORDER BY f.flower_id DESC
    ''').fetchall()
    conn.close()
    return flowers

def get_flower_by_id(flower_id):
    """Get flower by ID"""
    conn = get_db_connection()
    flower = conn.execute('''
        SELECT flower_id, flower_name, category_id, price, quantity_in_stock, color, description
        FROM flowers
        WHERE flower_id = ?
    ''', (flower_id,)).fetchone()
    conn.close()
    return flower

def get_all_categories():
    """Get all categories from database"""
    conn = get_db_connection()
    categories = conn.execute('''
        SELECT category_id, category_name, description
        FROM categories
        ORDER BY category_id
    ''').fetchall()
    conn.close()
    return categories

def get_category_by_id(category_id):
    """Get category by ID"""
    conn = get_db_connection()
    category = conn.execute('''
        SELECT category_id, category_name, description
        FROM categories
        WHERE category_id = ?
    ''', (category_id,)).fetchone()
    conn.close()
    return category

# Routes
@app.route('/')
def index():
    """Home page - display featured flowers"""
    flowers = get_all_flowers()
    return render_template('index.html', page='home', flowers=flowers)

# Flower Routes
@app.route('/flowers')
def view_flowers():
    """View all flowers"""
    flowers = get_all_flowers()
    return render_template('index.html', page='flowers_list', flowers=flowers)

@app.route('/flowers/add', methods=['GET', 'POST'])
def add_flower():
    """Add new flower"""
    if request.method == 'POST':
        flower_name = request.form.get('flower_name')
        category_id = request.form.get('category_id')
        price = request.form.get('price')
        quantity_in_stock = request.form.get('quantity_in_stock')
        color = request.form.get('color')
        description = request.form.get('description')
        
        if not all([flower_name, category_id, price, quantity_in_stock, color, description]):
            flash('กรุณากรอกข้อมูลให้ครบถ้วน', 'error')
            return redirect(url_for('add_flower'))
        
        try:
            conn = get_db_connection()
            conn.execute('''
                INSERT INTO flowers (flower_name, category_id, price, quantity_in_stock, color, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (flower_name, category_id, float(price), int(quantity_in_stock), color, description))
            conn.commit()
            conn.close()
            flash('เพิ่มสินค้าสำเร็จ!', 'success')
            return redirect(url_for('view_flowers'))
        except Exception as e:
            flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
            return redirect(url_for('add_flower'))
    
    categories = get_all_categories()
    return render_template('index.html', page='add_flower', categories=categories)

@app.route('/flowers/edit/<int:flower_id>', methods=['GET', 'POST'])
def edit_flower(flower_id):
    """Edit flower"""
    flower = get_flower_by_id(flower_id)
    
    if not flower:
        flash('ไม่พบสินค้านี้', 'error')
        return redirect(url_for('view_flowers'))
    
    if request.method == 'POST':
        flower_name = request.form.get('flower_name')
        category_id = request.form.get('category_id')
        price = request.form.get('price')
        quantity_in_stock = request.form.get('quantity_in_stock')
        color = request.form.get('color')
        description = request.form.get('description')
        
        if not all([flower_name, category_id, price, quantity_in_stock, color, description]):
            flash('กรุณากรอกข้อมูลให้ครบถ้วน', 'error')
            return redirect(url_for('edit_flower', flower_id=flower_id))
        
        try:
            conn = get_db_connection()
            conn.execute('''
                UPDATE flowers
                SET flower_name = ?, category_id = ?, price = ?, quantity_in_stock = ?, color = ?, description = ?
                WHERE flower_id = ?
            ''', (flower_name, category_id, float(price), int(quantity_in_stock), color, description, flower_id))
            conn.commit()
            conn.close()
            flash('อัปเดตสินค้าสำเร็จ!', 'success')
            return redirect(url_for('view_flowers'))
        except Exception as e:
            flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
            return redirect(url_for('edit_flower', flower_id=flower_id))
    
    categories = get_all_categories()
    # Convert row to dict for template
    flower_dict = {
        'flower_id': flower['flower_id'],
        'flower_name': flower['flower_name'],
        'category_id': flower['category_id'],
        'price': flower['price'],
        'quantity_in_stock': flower['quantity_in_stock'],
        'color': flower['color'],
        'description': flower['description']
    }
    return render_template('index.html', page='edit_flower', flower=flower_dict, categories=categories)

@app.route('/flowers/delete/<int:flower_id>')
def delete_flower(flower_id):
    """Delete flower"""
    try:
        conn = get_db_connection()
        conn.execute('DELETE FROM flowers WHERE flower_id = ?', (flower_id,))
        conn.commit()
        conn.close()
        flash('ลบสินค้าสำเร็จ!', 'success')
    except Exception as e:
        flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
    
    return redirect(url_for('view_flowers'))

# Category Routes
@app.route('/categories')
def view_categories():
    """View all categories"""
    categories = get_all_categories()
    return render_template('index.html', page='categories_list', categories=categories)

@app.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    """Add new category"""
    if request.method == 'POST':
        category_name = request.form.get('category_name')
        description = request.form.get('description')
        
        if not category_name or not description:
            flash('กรุณากรอกข้อมูลให้ครบถ้วน', 'error')
            return redirect(url_for('add_category'))
        
        try:
            conn = get_db_connection()
            conn.execute('''
                INSERT INTO categories (category_name, description)
                VALUES (?, ?)
            ''', (category_name, description))
            conn.commit()
            conn.close()
            flash('เพิ่มหมวดหมู่สำเร็จ!', 'success')
            return redirect(url_for('view_categories'))
        except sqlite3.IntegrityError:
            flash('หมวดหมู่นี้มีอยู่แล้ว', 'error')
            return redirect(url_for('add_category'))
        except Exception as e:
            flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
            return redirect(url_for('add_category'))
    
    return render_template('index.html', page='add_category')

@app.route('/categories/edit/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    """Edit category"""
    category = get_category_by_id(category_id)
    
    if not category:
        flash('ไม่พบหมวดหมู่นี้', 'error')
        return redirect(url_for('view_categories'))
    
    if request.method == 'POST':
        category_name = request.form.get('category_name')
        description = request.form.get('description')
        
        if not category_name or not description:
            flash('กรุณากรอกข้อมูลให้ครบถ้วน', 'error')
            return redirect(url_for('edit_category', category_id=category_id))
        
        try:
            conn = get_db_connection()
            conn.execute('''
                UPDATE categories
                SET category_name = ?, description = ?
                WHERE category_id = ?
            ''', (category_name, description, category_id))
            conn.commit()
            conn.close()
            flash('อัปเดตหมวดหมู่สำเร็จ!', 'success')
            return redirect(url_for('view_categories'))
        except sqlite3.IntegrityError:
            flash('หมวดหมู่นี้มีอยู่แล้ว', 'error')
            return redirect(url_for('edit_category', category_id=category_id))
        except Exception as e:
            flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
            return redirect(url_for('edit_category', category_id=category_id))
    
    # Convert row to dict for template
    category_dict = {
        'category_id': category['category_id'],
        'category_name': category['category_name'],
        'description': category['description']
    }
    return render_template('index.html', page='edit_category', category=category_dict)

@app.route('/categories/delete/<int:category_id>')
def delete_category(category_id):
    """Delete category"""
    try:
        conn = get_db_connection()
        conn.execute('DELETE FROM categories WHERE category_id = ?', (category_id,))
        conn.commit()
        conn.close()
        flash('ลบหมวดหมู่สำเร็จ!', 'success')
    except Exception as e:
        flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
    
    return redirect(url_for('view_categories'))

if __name__ == '__main__':
    # Initialize database on first run
    init_db()
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
