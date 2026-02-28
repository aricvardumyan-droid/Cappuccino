import sys
import sqlite3
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QTableWidget, QTableWidgetItem, QPushButton, QHeaderView,
                             QDialog, QFormLayout, QLineEdit, QComboBox, QTextEdit,
                             QDialogButtonBox, QMessageBox, QHBoxLayout)
from PyQt6.QtCore import Qt


class CoffeeEditDialog(QDialog):
    def __init__(self, parent=None, coffee_data=None):
        super().__init__(parent)
        self.coffee_data = coffee_data
        self.setWindowTitle("Добавление/Редактирование кофе")
        self.setModal(True)
        self.setup_ui()
        if coffee_data:
            self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        self.name_edit = QLineEdit()
        form_layout.addRow("Название сорта:", self.name_edit)
        self.roast_combo = QComboBox()
        self.roast_combo.addItems(["Светлая", "Средняя", "Тёмная"])
        form_layout.addRow("Степень обжарки:", self.roast_combo)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Молотый", "В зернах"])
        form_layout.addRow("Молотый/В зернах:", self.type_combo)
        self.taste_edit = QTextEdit()
        self.taste_edit.setMaximumHeight(100)
        form_layout.addRow("Описание вкуса:", self.taste_edit)
        self.price_edit = QLineEdit()
        self.price_edit.setPlaceholderText("0.00")
        form_layout.addRow("Цена (руб):", self.price_edit)
        self.volume_edit = QLineEdit()
        self.volume_edit.setPlaceholderText("0")
        form_layout.addRow("Объём упаковки (г):", self.volume_edit)
        layout.addLayout(form_layout)
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def load_data(self):
        self.name_edit.setText(self.coffee_data[1])
        self.roast_combo.setCurrentText(self.coffee_data[2])
        self.type_combo.setCurrentText(self.coffee_data[3])
        self.taste_edit.setText(self.coffee_data[4] if self.coffee_data[4] else "")
        self.price_edit.setText(str(self.coffee_data[5]))
        self.volume_edit.setText(str(self.coffee_data[6]))

    def get_data(self):
        try:
            price = float(self.price_edit.text())
            volume = int(self.volume_edit.text())
            return {
                'name': self.name_edit.text(),
                'roast_degree': self.roast_combo.currentText(),
                'ground_or_beans': self.type_combo.currentText(),
                'taste_description': self.taste_edit.toPlainText(),
                'price': price,
                'package_volume': volume
            }
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Проверьте правильность ввода цены и объёма")
            return None


class CoffeeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Информация о кофе")
        self.setGeometry(100, 100, 900, 500)
        self.conn = sqlite3.connect(":memory:")
        self.create_database()
        self.insert_sample_data()
        self.setup_ui()
        self.load_data()

    def create_database(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE coffee (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roast_degree TEXT NOT NULL,
                ground_or_beans TEXT NOT NULL,
                taste_description TEXT,
                price REAL NOT NULL,
                package_volume INTEGER NOT NULL
            )
        ''')
        self.conn.commit()

    def insert_sample_data(self):
        sample_data = [
            ("Эфиопский Иргачефф", "Светлая", "Молотый", "Цитрусовые нотки, цветочный аромат", 850.0, 250),
            ("Колумбия Супремо", "Средняя", "В зернах", "Карамель, орехи, шоколад", 950.0, 500),
            ("Бразилия Сантос", "Тёмная", "Молотый", "Шоколад, орехи, низкая кислотность", 780.0, 250),
            ("Кения АА", "Светлая", "В зернах", "Ягодные нотки, вино, цитрус", 1200.0, 300),
            ("Суматра Манделинг", "Тёмная", "Молотый", "Пряности, травы, полное тело", 1100.0, 400)
        ]
        cursor = self.conn.cursor()
        cursor.executemany('''
            INSERT INTO coffee (name, roast_degree, ground_or_beans, taste_description, price, package_volume)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_data)
        self.conn.commit()
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Название сорта", "Степень обжарки",
            "Молотый/В зернах", "Описание вкуса", "Цена (руб)", "Объём упаковки (г)"
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 2, 3, 5, 6]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("Добавить запись")
        self.add_button.clicked.connect(self.add_record)
        self.edit_button = QPushButton("Редактировать запись")
        self.edit_button.clicked.connect(self.edit_record)
        self.refresh_button = QPushButton("Обновить данные")
        self.refresh_button.clicked.connect(self.load_data)
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.refresh_button)
        button_layout.addStretch()
        layout.addWidget(self.table)
        layout.addLayout(button_layout)
        self.table.itemDoubleClicked.connect(self.edit_record)

    def load_data(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM coffee ORDER BY id")
        rows = cursor.fetchall()
        self.table.setRowCount(0)
        for row_number, row_data in enumerate(rows):
            self.table.insertRow(row_number)
            for column_number, data in enumerate(row_data):
                item = QTableWidgetItem(str(data))
                if column_number in [0, 5, 6]:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row_number, column_number, item)

    def add_record(self):
        dialog = CoffeeEditDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if data:
                try:
                    cursor = self.conn.cursor()
                    cursor.execute('''
                        INSERT INTO coffee (name, roast_degree, ground_or_beans, taste_description, price, package_volume)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (data['name'], data['roast_degree'], data['ground_or_beans'],
                          data['taste_description'], data['price'], data['package_volume']))
                    self.conn.commit()
                    self.load_data()
                    QMessageBox.information(self, "Успех", "Запись успешно добавлена")
                except Exception as e:
                    QMessageBox.critical(self, "Ошибка", f"Не удалось добавить запись: {str(e)}")

    def edit_record(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Предупреждение", "Выберите запись для редактирования")
            return
        record_id = int(self.table.item(current_row, 0).text())
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM coffee WHERE id = ?", (record_id,))
        record = cursor.fetchone()
        if record:
            dialog = CoffeeEditDialog(self, record)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                data = dialog.get_data()
                if data:
                    try:
                        cursor.execute('''
                            UPDATE coffee 
                            SET name=?, roast_degree=?, ground_or_beans=?, 
                                taste_description=?, price=?, package_volume=?
                            WHERE id=?
                        ''', (data['name'], data['roast_degree'], data['ground_or_beans'],
                              data['taste_description'], data['price'], data['package_volume'],
                              record_id))
                        self.conn.commit()
                        self.load_data()
                        QMessageBox.information(self, "Успех", "Запись успешно обновлена")
                    except Exception as e:
                        QMessageBox.critical(self, "Ошибка", f"Не удалось обновить запись: {str(e)}")

    def closeEvent(self, event):
        self.conn.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = CoffeeApp()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
