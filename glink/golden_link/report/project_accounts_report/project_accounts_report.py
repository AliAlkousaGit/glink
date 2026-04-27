# Copyright (c) 2013, watermelonUAE and contributors
# For license information, please see license.txt

import frappe
import json
import functools
import math
import re

from frappe import _

from datetime import datetime # from python std library
from frappe.utils import add_to_date

def execute(filters=None):
    columns, data = [], []
    columns = get_colums(filters)
    data = get_data(filters)
    return columns, data


def get_colums(filters):

    columns = [
         {
            "fieldname": "project",
            "label": _("Project"),
            "fieldtype": "Link",
            "options": "Project",
            "width": 300,
        },
        {
            "fieldname": "so",
            "label": _("Sales Order"),
            "fieldtype": "Float",
            "width": 150,
        },
       
        {
            "fieldname": "sinv",
            "label": _("Sales Invoice"),
            "fieldtype": "Float",
            "width": 150,
        },
        {
            "fieldname": "Receipt",
            "label": _("Receipt Amount"),
            "fieldtype": "Float",
            "width": 150,
        },
        
        {
            "fieldname": "PO",
            "label": _("PO Amount"),
            "fieldtype": "Float",
            "width": 150,
        },
        {
            "fieldname": "pay",
            "label": _("Paid Amount"),
            "fieldtype": "Float",
            "width": 150,
        },
        {
            "fieldname": "oexp",
            "label": _("Other Expense"),
            "fieldtype": "Float",
            "width": 150,
        }
        
    ]
    return columns

    

def get_data(filters):
    
    data=[]
    conditions = ""
    tRow=[]
    get_RecValue = 0.00
    fulllist = []
   
    
    if filters.get("company"):
        
        company = filters.get("company")
        
        #doc = frappe.get_doc('Project', project)
        #poValue = get_poValue(project)
        #get_RecValue = get_ReceiptValue(project)
        #poValueWO = get_poValueWO(project)
        #piValue = get_piValue(project)
        data = frappe.db.sql("""SELECT name, project_name FROM `tabProject` WHERE status="Open" AND company = %s ORDER BY creation """,(company), as_dict=1,)
        
       # frappe.errprint(get_RecValue[0])
        for x in data:
            Receipt = 0
            x["project"]=x['name']
            x["so"]= get_SOValue(x['name'])
            sinv=get_SIValue(x['name'])
            x["sinv"]=sinv
            Receipt=get_ReceiptValue(x['name'])
            x["Receipt"]=Receipt
            frappe.errprint(sinv)
            if sinv is not None and Receipt is not None:
                x["Balance"]=float(sinv) - float(Receipt)
            x["PO"]=get_poValue(x['name'])
            
            pay=get_PayValue(x['name'])
            x["pay"]=pay
            oexp=get_oExpValue(x['name'])
            x["oexp"]=oexp
            
            fulllist.append(x)
    
    
    
    
        return fulllist
    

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
            return pos[0][0]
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

def get_SIValue(project):
    if project:
        
        pos = frappe.db.sql("""select SUM(`tabSales Invoice`.`grand_total`) from `tabSales Invoice` where `tabSales Invoice`.project = '{0}' AND  `tabSales Invoice`.docstatus = 1 """.format(project),as_list=1)
       
        if pos:
            return pos[0][0]
        else:
            return '0.00'

def get_SOValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(grand_total) from `tabSales Order` where project = '{0}' AND docstatus= 1 """.format(project),as_list=1)
        
        if pos:
            
            return pos[0][0]
        else:
            return '0.00'
            
def get_ReceiptValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(credit) from `tabGL Entry` where project = '{0}' AND docstatus= 1 AND is_cancelled = 0 AND account LIKE '%receivable%' AND credit > 0 AND voucher_type IN ('Payment Entry', 'Journal Entry') """.format(project),as_list=1)
        if pos:
            
            return pos[0][0]
        else:
            return '0.00'

def get_PayValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(debit) from `tabGL Entry` where project = '{0}' AND docstatus= 1 AND is_cancelled = 0 AND account LIKE '%Payable%' AND debit > 0 AND voucher_type IN ('Payment Entry', 'Journal Entry') """.format(project),as_list=1)
        if pos:
            
            return pos[0][0]
        else:
            return '0.00'
            
def get_oExpValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(debit) from `tabGL Entry` where project = '{0}' AND docstatus= 1 AND is_cancelled = 0 AND account NOT LIKE '%Payable%' AND debit > 0 AND voucher_type IN ('Journal Entry') """.format(project),as_list=1)
        if pos:
            
            return pos[0][0]
        else:
            return '0.00'