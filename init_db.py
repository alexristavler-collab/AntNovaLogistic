import sqlite3
import os

DB_NAME = 'antnova.db'

# Удаляем старую БД, если есть
if os.path.exists(DB_NAME):
    os.remove(DB_NAME)

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# Включаем поддержку внешних ключей (в SQLite они по умолчанию выключены!)
cursor.execute("PRAGMA foreign_keys = ON")

cursor.executescript('''
-- Таблица Склад
CREATE TABLE Склад (
    Код_склада INTEGER PRIMARY KEY AUTOINCREMENT,
    Адрес TEXT NOT NULL UNIQUE,
    Площадь REAL NOT NULL CHECK(Площадь > 0)
);

-- Таблица Клиент
CREATE TABLE Клиент (
    Код_клиента INTEGER PRIMARY KEY AUTOINCREMENT,
    ФИО TEXT NOT NULL,
    Телефон TEXT NOT NULL UNIQUE,
    Email TEXT
);

-- Таблица Водитель
CREATE TABLE Водитель (
    Код_водителя INTEGER PRIMARY KEY AUTOINCREMENT,
    ФИО TEXT NOT NULL,
    Категория_прав TEXT NOT NULL,
    Телефон TEXT NOT NULL UNIQUE
);

-- Таблица Автомобиль
CREATE TABLE Автомобиль (
    Код_авто INTEGER PRIMARY KEY AUTOINCREMENT,
    Гос_номер TEXT NOT NULL UNIQUE,
    Марка_и_модель TEXT NOT NULL,
    Грузоподъемность REAL NOT NULL CHECK(Грузоподъемность > 0),
    Код_склада INTEGER NOT NULL,
    FOREIGN KEY (Код_склада) REFERENCES Склад(Код_склада)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Таблица Заказ
CREATE TABLE Заказ (
    Код_заказа INTEGER PRIMARY KEY AUTOINCREMENT,
    Адрес_отгрузки TEXT NOT NULL,
    Адрес_доставки TEXT NOT NULL,
    Стоимость REAL NOT NULL CHECK(Стоимость >= 0),
    Статус TEXT NOT NULL DEFAULT 'Новый',
    Дата_создания TEXT DEFAULT CURRENT_TIMESTAMP,
    Код_клиента INTEGER NOT NULL,
    Код_авто INTEGER NOT NULL,
    Код_водителя INTEGER NOT NULL,
    FOREIGN KEY (Код_клиента) REFERENCES Клиент(Код_клиента)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Код_авто) REFERENCES Автомобиль(Код_авто)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Код_водителя) REFERENCES Водитель(Код_водителя)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- Индексы
CREATE INDEX idx_авто_склад ON Автомобиль(Код_склада);
CREATE INDEX idx_заказ_клиент ON Заказ(Код_клиента);
CREATE INDEX idx_заказ_авто ON Заказ(Код_авто);
CREATE INDEX idx_заказ_водитель ON Заказ(Код_водителя);
CREATE INDEX idx_заказ_статус ON Заказ(Статус);

-- Тестовые данные
INSERT INTO Склад (Адрес, Площадь) VALUES
    ('г. Владимир, ул. Промышленная, 10', 1500.00),
    ('г. Москва, ул. Складская, 5', 3200.50),
    ('г. Нижний Новгород, ул. Логистическая, 22', 800.00);

INSERT INTO Клиент (ФИО, Телефон, Email) VALUES
    ('ООО "ТехноПром"', '+7(900)111-22-33', 'info@technoprom.ru'),
    ('Иванов Иван Иванович', '+7(915)222-33-44', 'ivanov@mail.ru'),
    ('Петрова Анна Сергеевна', '+7(926)333-44-55', NULL);

INSERT INTO Водитель (ФИО, Категория_прав, Телефон) VALUES
    ('Сидоров Петр Алексеевич', 'C', '+7(903)444-55-66'),
    ('Кузнецов Олег Дмитриевич', 'CE', '+7(910)555-66-77');

INSERT INTO Автомобиль (Гос_номер, Марка_и_модель, Грузоподъемность, Код_склада) VALUES
    ('А123ВС77', 'ГАЗель NEXT', 1.5, 1),
    ('В456КМ33', 'КАМАЗ 5490', 20.0, 2),
    ('Е789ОР52', 'MAN TGX', 25.0, 3);

INSERT INTO Заказ (Адрес_отгрузки, Адрес_доставки, Стоимость, Статус, Код_клиента, Код_авто, Код_водителя) VALUES
    ('г. Владимир, ул. Мира, 1', 'г. Москва, ул. Тверская, 10', 15000.00, 'В пути', 1, 1, 1),
    ('г. Москва, Складская, 5', 'г. Казань, ул. Баумана, 20', 45000.00, 'Новый', 2, 2, 2),
    ('г. Н.Новгород, Логистическая, 22', 'г. Владимир, Промышленная, 10', 8000.00, 'Доставлен', 3, 3, 1);
''')

conn.commit()
conn.close()
print(f"✅ База данных '{DB_NAME}' успешно создана!")