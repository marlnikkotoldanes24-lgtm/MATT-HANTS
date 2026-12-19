"""Pharmacy Inventory and Sales Management System - Flask app with full CRUD."""
from datetime import date, datetime
from decimal import Decimal

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from mysql.connector import Error, IntegrityError

import db

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

PAYMENT_METHODS = ["Cash", "GCash", "Maya", "Credit Card", "Debit Card"]
YES_NO = [("0", "No"), ("1", "Yes")]


def F(name, label, type="text", required=True, **kw):
    """Describe one form field."""
    return dict(name=name, label=label, type=type, required=required, **kw)


# ---------------------------------------------------------------------------
# Entity configuration: drives the list page, create form, edit form and CRUD.
# ---------------------------------------------------------------------------
ENTITIES = {
    "suppliers": dict(
        table="suppliers", pk="supplier_id", title="Suppliers", singular="supplier",
        list_sql="SELECT * FROM suppliers ORDER BY supplier_id",
        columns=[("supplier_id", "ID", "text"), ("supplier_name", "Supplier", "text"),
                 ("contact_person", "Contact person", "text"), ("email", "Email", "text"),
                 ("phone_number", "Phone", "text"), ("city", "City", "text"),
                 ("payment_terms", "Terms", "text"), ("status", "Status", "badge")],
        fields=[F("supplier_name", "Supplier name"), F("contact_person", "Contact person"),
                F("email", "Email", "email"), F("phone_number", "Phone number", "tel"),
                F("address", "Address"), F("city", "City"),
                F("country", "Country", default="Philippines"),
                F("payment_terms", "Payment terms", "select",
                  options=[(o, o) for o in ["COD", "Net 15", "Net 30", "Net 45", "Net 60"]], default="Net 30"),
                F("status", "Status", "select",
                  options=[(o, o) for o in ["Active", "Inactive", "On Hold"]], default="Active")],
    ),
    "medicines": dict(
        table="medicines", pk="medicine_id", title="Medicines", singular="medicine",
        list_sql="""SELECT m.*, s.supplier_name, (m.stock_quantity <= m.reorder_level) AS low
                    FROM medicines m JOIN suppliers s ON m.supplier_id = s.supplier_id
                    ORDER BY m.medicine_id""",
        columns=[("medicine_id", "ID", "text"), ("medicine_name", "Medicine", "text"),
                 ("generic_name", "Generic name", "text"), ("category", "Category", "text"),
                 ("dosage_form", "Form", "text"), ("unit_price", "Price", "peso"),
                 ("stock_quantity", "Stock", "stock"), ("reorder_level", "Reorder at", "text"),
                 ("expiration_date", "Expires", "date"), ("batch_number", "Batch", "text"),
                 ("requires_prescription", "Rx only", "bool"), ("supplier_name", "Supplier", "text")],
        fields=[F("supplier_id", "Supplier", "select", fk="SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name"),
                F("medicine_name", "Medicine name"), F("generic_name", "Generic name"),
                F("category", "Category"),
                F("dosage_form", "Dosage form", "select",
                  options=[(o, o) for o in ["Tablet", "Capsule", "Syrup", "Inhaler", "Spray", "Solution", "Cream", "Injection"]]),
                F("unit_price", "Unit price (PHP)", "number", step="0.01", min="0"),
                F("stock_quantity", "Stock quantity", "number", min="0", default="0"),
                F("reorder_level", "Reorder level", "number", min="0", default="20"),
                F("expiration_date", "Expiration date", "date"),
                F("batch_number", "Batch number"),
                F("requires_prescription", "Requires prescription", "select", options=YES_NO, default="0")],
    ),
    "customers": dict(
        table="customers", pk="customer_id", title="Customers", singular="customer",
        list_sql="SELECT * FROM customers ORDER BY customer_id",
        columns=[("customer_id", "ID", "text"), ("first_name", "First name", "text"),
                 ("last_name", "Last name", "text"), ("date_of_birth", "Birth date", "date"),
                 ("gender", "Gender", "text"), ("phone_number", "Phone", "text"),
                 ("email", "Email", "text"), ("address", "Address", "text"),
                 ("loyalty_points", "Points", "text"), ("senior_citizen_id", "Senior ID", "text")],
        fields=[F("first_name", "First name"), F("last_name", "Last name"),
                F("date_of_birth", "Date of birth", "date"),
                F("gender", "Gender", "select", options=[(o, o) for o in ["Male", "Female", "Other"]]),
                F("phone_number", "Phone number", "tel"),
                F("email", "Email", "email", required=False), F("address", "Address"),
                F("loyalty_points", "Loyalty points", "number", min="0", default="0"),
                F("senior_citizen_id", "Senior citizen ID", required=False)],
    ),
    "employees": dict(
        table="employees", pk="employee_id", title="Employees", singular="employee",
        list_sql="SELECT * FROM employees ORDER BY employee_id",
        columns=[("employee_id", "ID", "text"), ("first_name", "First name", "text"),
                 ("last_name", "Last name", "text"), ("role", "Role", "text"),
                 ("license_number", "PRC license", "text"), ("email", "Email", "text"),
                 ("phone_number", "Phone", "text"), ("hire_date", "Hired", "date"),
                 ("salary", "Salary", "peso"), ("employment_status", "Status", "badge")],
        fields=[F("first_name", "First name"), F("last_name", "Last name"),
                F("role", "Role", "select",
                  options=[(o, o) for o in ["Pharmacist", "Cashier", "Pharmacy Assistant", "Inventory Clerk", "Manager"]]),
                F("license_number", "PRC license number", required=False),
                F("email", "Email", "email"), F("phone_number", "Phone number", "tel"),
                F("hire_date", "Hire date", "date"),
                F("salary", "Monthly salary (PHP)", "number", step="0.01", min="0"),
                F("employment_status", "Employment status", "select",
                  options=[(o, o) for o in ["Active", "On Leave", "Resigned", "Terminated"]], default="Active")],
    ),
    "sales": dict(
        table="sales_transactions", pk="sale_id", title="Sales", singular="sale",
        list_sql="""SELECT s.*, CONCAT(c.first_name, ' ', c.last_name) AS customer,
                           CONCAT(e.first_name, ' ', e.last_name) AS employee, m.medicine_name
                    FROM sales_transactions s
                    LEFT JOIN customers c ON s.customer_id = c.customer_id
                    JOIN employees e ON s.employee_id = e.employee_id
                    JOIN medicines m ON s.medicine_id = m.medicine_id
                    ORDER BY s.sale_date DESC, s.sale_id DESC""",
        columns=[("sale_id", "ID", "text"), ("sale_date", "Date", "datetime"),
                 ("customer", "Customer", "text"), ("employee", "Served by", "text"),
                 ("medicine_name", "Medicine", "text"), ("quantity_sold", "Qty", "text"),
                 ("unit_price_at_sale", "Unit price", "peso"), ("discount_amount", "Discount", "peso"),
                 ("total_amount", "Total", "peso"), ("payment_method", "Payment", "text"),
                 ("prescription_number", "Rx no.", "text")],
        fields=[F("customer_id", "Customer", "select", required=False, blank="Walk-in customer",
                  fk="SELECT customer_id, CONCAT(first_name, ' ', last_name) FROM customers ORDER BY last_name, first_name"),
                F("employee_id", "Served by", "select",
                  fk="SELECT employee_id, CONCAT(first_name, ' ', last_name, ' (', role, ')') FROM employees WHERE employment_status = 'Active' ORDER BY last_name"),
                F("medicine_id", "Medicine", "select", fk="MEDICINE_OPTIONS"),
                F("quantity_sold", "Quantity", "number", min="1", default="1"),
                F("discount_amount", "Discount (PHP)", "number", required=False, step="0.01", min="0", default="0"),
                F("payment_method", "Payment method", "select", options=[(o, o) for o in PAYMENT_METHODS]),
                F("prescription_number", "Prescription number", required=False),
                F("sale_date", "Sale date and time", "datetime-local", required=False)],
    ),
}


# ---------------------------------------------------------------------------
# Template helpers
# ---------------------------------------------------------------------------
@app.template_filter("peso")
def peso(value):
    return "\u20b1{:,.2f}".format(value or 0)


@app.template_filter("fmtdate")
def fmtdate(value):
    return value.strftime("%b %d, %Y") if isinstance(value, (date, datetime)) else (value or "")


@app.template_filter("fmtdatetime")
def fmtdatetime(value):
    return value.strftime("%b %d, %Y %I:%M %p") if isinstance(value, datetime) else (value or "")


@app.template_filter("cell")
def cell(value):
    """Generic formatter for the SQL demo tables."""
    if value is None:
        return "-"
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")
    if isinstance(value, date):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, Decimal):
        return "{:,.2f}".format(value)
    return value


def get_cfg(key):
    cfg = ENTITIES.get(key)
    if cfg is None:
        abort(404)
    return cfg


def resolve_fields(cfg):
    """Fill <select> options from the database for foreign-key fields."""
    fields = []
    for f in cfg["fields"]:
        f = dict(f)
        if f.get("fk") == "MEDICINE_OPTIONS":
            rows = db.query("SELECT medicine_id, medicine_name, unit_price, stock_quantity, requires_prescription "
                            "FROM medicines ORDER BY medicine_name")
            f["options"] = [(str(r["medicine_id"]),
                             "{} - \u20b1{:,.2f} ({} in stock){}".format(
                                 r["medicine_name"], r["unit_price"], r["stock_quantity"],
                                 " - Rx" if r["requires_prescription"] else ""),
                             {"price": str(r["unit_price"])}) for r in rows]
        elif f.get("fk"):
            conn = db.get_connection()
            try:
                cur = conn.cursor()
                cur.execute(f["fk"])
                f["options"] = [(str(a), b, {}) for a, b in cur.fetchall()]
            finally:
                conn.close()
        elif f["type"] == "select":
            f["options"] = [(a, b, {}) for a, b in f["options"]]
        fields.append(f)
    return fields


def prefill(record, fields):
    """Turn a DB row into plain strings for the edit form."""
    values = {}
    for f in fields:
        v = record.get(f["name"])
        if isinstance(v, datetime):
            v = v.strftime("%Y-%m-%dT%H:%M") if f["type"] == "datetime-local" else v.strftime("%Y-%m-%d")
        elif isinstance(v, date):
            v = v.strftime("%Y-%m-%d")
        values[f["name"]] = "" if v is None else str(v)
    return values


def collect(cfg):
    """Read and validate submitted form values (blank optional fields become NULL)."""
    data = {}
    for f in cfg["fields"]:
        raw = (request.form.get(f["name"]) or "").strip()
        if not raw and f["required"]:
            raise ValueError("{} is required.".format(f["label"]))
        data[f["name"]] = raw or None
    return data


def friendly_db_error(err):
    if isinstance(err, IntegrityError):
        if err.errno == 1451:
            return "This record is still used by other records, so it cannot be deleted."
        if err.errno == 1062:
            return "A record with the same unique value (such as the email) already exists."
        if err.errno == 1452:
            return "The selected related record does not exist."
    return "Database error: {}".format(err)


# ---------------------------------------------------------------------------
# Sales logic: auto-calculate total and keep medicine stock in sync
# ---------------------------------------------------------------------------
def save_sale(form, sale_id=None):
    conn = db.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        customer_id = form.get("customer_id") or None
        employee_id = int(form["employee_id"])
        medicine_id = int(form["medicine_id"])
        qty = int(form.get("quantity_sold") or 0)
        discount = Decimal(form.get("discount_amount") or "0")
        rx = (form.get("prescription_number") or "").strip() or None
        sale_date = (form.get("sale_date") or "").replace("T", " ") or None
        if qty < 1:
            raise ValueError("Quantity must be at least 1.")
        if discount < 0:
            raise ValueError("Discount cannot be negative.")

        old = None
        if sale_id is not None:
            cur.execute("SELECT * FROM sales_transactions WHERE sale_id = %s FOR UPDATE", (sale_id,))
            old = cur.fetchone()
            if old is None:
                raise ValueError("Sale not found.")
            # Put the old quantity back before checking stock for the new one.
            cur.execute("UPDATE medicines SET stock_quantity = stock_quantity + %s WHERE medicine_id = %s",
                        (old["quantity_sold"], old["medicine_id"]))

        cur.execute("SELECT medicine_name, unit_price, stock_quantity, requires_prescription "
                    "FROM medicines WHERE medicine_id = %s FOR UPDATE", (medicine_id,))
        med = cur.fetchone()
        if med is None:
            raise ValueError("Selected medicine does not exist.")
        if qty > med["stock_quantity"]:
            raise ValueError("Only {} unit(s) of {} in stock.".format(med["stock_quantity"], med["medicine_name"]))
        if med["requires_prescription"] and not rx:
            raise ValueError("{} requires a prescription number.".format(med["medicine_name"]))

        price = old["unit_price_at_sale"] if old and old["medicine_id"] == medicine_id else med["unit_price"]
        gross = price * qty
        if discount > gross:
            raise ValueError("Discount cannot be larger than the sale amount (\u20b1{:,.2f}).".format(gross))
        total = gross - discount   # auto-calculated total_amount

        if old is None:
            cur.execute(
                """INSERT INTO sales_transactions (customer_id, employee_id, medicine_id, quantity_sold,
                       unit_price_at_sale, discount_amount, total_amount, payment_method,
                       prescription_number, sale_date)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (customer_id, employee_id, medicine_id, qty, price, discount, total,
                 form["payment_method"], rx, sale_date or datetime.now()))
        else:
            cur.execute(
                """UPDATE sales_transactions SET customer_id=%s, employee_id=%s, medicine_id=%s,
                       quantity_sold=%s, unit_price_at_sale=%s, discount_amount=%s, total_amount=%s,
                       payment_method=%s, prescription_number=%s, sale_date=%s
                   WHERE sale_id=%s""",
                (customer_id, employee_id, medicine_id, qty, price, discount, total,
                 form["payment_method"], rx, sale_date or old["sale_date"], sale_id))
        cur.execute("UPDATE medicines SET stock_quantity = stock_quantity - %s WHERE medicine_id = %s",
                    (qty, medicine_id))
        conn.commit()
        return total
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_sale(sale_id):
    conn = db.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT medicine_id, quantity_sold FROM sales_transactions WHERE sale_id = %s FOR UPDATE", (sale_id,))
        old = cur.fetchone()
        if old:
            cur.execute("UPDATE medicines SET stock_quantity = stock_quantity + %s WHERE medicine_id = %s",
                        (old["quantity_sold"], old["medicine_id"]))
            cur.execute("DELETE FROM sales_transactions WHERE sale_id = %s", (sale_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Dashboard and SQL demo page
# ---------------------------------------------------------------------------
@app.route("/")
def dashboard():
    stats = db.query("""SELECT
        (SELECT COUNT(*) FROM medicines) AS medicines,
        (SELECT COUNT(*) FROM medicines WHERE stock_quantity <= reorder_level) AS low_stock,
        (SELECT COUNT(*) FROM suppliers) AS suppliers,
        (SELECT COUNT(*) FROM customers) AS customers,
        (SELECT COALESCE(SUM(total_amount), 0) FROM sales_transactions) AS revenue""", one=True)
    recent = db.query("""SELECT s.sale_id, s.sale_date, CONCAT(c.first_name, ' ', c.last_name) AS customer,
                                m.medicine_name, s.quantity_sold, s.total_amount, s.payment_method
                         FROM sales_transactions s
                         LEFT JOIN customers c ON s.customer_id = c.customer_id
                         JOIN medicines m ON s.medicine_id = m.medicine_id
                         ORDER BY s.sale_date DESC, s.sale_id DESC LIMIT 8""")
    return render_template("dashboard.html", stats=stats, recent=recent)


DEMO_QUERIES = [
    ("1. SELECT with WHERE", "Medicines at or below their reorder level.",
     """SELECT medicine_id, medicine_name, generic_name, stock_quantity, reorder_level
FROM medicines
WHERE stock_quantity <= reorder_level;"""),
    ("2. SELECT with ORDER BY", "Medicines sorted by soonest expiration date.",
     """SELECT medicine_id, medicine_name, batch_number, expiration_date, stock_quantity
FROM medicines
ORDER BY expiration_date ASC;"""),
    ("3. SELECT with JOIN", "Complete sales receipt view across four tables.",
     """SELECT s.sale_id, s.sale_date,
       CONCAT(c.first_name, ' ', c.last_name) AS customer,
       CONCAT(e.first_name, ' ', e.last_name) AS cashier,
       m.medicine_name, s.quantity_sold, s.unit_price_at_sale,
       s.discount_amount, s.total_amount, s.payment_method
FROM sales_transactions s
LEFT JOIN customers c ON s.customer_id = c.customer_id
JOIN employees e ON s.employee_id = e.employee_id
JOIN medicines m ON s.medicine_id = m.medicine_id
ORDER BY s.sale_date DESC;"""),
]


@app.route("/queries")
def queries():
    results = []
    for title, description, sql in DEMO_QUERIES:
        rows = db.query(sql)
        results.append(dict(title=title, description=description, sql=sql,
                            columns=list(rows[0].keys()) if rows else [], rows=rows))
    return render_template("queries.html", results=results)


# ---------------------------------------------------------------------------
# Generic CRUD routes: /<entity>, /<entity>/add, /<entity>/edit/<id>, /<entity>/delete/<id>
# ---------------------------------------------------------------------------
@app.route("/<entity>")
def list_view(entity):
    cfg = get_cfg(entity)
    return render_template(entity + ".html", cfg=cfg, key=entity, rows=db.query(cfg["list_sql"]),
                           fields=resolve_fields(cfg), values={})


@app.route("/<entity>/add", methods=["POST"])
def add_view(entity):
    cfg = get_cfg(entity)
    try:
        if entity == "sales":
            total = save_sale(request.form)
            flash("Sale recorded. Total: \u20b1{:,.2f}. Stock updated.".format(total), "success")
        else:
            data = collect(cfg)
            cols = ", ".join(data)
            marks = ", ".join(["%s"] * len(data))
            db.execute("INSERT INTO {} ({}) VALUES ({})".format(cfg["table"], cols, marks), list(data.values()))
            flash("{} added.".format(cfg["singular"].capitalize()), "success")
    except (ValueError, KeyError, ArithmeticError) as err:
        flash(str(err) if isinstance(err, ValueError) else "Please complete every required field.", "error")
    except Error as err:
        flash(friendly_db_error(err), "error")
    return redirect(url_for("list_view", entity=entity))


@app.route("/<entity>/edit/<int:record_id>", methods=["GET", "POST"])
def edit_view(entity, record_id):
    cfg = get_cfg(entity)
    if request.method == "POST":
        try:
            if entity == "sales":
                total = save_sale(request.form, sale_id=record_id)
                flash("Sale updated. New total: \u20b1{:,.2f}.".format(total), "success")
            else:
                data = collect(cfg)
                sets = ", ".join("{} = %s".format(c) for c in data)
                db.execute("UPDATE {} SET {} WHERE {} = %s".format(cfg["table"], sets, cfg["pk"]),
                           list(data.values()) + [record_id])
                flash("{} updated.".format(cfg["singular"].capitalize()), "success")
            return redirect(url_for("list_view", entity=entity))
        except (ValueError, KeyError, ArithmeticError) as err:
            flash(str(err) if isinstance(err, ValueError) else "Please complete every required field.", "error")
        except Error as err:
            flash(friendly_db_error(err), "error")
    record = db.query("SELECT * FROM {} WHERE {} = %s".format(cfg["table"], cfg["pk"]), (record_id,), one=True)
    if record is None:
        abort(404)
    fields = resolve_fields(cfg)
    values = prefill(record, fields)
    if request.method == "POST":
        values.update({k: v for k, v in request.form.items()})
    return render_template("edit_{}.html".format(cfg["singular"]), cfg=cfg, key=entity,
                           fields=fields, values=values, record_id=record_id)


@app.route("/<entity>/delete/<int:record_id>", methods=["POST"])
def delete_view(entity, record_id):
    cfg = get_cfg(entity)
    try:
        if entity == "sales":
            delete_sale(record_id)
            flash("Sale deleted and stock restored.", "success")
        else:
            db.execute("DELETE FROM {} WHERE {} = %s".format(cfg["table"], cfg["pk"]), (record_id,))
            flash("{} deleted.".format(cfg["singular"].capitalize()), "success")
    except Error as err:
        flash(friendly_db_error(err), "error")
    return redirect(url_for("list_view", entity=entity))


@app.errorhandler(Error)
def db_down(err):
    return render_template("base.html", db_error=str(err)), 500


if __name__ == "__main__":
    app.run(debug=True)
