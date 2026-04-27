import frappe
from frappe import _

def execute(filters=None):
    columns = get_columns()
    conditions = get_conditions(filters)
    data = get_data(conditions, filters)
    
    return columns, data, "", None, None

def get_data(conditions, filters):    
    if not filters.project:
        return []

    project = filters.project
    
    purchase_invoice_data = frappe.db.sql(
        """
        SELECT SUM(pii.amount) AS debit, pii.expense_account AS account, pii.item_code, pii.item_name,
               pi.name AS voucher_no, 'Purchase Invoice' AS voucher_type, 
               DATE_FORMAT(pi.posting_date, '%%d-%%m-%%Y') AS posting_date, pii.project
        FROM `tabPurchase Invoice Item` pii
        JOIN `tabPurchase Invoice` pi ON pii.parent = pi.name
        WHERE pii.project = %s AND pii.docstatus = 1 
              AND pii.expense_account != 'Temporary Opening Account - BHGC' 
        GROUP BY pii.item_code 
        ORDER BY pii.expense_account
        """, (project,), as_dict=1)
    
    journal_sales_data = frappe.db.sql(
        """
        SELECT gl.account, gl.debit, gl.credit, gl.remarks AS item_name, gl.voucher_no, gl.voucher_type,  
               DATE_FORMAT(gl.posting_date, '%%d-%%m-%%Y') AS posting_date, gl.project
        FROM `tabGL Entry` gl 
        WHERE gl.project = %s AND gl.debit > 0 AND gl.voucher_type = 'Journal Entry' 
              AND gl.docstatus = 1 AND gl.is_cancelled = 0 AND gl.account != 'Temporary Opening Account - BHGC' 
        UNION
        SELECT si.debit_to AS account, 0 AS debit, si.grand_total AS credit, si.customer_name AS item_name,
               si.name AS voucher_no, 'Sales Invoice' AS voucher_type, 
               DATE_FORMAT(si.posting_date, '%%d-%%m-%%Y') AS posting_date, si.project 
        FROM `tabSales Invoice` si 
        WHERE si.project = %s AND si.docstatus = 1
        UNION
        SELECT gl.account, gl.debit, gl.credit, gl.remarks AS item_name, gl.voucher_no, gl.voucher_type,  
               DATE_FORMAT(gl.posting_date, '%%d-%%m-%%Y') AS posting_date, gl.project
        FROM `tabGL Entry` gl 
        WHERE gl.project = %s AND gl.credit > 0 AND gl.against_voucher_type = 'Sales Invoice' 
              AND gl.docstatus = 1 AND gl.is_cancelled = 0
        """, (project, project, project), as_dict=1)
    
    purchase_order_data = frappe.db.sql(
        """
        SELECT po.supplier_name AS account, po.grand_total AS debit,
               DATE_FORMAT(po.transaction_date, '%%d-%%m-%%Y') AS posting_date, po.project, 
               'Purchase Order' AS voucher_type, po.name AS voucher_no 
        FROM `tabPurchase Order` po 
        WHERE po.project = %s AND po.docstatus = 1 
              AND po.workflow_state IN ('Approved') 
        ORDER BY po.transaction_date
        """, (project,), as_dict=1)
    
    full_list = []
    
    for record in purchase_order_data:
        record["amount"] = record["debit"]
        full_list.append(record)
    
    #for record in purchase_invoice_data:
        #record["amount"] = record["debit"]
        #record["item_name"] = f"{record['item_code']} - {record['item_name']}"
        #full_list.append(record)
    
    for record in journal_sales_data:
        record["incomevat"] = record["credit"]
        record["amount"] = record["debit"]
        full_list.append(record)
    
    return full_list

def get_columns():
    return [
        {"fieldname": "account", "label": _( "Account"), "fieldtype": "Link", "options": "Account", "width": 350},
        {"fieldname": "posting_date", "label": _("Date"), "fieldtype": "Data", "width": 150},
        {"fieldname": "voucher_no", "label": _( "Voucher No"), "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 150},
        {"fieldname": "voucher_type", "label": _( "Voucher Type"), "fieldtype": "Data", "width": 150},
        {"fieldname": "incomevat", "label": _( "Income Amount"), "fieldtype": "Float", "width": 180},
        {"fieldname": "debit", "label": _( "Expense Amount"), "fieldtype": "Float", "width": 150},
    ]

def get_conditions(filters):
    return f" gl.project = '{filters.project}' " if filters.project else ""