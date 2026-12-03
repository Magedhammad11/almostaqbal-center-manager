# Al-Mostaqbal Center Manager · نظام المستقبل

> **English summary.** An offline Arabic (RTL) desktop app for running a phone and accessories shop: inventory,
> phones and products (add / edit / delete), customers and suppliers, sales with product returns (original invoice
> number, reason, refund method, stock put back), purchases, maintenance, software services, expenses, reports and
> settings. Built with **Python, PySide6 (Qt) and SQLite**; work in progress (v0.2).
>
> © 2026 Maged Magdi Hammad. All rights reserved — published for viewing and evaluation only, see [LICENSE](LICENSE).

---

## الإصدار 0.1

برنامج Desktop عربي Offline لإدارة سنترال «المستقبل».

## التقنية
- Python
- PySide6
- SQLite
- واجهة RTL عربية
- لا يعتمد على الإنترنت

## التشغيل
1. ثبّت Python 3.11 أو أحدث.
2. من داخل مجلد المشروع:
   `pip install -r requirements.txt`
3. شغّل:
   `python main.py`

قاعدة البيانات تُنشأ تلقائيًا في `data/almostaqbal.db`.

هذا الإصدار هو بداية التنفيذ: هيكل التطبيق + قاعدة البيانات الأساسية + التنقل بين الوحدات + الجرد الأولي.

## جديد في v0.2
- تعديل المنتجات والإكسسوارات.
- حذف المنتجات.
- تسجيل استرجاع المنتج.
- حفظ رقم فاتورة البيع الأصلية وسبب الاسترجاع وطريقة رد المبلغ.
- إعادة كمية المنتج للمخزون عند تسجيل الاسترجاع.
- سجل مستقل لعمليات الاسترجاع.
