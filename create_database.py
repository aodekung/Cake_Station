import sqlite3

def create_database():
    conn = sqlite3.connect('cake_store.db')
    cursor = conn.cursor()
    
    # สร้างตาราง Categories
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')
    
    # สร้างตาราง Cakes พร้อม Foreign Key
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Cakes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES Categories(id)
        )
    ''')
    
    # เพิ่ม Categories ตัวอย่าง
    cursor.execute("INSERT OR IGNORE INTO Categories (name) VALUES ('Chocolate')")
    cursor.execute("INSERT OR IGNORE INTO Categories (name) VALUES ('Vanilla')")
    cursor.execute("INSERT OR IGNORE INTO Categories (name) VALUES ('Fruit')")
    cursor.execute("INSERT OR IGNORE INTO Categories (name) VALUES ('Cheesecake')")
    cursor.execute("INSERT OR IGNORE INTO Categories (name) VALUES ('Tiramisu')")
    
    # ดึง ID ของ Categories เพื่อใช้เป็น Foreign Key
    cursor.execute("SELECT id, name FROM Categories")
    categories = {row[1]: row[0] for row in cursor.fetchall()}
    
    # เพิ่ม Mock Data 5 รายการ
    cakes_data = [
        ("Chocolate Lava Cake", 250.00, 15, categories['Chocolate']),
        ("Vanilla Dream Cake", 200.00, 20, categories['Vanilla']),
        ("Strawberry Shortcake", 280.00, 12, categories['Fruit']),
        ("New York Cheesecake", 300.00, 8, categories['Cheesecake']),
        ("Tiramisu Classic", 320.00, 10, categories['Tiramisu']),
    ]
    
    cursor.executemany(
        "INSERT INTO Cakes (name, price, stock, category_id) VALUES (?, ?, ?, ?)",
        cakes_data
    )
    
    conn.commit()
    print("✓ สร้างฐานข้อมูล cake_store.db เสร็จสิ้น")
    print("✓ เพิ่ม 5 ตาราง Categories")
    print("✓ เพิ่ม 5 รายการ Mock Data")
    
    # แสดงข้อมูลตัวอย่าง
    cursor.execute('''
        SELECT c.id, c.name, c.price, c.stock, cat.name 
        FROM Cakes c 
        JOIN Categories cat ON c.category_id = cat.id
    ''')
    
    print("\n📊 ข้อมูลขนมเค้ก:")
    print("=" * 70)
    print(f"{'ID':<5} {'ชื่อ':<25} {'ราคา':<10} {'สต็อก':<8} {'หมวดหมู่':<15}")
    print("-" * 70)
    
    for row in cursor.fetchall():
        print(f"{row[0]:<5} {row[1]:<25} {row[2]:<10.2f} {row[3]:<8} {row[4]:<15}")
    
    conn.close()

if __name__ == "__main__":
    create_database()
