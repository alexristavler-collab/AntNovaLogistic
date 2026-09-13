import os
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'antnova_logistic_secret_key_2026'

DB_NAME = 'antnova.db'


def get_db_connection():
    """Получение соединения с БД"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Позволяет обращаться к полям по имени
    conn.execute("PRAGMA foreign_keys = ON")  # Включаем FK
    return conn


# ==================== ГЛАВНАЯ ====================
@app.route('/')
def index():
    return render_template('index.html')


# ==================== ДАШБОРД ====================
@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    clients_count = conn.execute('SELECT COUNT(*) as count FROM Клиент').fetchone()['count']
    orders_count = conn.execute('SELECT COUNT(*) as count FROM Заказ').fetchone()['count']
    vehicles_count = conn.execute('SELECT COUNT(*) as count FROM Автомобиль').fetchone()['count']
    drivers_count = conn.execute('SELECT COUNT(*) as count FROM Водитель').fetchone()['count']
    warehouses_count = conn.execute('SELECT COUNT(*) as count FROM Склад').fetchone()['count']
    total_revenue = conn.execute('SELECT COALESCE(SUM(Стоимость), 0) as total FROM Заказ').fetchone()['total']

    recent_orders = conn.execute('''
        SELECT з.Код_заказа, к.ФИО as клиент, 
               з.Адрес_доставки, з.Стоимость, з.Статус, з.Дата_создания
        FROM Заказ з
        JOIN Клиент к ON з.Код_клиента = к.Код_клиента
        ORDER BY з.Дата_создания DESC LIMIT 5
    ''').fetchall()

    conn.close()
    return render_template('dashboard.html',
                           clients=clients_count, orders=orders_count,
                           vehicles=vehicles_count, drivers=drivers_count,
                           warehouses=warehouses_count, revenue=total_revenue,
                           recent_orders=recent_orders)


# ==================== КЛИЕНТЫ ====================
@app.route('/clients')
def clients():
    conn = get_db_connection()
    clients_list = conn.execute('SELECT * FROM Клиент ORDER BY Код_клиента DESC').fetchall()
    conn.close()
    return render_template('clients.html', clients=clients_list)


@app.route('/clients/add', methods=['POST'])
def add_client():
    fio = request.form['fio']
    phone = request.form['phone']
    email = request.form.get('email', '') or None
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Клиент (ФИО, Телефон, Email) VALUES (?, ?, ?)', (fio, phone, email))
        conn.commit()
        flash('Клиент успешно добавлен!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('clients'))


@app.route('/clients/edit/<int:client_id>', methods=['POST'])
def edit_client(client_id):
    fio = request.form['fio']
    phone = request.form['phone']
    email = request.form.get('email', '') or None
    conn = get_db_connection()
    try:
        conn.execute('UPDATE Клиент SET ФИО=?, Телефон=?, Email=? WHERE Код_клиента=?',
                     (fio, phone, email, client_id))
        conn.commit()
        flash('Данные клиента обновлены!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('clients'))


@app.route('/clients/delete/<int:client_id>')
def delete_client(client_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM Клиент WHERE Код_клиента=?', (client_id,))
        conn.commit()
        flash('Клиент удалён!', 'danger')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('clients'))


# ==================== СКЛАДЫ ====================
@app.route('/warehouses')
def warehouses():
    conn = get_db_connection()
    warehouses_list = conn.execute('SELECT * FROM Склад ORDER BY Код_склада DESC').fetchall()
    conn.close()
    return render_template('warehouses.html', warehouses=warehouses_list)


@app.route('/warehouses/add', methods=['POST'])
def add_warehouse():
    address = request.form['address']
    area = request.form['area']
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Склад (Адрес, Площадь) VALUES (?, ?)', (address, area))
        conn.commit()
        flash('Склад успешно добавлен!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('warehouses'))


@app.route('/warehouses/edit/<int:warehouse_id>', methods=['POST'])
def edit_warehouse(warehouse_id):
    address = request.form['address']
    area = request.form['area']
    conn = get_db_connection()
    try:
        conn.execute('UPDATE Склад SET Адрес=?, Площадь=? WHERE Код_склада=?',
                     (address, area, warehouse_id))
        conn.commit()
        flash('Данные склада обновлены!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('warehouses'))


@app.route('/warehouses/delete/<int:warehouse_id>')
def delete_warehouse(warehouse_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM Склад WHERE Код_склада=?', (warehouse_id,))
        conn.commit()
        flash('Склад удалён!', 'danger')
    except Exception as e:
        flash(f'Ошибка: на складе есть автомобили. Сначала переместите их.', 'danger')
    conn.close()
    return redirect(url_for('warehouses'))


# ==================== АВТОМОБИЛИ ====================
@app.route('/vehicles')
def vehicles():
    conn = get_db_connection()
    vehicles_list = conn.execute('''
        SELECT v.*, w.Адрес as warehouse_address 
        FROM Автомобиль v
        LEFT JOIN Склад w ON v.Код_склада = w.Код_склада
        ORDER BY v.Код_авто DESC
    ''').fetchall()
    warehouses = conn.execute('SELECT * FROM Склад ORDER BY Адрес').fetchall()
    conn.close()
    return render_template('vehicles.html', vehicles=vehicles_list, warehouses=warehouses)


@app.route('/vehicles/add', methods=['POST'])
def add_vehicle():
    plate = request.form['plate']
    brand = request.form['brand']
    capacity = request.form['capacity']
    warehouse_id = request.form['warehouse_id']
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Автомобиль (Гос_номер, Марка_и_модель, Грузоподъемность, Код_склада) VALUES (?, ?, ?, ?)',
                     (plate, brand, capacity, warehouse_id))
        conn.commit()
        flash('Автомобиль успешно добавлен!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('vehicles'))


@app.route('/vehicles/edit/<int:vehicle_id>', methods=['POST'])
def edit_vehicle(vehicle_id):
    plate = request.form['plate']
    brand = request.form['brand']
    capacity = request.form['capacity']
    warehouse_id = request.form['warehouse_id']
    conn = get_db_connection()
    try:
        conn.execute('''UPDATE Автомобиль 
                       SET Гос_номер=?, Марка_и_модель=?, Грузоподъемность=?, Код_склада=?
                       WHERE Код_авто=?''',
                     (plate, brand, capacity, warehouse_id, vehicle_id))
        conn.commit()
        flash('Данные автомобиля обновлены!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('vehicles'))


@app.route('/vehicles/delete/<int:vehicle_id>')
def delete_vehicle(vehicle_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM Автомобиль WHERE Код_авто=?', (vehicle_id,))
        conn.commit()
        flash('Автомобиль удалён!', 'danger')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('vehicles'))


# ==================== ВОДИТЕЛИ ====================
@app.route('/drivers')
def drivers():
    conn = get_db_connection()
    drivers_list = conn.execute('SELECT * FROM Водитель ORDER BY Код_водителя DESC').fetchall()
    conn.close()
    return render_template('drivers.html', drivers=drivers_list)


@app.route('/drivers/add', methods=['POST'])
def add_driver():
    fio = request.form['fio']
    license_cat = request.form['license_cat']
    phone = request.form['phone']
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Водитель (ФИО, Категория_прав, Телефон) VALUES (?, ?, ?)',
                     (fio, license_cat, phone))
        conn.commit()
        flash('Водитель успешно добавлен!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('drivers'))


@app.route('/drivers/edit/<int:driver_id>', methods=['POST'])
def edit_driver(driver_id):
    fio = request.form['fio']
    license_cat = request.form['license_cat']
    phone = request.form['phone']
    conn = get_db_connection()
    try:
        conn.execute('UPDATE Водитель SET ФИО=?, Категория_прав=?, Телефон=? WHERE Код_водителя=?',
                     (fio, license_cat, phone, driver_id))
        conn.commit()
        flash('Данные водителя обновлены!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('drivers'))


@app.route('/drivers/delete/<int:driver_id>')
def delete_driver(driver_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM Водитель WHERE Код_водителя=?', (driver_id,))
        conn.commit()
        flash('Водитель удалён!', 'danger')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('drivers'))


# ==================== ЗАКАЗЫ ====================
@app.route('/orders')
def orders():
    conn = get_db_connection()
    orders_list = conn.execute('''
        SELECT з.*, 
               к.ФИО as client_name,
               в.Марка_и_модель as vehicle_name,
               д.ФИО as driver_name
        FROM Заказ з
        LEFT JOIN Клиент к ON з.Код_клиента = к.Код_клиента
        LEFT JOIN Автомобиль в ON з.Код_авто = в.Код_авто
        LEFT JOIN Водитель д ON з.Код_водителя = д.Код_водителя
        ORDER BY з.Дата_создания DESC
    ''').fetchall()
    
    clients = conn.execute('SELECT * FROM Клиент ORDER BY ФИО').fetchall()
    vehicles = conn.execute('SELECT * FROM Автомобиль ORDER BY Гос_номер').fetchall()
    drivers = conn.execute('SELECT * FROM Водитель ORDER BY ФИО').fetchall()
    warehouses = conn.execute('SELECT * FROM Склад ORDER BY Адрес').fetchall()  # ← ДОБАВЛЕНО
    
    conn.close()
    return render_template('orders.html', 
                         orders=orders_list,
                         clients=clients,
                         vehicles=vehicles,
                         drivers=drivers,
                         warehouses=warehouses)  # ← ДОБАВЛЕНО
@app.route('/orders/add', methods=['POST'])
def add_order():
    pickup = request.form['pickup']
    delivery = request.form['delivery']
    cost = request.form['cost']
    status = request.form['status']
    client_id = request.form['client_id']
    vehicle_id = request.form['vehicle_id']
    driver_id = request.form['driver_id']
    conn = get_db_connection()
    try:
        conn.execute('''INSERT INTO Заказ (Адрес_отгрузки, Адрес_доставки, Стоимость, Статус, 
                       Код_клиента, Код_авто, Код_водителя)
                       VALUES (?, ?, ?, ?, ?, ?, ?)''',
                     (pickup, delivery, cost, status, client_id, vehicle_id, driver_id))
        conn.commit()
        flash('Заказ успешно создан!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('orders'))


@app.route('/orders/edit/<int:order_id>', methods=['POST'])
def edit_order(order_id):
    pickup = request.form['pickup']
    delivery = request.form['delivery']
    cost = request.form['cost']
    status = request.form['status']
    client_id = request.form['client_id']
    vehicle_id = request.form['vehicle_id']
    driver_id = request.form['driver_id']
    conn = get_db_connection()
    try:
        conn.execute('''UPDATE Заказ 
                       SET Адрес_отгрузки=?, Адрес_доставки=?, Стоимость=?, 
                           Статус=?, Код_клиента=?, Код_авто=?, Код_водителя=?
                       WHERE Код_заказа=?''',
                     (pickup, delivery, cost, status, client_id, vehicle_id, driver_id, order_id))
        conn.commit()
        flash('Заказ обновлён!', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('orders'))


@app.route('/orders/delete/<int:order_id>')
def delete_order(order_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM Заказ WHERE Код_заказа=?', (order_id,))
        conn.commit()
        flash('Заказ удалён!', 'danger')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('orders'))


# ==================== ЗАПУСК ====================
if __name__ == '__main__':
    if not os.path.exists(DB_NAME):
        print("️ База данных не найдена. Запустите: python init_db.py")
    app.run(debug=True, host='0.0.0.0', port=5000)