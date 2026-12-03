from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QLineEdit, QComboBox, QFormLayout, QMessageBox, QDoubleSpinBox, QSpinBox, QFrame
from PySide6.QtCore import Qt
from .db import connect

class BasePage(QWidget):
    title = ""
    def __init__(self, db_path, parent=None):
        super().__init__(parent)
        self.db_path = db_path
        self.layout = QVBoxLayout(self)
        head = QHBoxLayout()
        self.title_label = QLabel(self.title)
        self.title_label.setObjectName("pageTitle")
        head.addWidget(self.title_label)
        head.addStretch()
        self.layout.addLayout(head)

    def add_card(self, text):
        card = QFrame()
        card.setObjectName("card")
        l = QVBoxLayout(card)
        lab = QLabel(text)
        lab.setWordWrap(True)
        l.addWidget(lab)
        self.layout.addWidget(card)
        return card

class DashboardPage(BasePage):
    title = "لوحة التحكم"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("مرحبًا بك في نظام المستقبل لإدارة السنترال.")
        self.refresh()
    def refresh(self):
        pass

class InventoryPage(BasePage):
    title = "الجرد والإدخال الأولي"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("هذه الصفحة تبدأ فارغة عند تثبيت النظام. استخدمها لإدخال بيانات المخزون الفعلية للمحل.")

class PhonesPage(BasePage):
    title = "الموبايلات"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("إدارة أجهزة الموبايلات: جهاز مستقل لكل IMEI، مع دعم الشراء من الموردين والعملاء وبيع الجهاز وربط IMEI بالفاتورة.")

class ProductsPage(BasePage):
    title = "المنتجات والإكسسوارات"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.form = QFormLayout()
        self.name = QLineEdit()
        self.barcode = QLineEdit()
        self.category = QLineEdit()
        self.purchase = QDoubleSpinBox(); self.purchase.setMaximum(10_000_000); self.purchase.setDecimals(2)
        self.sale = QDoubleSpinBox(); self.sale.setMaximum(10_000_000); self.sale.setDecimals(2)
        self.qty = QDoubleSpinBox(); self.qty.setMaximum(10_000_000); self.qty.setDecimals(2)
        self.reorder = QDoubleSpinBox(); self.reorder.setMaximum(10_000_000); self.reorder.setDecimals(2)
        for label, widget in [
            ("اسم المنتج", self.name), ("الباركود", self.barcode), ("التصنيف", self.category),
            ("سعر الشراء", self.purchase), ("سعر البيع", self.sale),
            ("الكمية", self.qty), ("حد التنبيه", self.reorder)
        ]:
            self.form.addRow(label, widget)
        self.save_btn = QPushButton("إضافة المنتج")
        self.save_btn.clicked.connect(self.save_product)
        self.edit_btn = QPushButton("تعديل المنتج المحدد")
        self.edit_btn.clicked.connect(self.edit_selected)
        self.delete_btn = QPushButton("حذف المنتج المحدد")
        self.delete_btn.clicked.connect(self.delete_selected)
        buttons = QHBoxLayout()
        buttons.addWidget(self.save_btn); buttons.addWidget(self.edit_btn); buttons.addWidget(self.delete_btn)
        self.layout.addLayout(self.form); self.layout.addLayout(buttons)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID","المنتج","الباركود","التصنيف","شراء","بيع","الكمية"])
        self.table.cellClicked.connect(self.load_selected)
        self.layout.addWidget(self.table)
        self.refresh()

    def refresh(self):
        with connect(self.db_path) as c:
            rows = c.execute("SELECT id,name,barcode,category,purchase_price,sale_price,quantity FROM products ORDER BY id DESC").fetchall()
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for col, value in enumerate(row):
                self.table.setItem(r, col, QTableWidgetItem(str(value if value is not None else "")))

    def load_selected(self, row, _col):
        self.name.setText(self.table.item(row,1).text())
        self.barcode.setText(self.table.item(row,2).text())
        self.category.setText(self.table.item(row,3).text())
        self.purchase.setValue(float(self.table.item(row,4).text()))
        self.sale.setValue(float(self.table.item(row,5).text()))
        self.qty.setValue(float(self.table.item(row,6).text()))

    def save_product(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "تنبيه", "اكتب اسم المنتج أولاً.")
            return
        with connect(self.db_path) as c:
            c.execute("""INSERT INTO products(name,barcode,category,purchase_price,sale_price,quantity,reorder_level)
                         VALUES(?,?,?,?,?,?,?)""",
                      (self.name.text().strip(), self.barcode.text().strip() or None,
                       self.category.text().strip() or "عام", self.purchase.value(),
                       self.sale.value(), self.qty.value(), self.reorder.value()))
            c.commit()
        self.clear_form(); self.refresh()

    def edit_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "تعديل", "اختر منتجًا من الجدول أولاً.")
            return
        pid = int(self.table.item(row,0).text())
        with connect(self.db_path) as c:
            c.execute("""UPDATE products SET name=?, barcode=?, category=?, purchase_price=?,
                         sale_price=?, quantity=?, reorder_level=? WHERE id=?""",
                      (self.name.text().strip(), self.barcode.text().strip() or None,
                       self.category.text().strip() or "عام", self.purchase.value(),
                       self.sale.value(), self.qty.value(), self.reorder.value(), pid))
            c.commit()
        self.refresh()

    def delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        pid = int(self.table.item(row,0).text())
        ans = QMessageBox.question(self, "تأكيد الحذف", "هل تريد حذف المنتج؟")
        if ans == QMessageBox.StandardButton.Yes:
            with connect(self.db_path) as c:
                c.execute("DELETE FROM products WHERE id=?", (pid,))
                c.commit()
            self.refresh()

    def clear_form(self):
        for w in [self.name, self.barcode, self.category]:
            w.clear()
        for w in [self.purchase, self.sale, self.qty, self.reorder]:
            w.setValue(0)

class CustomersPage(BasePage):
    title = "العملاء"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("قاعدة بيانات العملاء: الاسم، الهاتف، العنوان، المبيعات، المديونية والدفعات.")

class SuppliersPage(BasePage):
    title = "الموردون"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("إدارة الموردين ومشتريات الموبايلات والإكسسوارات وقطع الغيار.")

class SalesPage(BasePage):
    title = "المبيعات والاسترجاع"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("المبيعات تشمل الاسترجاع. عند استرجاع منتج يتم تسجيل عملية استرجاع مستقلة، وإعادة الكمية للمخزون وحساب قيمة المبلغ المرتجع.")

        self.return_form = QFormLayout()
        self.invoice_no = QLineEdit()
        self.item_name = QLineEdit()
        self.qty = QDoubleSpinBox(); self.qty.setMinimum(0.01); self.qty.setMaximum(1_000_000); self.qty.setDecimals(2); self.qty.setValue(1)
        self.unit_price = QDoubleSpinBox(); self.unit_price.setMaximum(10_000_000); self.unit_price.setDecimals(2)
        self.reason = QLineEdit()
        self.refund_method = QComboBox()
        self.refund_method.addItems(["نقدي", "Visa / Mastercard", "InstaPay", "Vodafone Cash", "تحويل بنكي", "خصم من مديونية العميل"])
        self.return_form.addRow("رقم فاتورة البيع الأصلية", self.invoice_no)
        self.return_form.addRow("اسم المنتج", self.item_name)
        self.return_form.addRow("الكمية المرتجعة", self.qty)
        self.return_form.addRow("سعر الوحدة", self.unit_price)
        self.return_form.addRow("سبب الاسترجاع", self.reason)
        self.return_form.addRow("طريقة رد المبلغ", self.refund_method)
        self.layout.addLayout(self.return_form)

        btn = QPushButton("تسجيل الاسترجاع وإعادة الكمية للمخزون")
        btn.clicked.connect(self.register_return)
        self.layout.addWidget(btn)

        self.returns_table = QTableWidget(0, 7)
        self.returns_table.setHorizontalHeaderLabels(
            ["رقم الاسترجاع","فاتورة البيع","المنتج","الكمية","المبلغ المرتجع","طريقة الرد","التاريخ"]
        )
        self.layout.addWidget(self.returns_table)
        self.refresh_returns()

    def register_return(self):
        if not self.invoice_no.text().strip() or not self.item_name.text().strip():
            QMessageBox.warning(self, "بيانات ناقصة", "أدخل رقم فاتورة البيع واسم المنتج.")
            return
        refund = self.qty.value() * self.unit_price.value()
        if refund <= 0:
            QMessageBox.warning(self, "قيمة غير صحيحة", "يجب أن تكون قيمة الاسترجاع أكبر من صفر.")
            return

        with connect(self.db_path) as c:
            sale = c.execute("SELECT id, customer_id FROM sales WHERE invoice_no=?",
                             (self.invoice_no.text().strip(),)).fetchone()
            sale_id = sale["id"] if sale else None
            customer_id = sale["customer_id"] if sale else None

            cur = c.execute("""INSERT INTO sales_returns
                (return_no, original_sale_id, customer_id, total_refund, refund_method, reason)
                VALUES (?,?,?,?,?,?)""",
                (self._next_return_no(c), sale_id, customer_id, refund,
                 self.refund_method.currentText(), self.reason.text().strip()))

            return_id = cur.lastrowid
            c.execute("""INSERT INTO sales_return_items
                (return_id, item_type, item_name, quantity, unit_price, refund_total)
                VALUES (?,?,?,?,?,?)""",
                (return_id, "product", self.item_name.text().strip(), self.qty.value(),
                 self.unit_price.value(), refund))

            # Return products to stock. We intentionally match by name because
            # this first UI does not yet require selecting the original sale item.
            product = c.execute("SELECT id FROM products WHERE name=?",
                                (self.item_name.text().strip(),)).fetchone()
            if product:
                c.execute("UPDATE products SET quantity = quantity + ? WHERE id=?",
                          (self.qty.value(), product["id"]))

            c.commit()

        QMessageBox.information(self, "تم الاسترجاع", f"تم تسجيل الاسترجاع بقيمة {refund:.2f} جنيه.")
        self.invoice_no.clear(); self.item_name.clear(); self.reason.clear()
        self.qty.setValue(1); self.unit_price.setValue(0)
        self.refresh_returns()

    def _next_return_no(self, c):
        row = c.execute("SELECT COUNT(*) AS n FROM sales_returns").fetchone()
        return f"RET-{int(row['n'])+1:06d}"

    def refresh_returns(self):
        with connect(self.db_path) as c:
            rows = c.execute("""SELECT r.return_no, s.invoice_no, i.item_name, i.quantity,
                                r.total_refund, r.refund_method, r.return_date
                                FROM sales_returns r
                                LEFT JOIN sales s ON s.id=r.original_sale_id
                                JOIN sales_return_items i ON i.return_id=r.id
                                ORDER BY r.id DESC""").fetchall()
        self.returns_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for col, value in enumerate(row):
                self.returns_table.setItem(r, col, QTableWidgetItem(str(value if value is not None else "")))

class PurchasesPage(BasePage):
    title = "المشتريات"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("المشتريات: موبايلات من الموردين والعملاء، وإكسسوارات من الموردين.")

class MaintenancePage(BasePage):
    title = "الصيانة"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("أوامر الصيانة: بقطع غيار أو بدون قطع غيار، مع تكلفة القطع، السعر اليدوي، المدفوع والمتبقي وحالة الإصلاح.")

class SoftwarePage(BasePage):
    title = "خدمات السوفت"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("خدمات السوفت: تحديث نظام، فك FRP، فلاش، تنزيل نظام، نسخ احتياطي، استعادة بيانات وبرمجة. السعر متغير لكل عملية.")

class ExpensesPage(BasePage):
    title = "المصروفات"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("تسجيل مصروفات المحل مع التصنيف والمبلغ والتاريخ والسبب والملاحظات.")

class ReportsPage(BasePage):
    title = "التقارير"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("التقارير ستشمل المبيعات، المشتريات، الأرباح، المخزون المنخفض، العملاء والموردين، الصيانة والخدمات.")

class SettingsPage(BasePage):
    title = "الإعدادات"
    def __init__(self, db_path, parent=None):
        super().__init__(db_path, parent)
        self.add_card("إعدادات النظام والنسخ الاحتياطي والاستعادة وإدارة بيانات المحل.")
