# Copyright (c) 2013, watermelonUAE and contributors
# For license information, please see license.txt

# import frappe

from __future__ import unicode_literals
import frappe
import datetime
from frappe.utils import flt, cint, nowdate,get_datetime, date_diff, today
from erpnext.accounts.utils import get_currency_precision

def execute(filters=None):
    columns, data = [], []
    columns = get_colums(filters)
    data = get_data(filters)
    return columns, data


def get_colums(filters):

    columns =[     ("Description") + "::280",
                   ("Amount") + ":Float:180",
                   ("Invoiced Amount") + ":Float:180",
                   ("%") + "::50",
                   ("Receipt") + ":Float:180",
                   ("%") + "::80",
             ]
                    
    return columns
    

def get_data(filters):
     
    data=[]
    conditions = ""                   
    tRow=[]
    get_RecValue = 0.00
    
    if filters.get("project"):
        project = filters.get("project")
        
        doc = frappe.get_doc('Project', project)
        poValue = get_poValue(project)
        get_RecValue = get_ReceiptValue(project)
        poValueWO = get_poValueWO(project)
        piValue = get_piValue(project)

       # frappe.errprint(project)
       # frappe.errprint(get_RecValue[0])
    data=[
            ["Project value", doc.total_sales_amount, doc.total_billed_amount, "", get_RecValue[0], ""],
            ["", "", "", "", "", ""],
            ["<b>Total</b>", doc.total_sales_amount, doc.total_billed_amount, "", get_RecValue[0], ""],
            ["", "", "", "", "", ""],
            ["Project budget for purchase", doc.purchase_budget, "", "", "", ""],
            ["Spendable based on budget", 	doc.spendable_budget, "", "", "", ""],
            ["", "", "", "", "", ""],
            ["<b><u>Total Expenses</u></b>", "", "", "", "", ""],
            ["Total Purchase Order Value", poValueWO[0], "", "", "", ""],
            ["Total Purchase Invoice Value ", piValue[0], "", "", "", ""],
            ["Material Purchase", doc.total_purchase_cost, "", "", "", ""],
            ["Other Project Expense", "", "", "", "", ""],
            ["Labour Cost", doc.total_costing_amount, "", "", "", ""],
            ["<b><u>Total </u></b>", (poValueWO[0] + doc.total_purchase_cost + doc.total_costing_amount), "", "", "", ""],
    ]
    
    
    
    return data
    

def get_projCost(project):
    if project:
        pos = frappe.db.sql("""select `tabPurchase Order`.`supplier_name` from `tabPurchase Order Item` LEFT JOIN `tabPurchase Order` ON (`tabPurchase Order`.`name` = `tabPurchase Order Item`.`parent`)  where `tabPurchase Order Item`.sales_order_item = '{0}' """.format(so_item),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '-'
            

def get_poValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabPurchase Order Item`.`base_net_amount`) from `tabPurchase Order Item` where `tabPurchase Order Item`.project = '{0}' """.format(project),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '0.00'
def get_poValueWO(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabPurchase Order Item`.`base_net_amount` - `tabPurchase Order Item`.`billed_amt` ) from `tabPurchase Order Item` where `tabPurchase Order Item`.project = '{0}' """.format(project),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '0.00'

def get_piValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabPurchase Invoice Item`.`base_net_amount` - `tabPurchase Invoice Item`.`amount` ) from `tabPurchase Invoice Item` where `tabPurchase Invoice Item`.project = '{0}' """.format(project),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '0.00'

def get_ReceiptValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabSales Invoice`.`grand_total`) from `tabSales Invoice` where `tabSales Invoice`.project = '{0}' AND  `tabSales Invoice`.status = 'Paid' """.format(project),as_list=1)

        if pos:
            
            return pos[0]
        else:
            return '0.00'