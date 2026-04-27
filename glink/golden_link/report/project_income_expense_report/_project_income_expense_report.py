# Copyright (c) 2023, quarry_imc and contributors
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
    columns = getColumns()
    conditions = get_conditions(filters)
    data = getData(conditions,filters)
    #return columns, data
    message=''
    chart = None
    report_summary = None

    quarryArray=[]
   
 
    #return columns, data ,None, None, None, data_to_be_printed
    return columns, data, message, chart, report_summary


def getData(conditions ,filters):    
    if filters.project:
        #data2 = frappe.db.sql(
         #   """
         #   SELECT gl.account, gl.debit as debit,gl.credit as credit, gl.remarks as item_name,gl.voucher_no as voucher_no,gl.voucher_type as voucher_type,  gl.project as project,DATE_FORMAT(gl.posting_date, '%%d-%%m-%%Y') as posting_date FROM 
         #   `tabGL Entry` gl 
         #  WHERE gl.project = %s AND gl.docstatus = 1  AND gl.is_cancelled = 0 """,(filters.project), as_dict=1,
        #)
        data = frappe.db.sql(
              """
            SELECT SUM(pii.amount) as debit, pii.expense_account as account,pi.name as voucher_no,"Purchase Invoice" as voucher_type,pii.item_code as item_code,
            DATE_FORMAT(pi.posting_date, '%%d-%%m-%%Y') as posting_date, pii.project as project,  pii.item_name as item_name FROM 
            `tabPurchase Invoice Item` pii JOIN `tabPurchase Invoice` pi ON pii.parent = pi.name
            WHERE pii.project = %s AND pii.docstatus = 1 AND pii.expense_account != 'Temporary Opening Account - BHGC' 
             GROUP BY pii.item_code ORDER BY pii.expense_account """,(filters.project), as_dict=1,
        )
   
        data3 = frappe.db.sql(
            """
            SELECT gl.account, gl.debit as debit,gl.credit as credit,gl.remarks as item_name, gl.voucher_no as voucher_no,gl.voucher_type as voucher_type,  
            gl.project as project, DATE_FORMAT(gl.posting_date, '%%d-%%m-%%Y') as posting_date FROM 
            `tabGL Entry` gl WHERE gl.project = %s AND gl.debit > 0 AND gl.voucher_type = 'Journal Entry' AND gl.docstatus = 1  
            AND gl.is_cancelled = 0 AND gl.account != 'Temporary Opening Account - BHGC' 
           UNION
           SELECT si.debit_to as account, 0 as debit, si.grand_total as credit, si.customer_name as item_name,  si.name as voucher_no, "Sales Invoice" as voucher_type, DATE_FORMAT(si.posting_date, 
            '%%d-%%m-%%Y') as posting_date, si.project as project FROM `tabSales Invoice` si WHERE si.project = %s AND si.docstatus = 1
           UNION
           SELECT gl.account, gl.debit as debit,gl.credit as credit,gl.remarks as item_name, gl.voucher_no as voucher_no,gl.voucher_type as voucher_type,  
            gl.project as project, DATE_FORMAT(gl.posting_date, '%%d-%%m-%%Y') as posting_date FROM 
            `tabGL Entry` gl WHERE gl.project = %s AND gl.credit > 0 AND gl.against_voucher_type = 'Sales Invoice' AND gl.docstatus = 1  
            AND gl.is_cancelled = 0 """,(filters.project, filters.project, filters.project), as_dict=1,
        )
       
        data5 = frappe.db.sql(
              """
            SELECT po.supplier_name as account, po.grand_total as debit,DATE_FORMAT(po.transaction_date, '%%d-%%m-%%Y') as posting_date,po.project as project, 
            "Purchase Order" as voucher_type,po.name as voucher_no FROM `tabPurchase Order`po WHERE po.project = %s AND po.docstatus = 1 AND 
            po.status IN ('To Bill','To Receive and Bill') """,(filters.project), as_dict=1, )
        fulllist = []

        for x in data5:
              #op= opening(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              #ops = opening_out(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              
              #x["account"] = x['account']
              x["amount"]=x['debit']
              x["project"]=x['project']
              x["voucher_no"]=x['voucher_no']
              x["voucher_type"]=x['voucher_type']
             # x["credit"]=x['credit']



              x["transaction_date"]=x['posting_date']
             # x["item_name"]= x['item_name']
              
              #tRow=[['11/12',5, 123, 123, 123, 123, 123, 123,123]]
              #data.extend(month)
              fulllist.append(x)      
              
        for x in data:
              #op= opening(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              #ops = opening_out(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              
              x["account"] = x['account']
              x["amount"]=x['debit']
              #x["naming_series"]=x['voucher_no']
              
             
              
              x["project"]=x['project']
              x["item_name"]=str(x['item_code']) + "-" + str(x['item_name'])
              
              #tRow=[['11/12',5, 123, 123, 123, 123, 123, 123,123]]
              #data.extend(month)
              fulllist.append(x)
              
        for x in data3:
              #op= opening(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              #ops = opening_out(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              
              x["account"] = x['account']
              x["incomevat"] = x['credit']
              x["amount"]=x['debit']
              x["project"]=x['project']
              x["voucher_no"]=x['voucher_no']
              x["voucher_type"]=x['voucher_type']
              



              x["posting_date"]=x['posting_date']
              x["item_name"]= x['item_name']
              
              #tRow=[['11/12',5, 123, 123, 123, 123, 123, 123,123]]
              #data.extend(month)
              fulllist.append(x)
        
        #for x in data3:
              #op= opening(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              #ops = opening_out(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              
         #     x["account"] = x['account']
         #     x["amount"]=x['debit']
         #     x["project"]=x['project']
         #     x["voucher_no"]=x['voucher_no']
          #    x["voucher_type"]=x['voucher_type']
              



           #   x["posting_date"]=x['posting_date']
          #    x["item_name"]= x['item_name']
              
              #tRow=[['11/12',5, 123, 123, 123, 123, 123, 123,123]]
              #data.extend(month)
           #   fulllist.append(x)
 
      
        
        return fulllist


def getColumns():

    columns = [
         
		{
			"fieldname": "account",
			"label": _("Account"),
			"fieldtype": "Link",
			"options": "Account",
			"width": 300,
		},
         {
			"fieldname": "posting_date",
			"label": _(" Date"),
			"fieldtype": "date",
			"width": 100,
		},
       
        {
			"fieldname": "voucher_no",
			"label": _("voucher No"),
			"fieldtype": "Dynamic Link",
            "options": "voucher_type",
			"width": 150,
		},
       {
			"fieldname": "voucher_type",
			"label": _("Voucher Type"),
			"fieldtype": "data",
			"width": 150,
		},
        
        
        {
			"fieldname": "incomevat",
			"label": _("Income Amount"),
			"fieldtype": "Float",
			"width": 180,
		},
          {
			"fieldname": "debit",
			"label": _("Expense Amount"),
			"fieldtype": "Float",
			"width": 150,
		},
	]
    return columns




def get_conditions(filters):
    conditions = ""

    if filters.project:
      conditions += " gl.project ='".join(filters.project) +  "'"

    return conditions