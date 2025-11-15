import sys
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import *
from Stok_Takip import *
import os
os.chdir("D:/python/stok")

app = QApplication(sys.argv)
windows = QMainWindow()
ui = Ui_MainWindow()
ui.setupUi(windows)
windows.show()

# VeriTabanı Bağlantisi
import sqlite3
connection = sqlite3.connect("products.db")
process = connection.cursor()
connection.commit()

process.execute("""
CREATE TABLE IF NOT EXISTS product (
    urunKodu INTEGER PRIMARY KEY,
    urunAdi TEXT,
    birimFiyati INTEGER,
    stokMiktari INTEGER,
    urunAciklamasi TEXT,
    marka TEXT,
    kategori TEXT
)
""")
connection.commit()
def validateFields(forUpdate=False):
    """
    Ürün ekleme ve güncellemede alan doğrulama yapılır.
    forUpdate=True ise ürünKodu zorunlu kontrol edilir.
    """
    productCode = ui.lneurunKodu.text().strip()
    if forUpdate and not productCode:
        QMessageBox.warning(windows, "Hata", "Güncellemek için Ürün Kodu girilmelidir!")
        return None

    if productCode:
        if not productCode.isdigit():
            QMessageBox.warning(windows, "Hata", "Ürün Kodu sadece sayı olmalıdır!")
            return None
        productCode = int(productCode)

    productName = ui.lneurunAdi.text().strip()
    if not productName:
        QMessageBox.warning(windows, "Hata", "Ürün adı boş bırakılamaz!")
        return None

    productPrice = ui.lnebirimFiyati.text().strip()
    if not productPrice or not productPrice.isdigit() or int(productPrice) <= 0:
        QMessageBox.warning(windows, "Hata", "Birim fiyatı pozitif bir sayı olmalıdır!")
        return None
    productPrice = int(productPrice)

    stock = ui.lnestokMiktari.text().strip()
    if not stock or not stock.isdigit() or int(stock) < 0:
        QMessageBox.warning(windows, "Hata", "Stok miktarı 0 veya daha büyük bir sayı olmalıdır!")
        return None
    stock = int(stock)

    brand = ui.cmbMarka.currentText().strip()
    if brand == "":
        QMessageBox.warning(windows, "Hata", "Lütfen bir marka seçin!")
        return None

    category = ui.cmbKategori.currentText().strip()
    if category == "":
        QMessageBox.warning(windows, "Hata", "Lütfen bir kategori seçin!")
        return None

    productDescription = ui.lneurunAciklama.text().strip()

    return productCode, productName, productPrice, stock, productDescription, brand, category

def recordAdd():
    fields = validateFields()
    if fields is None:
        return  

    ProductCode, ProductName, ProductPrice, Stock, ProductDescription, Brand, Category = fields
    try:
        process.execute(
            """INSERT INTO product
               (urunKodu, urunAdi, birimFiyati, stokMiktari, urunAciklamasi, marka, kategori)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (ProductCode, ProductName, ProductPrice, Stock, ProductDescription, Brand, Category)
        )
        connection.commit()
        ui.statusbar.showMessage("Kayıt başarıyla eklendi", 8000)
        recordList()

        ui.lneurunKodu.clear()
        ui.lneurunAdi.clear()
        ui.lnebirimFiyati.clear()
        ui.lnestokMiktari.clear()
        ui.lneurunAciklama.clear()
        ui.cmbMarka.setCurrentIndex(-1)
        ui.cmbKategori.setCurrentIndex(-1)
        
    except Exception as error:
        ui.statusbar.showMessage("Kayıt eklenemedi: " + str(error), 8000)

def recordList():
    ui.tblListele.clear()
    ui.tblListele.setColumnCount(7)
    ui.tblListele.setHorizontalHeaderLabels(
        ("Ürün Kodu", "Ürün Adı", "Ürün Fiyatı", "Stok Miktarı",
         "Ürün Açıklaması", "Marka", "Kategori")
    )
    ui.tblListele.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    process.execute("SELECT * FROM product")
    allRecords = process.fetchall()

    ui.tblListele.setRowCount(0)
    for rowIndex, rowData in enumerate(allRecords):
        ui.tblListele.insertRow(rowIndex)
        for colIndex, value in enumerate(rowData):
            ui.tblListele.setItem(rowIndex, colIndex, QTableWidgetItem(str(value)))

def fillProductCode(row, column):
    productCodeItem = ui.tblListele.item(row, 0)
    if productCodeItem:
        ui.lneurunKodu.setText(productCodeItem.text())
recordList()

def CategoryList():
    listCategory = ui.cmbKategoriListele.currentText()
    process.execute("SELECT * FROM product WHERE kategori=?", (listCategory,))
    selectedCategory = ui.cmbKategoriListele.currentText()
    if selectedCategory == "Tümü":
        query = "SELECT * FROM product"
        process.execute(query)
    ui.tblListele.setRowCount(0)
    ui.tblListele.setColumnCount(7)
    ui.tblListele.setHorizontalHeaderLabels(
        ("Ürün Kodu", "Ürün Adı", "Ürün Fiyatı", "Stok Miktarı",
         "Ürün Açıklaması", "Marka", "Kategori")
    )
    ui.tblListele.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    for indexLine, record in enumerate(process.fetchall()):
        ui.tblListele.insertRow(indexLine)
        for indexColumn, value in enumerate(record):
            ui.tblListele.setItem(indexLine, indexColumn, QTableWidgetItem(str(value)))

def RecordDelete():
    deleteMessage = QMessageBox.question(
        windows, "Silme Onayı", "Bu kaydı silmek istiyor musunuz?",
        QMessageBox.Yes | QMessageBox.No
    )
    if deleteMessage == QMessageBox.Yes:
        selected = ui.tblListele.selectedItems()
        if not selected:
            ui.statusbar.showMessage("Lütfen silinecek kaydı seçin!", 5000)
            return

        productCode = selected[0].text()

        try:
            process.execute("DELETE FROM product WHERE urunKodu=?", (productCode,))
            connection.commit()
            ui.statusbar.showMessage("Kayıt başarıyla silindi", 5000)
            recordList()
        except Exception as error:
            ui.statusbar.showMessage("Silme hatası: " + str(error), 8000)

def RecordUpdate():
    updateMessage = QMessageBox.question(
        windows,
        "Güncelleme Onayı",
        "Güncellemek istediğinizden emin misiniz?",
        QMessageBox.Yes | QMessageBox.No
    )

    if updateMessage != QMessageBox.Yes:
        return
    try:
        productCode = ui.lneurunKodu.text().strip()
        productName = ui.lneurunAdi.text().strip()
        productPrice = ui.lnebirimFiyati.text().strip()
        stock = ui.lnestokMiktari.text().strip()
        brand = ui.cmbMarka.currentText().strip()
        productDescription = ui.lneurunAciklama.text().strip()
        category = ui.cmbKategori.currentText().strip()


        if productCode == "":
            QMessageBox.warning(windows, "Hata", "Ürün kodu boş olamaz!")
            return

        if productPrice != "" and not productPrice.isdigit():
            QMessageBox.warning(windows, "Hata", "Birim fiyatı sayı olmalı!")
            return

        if stock != "" and not stock.isdigit():
            QMessageBox.warning(windows, "Hata", "Stok miktarı sayı olmalı!")
            return

        if (productName == "" and productPrice == "" and stock == "" and 
                brand == "" and productDescription == "" and category == ""):
            QMessageBox.warning(windows, "Uyarı", "Güncellenecek hiçbir bilgi yok!")
            return

        updates = []
        values = []

        if productName != "":
            updates.append("urunAdi=?")
            values.append(productName)

        if productPrice != "":
            updates.append("birimFiyati=?")  
            values.append(productPrice)

        if stock != "":
            updates.append("stokMiktari=?")
            values.append(stock)

        if productDescription != "":
            updates.append("urunAciklamasi=?")
            values.append(productDescription)

        if brand != "":
            updates.append("marka=?")
            values.append(brand)

        if category != "":
            updates.append("kategori=?")
            values.append(category)

        sql = "UPDATE product SET " + ",".join(updates) + " WHERE urunKodu=?"
        values.append(productCode)

        process.execute(sql, values)
        connection.commit()

        recordList()
        QMessageBox.information(windows, "Başarılı", "Kayıt başarıyla güncellendi.")

    except Exception as error:
        QMessageBox.critical(windows, "Hata", f"Güncelleme sırasında hata oluştu:\n{error}")

def recordSell():
    selectedItems = ui.tblListele.selectedItems()
    
    if not selectedItems:
        ui.statusbar.showMessage("Lütfen satış yapmak için bir ürün seçin", 5000)
        return

    productCode = selectedItems[0].text()

    sellAmount, ok = QInputDialog.getInt(
        windows, "Ürün Satışı", "Kaç adet satıldı?", 1, 1
    )

    if ok:
        process.execute("SELECT stokMiktari FROM product WHERE urunKodu = ?", (productCode,))
        result = process.fetchone()
        if result:
            currentStock = result[0]
            
            if sellAmount > currentStock:
                ui.statusbar.showMessage("Yeterli stok yok!", 5000)
                return
            
            newStock = currentStock - sellAmount
            process.execute("UPDATE product SET stokMiktari = ? WHERE urunKodu = ?", (newStock, productCode))
            connection.commit()
            
            recordList()
            ui.statusbar.showMessage(f"{sellAmount} adet satıldı, kalan stok: {newStock}", 5000)
        else:
            ui.statusbar.showMessage("Ürün bulunamadı!", 5000)

# BUTTON 
ui.btnEkle.clicked.connect(recordAdd)
ui.btnListele.clicked.connect(recordList)
ui.btnKategoriListele.clicked.connect(CategoryList)
ui.btnSil.clicked.connect(RecordDelete)
ui.btnGuncelle.clicked.connect(RecordUpdate)
ui.urunSatis.clicked.connect(recordSell)
ui.tblListele.cellClicked.connect(fillProductCode)
sys.exit(app.exec_())
