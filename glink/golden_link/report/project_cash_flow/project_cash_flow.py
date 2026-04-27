# Copyright (c) 2023, watermelonUAE and contributors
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
        data2 = frappe.db.sql(
            """
            SELECT gl.account, SUM(gl.debit) as debit, gl.remarks as item_name FROM 
            `tabGL Entry` gl 
           WHERE gl.project = %s AND gl.debit > 0 AND gl.voucher_type = 'Journal Entry' AND gl.docstatus = 1  AND gl.is_cancelled = 0 
           GROUP BY gl.account ORDER BY  gl.account  
           """,(filters.project), as_dict=1,
        )
        data = frappe.db.sql(
            """
            SELECT SUM(pii.amount) as debit, pii.expense_account as account,  pii.item_code as item_code,  pii.item_name as item_name FROM 
            `tabPurchase Invoice Item` pii 
            WHERE pii.project = %s AND pii.docstatus = 1  
             GROUP BY pii.item_code ORDER BY pii.expense_account """,(filters.project), as_dict=1,
        )
       
      
        fulllist = []

        
        for x in data:
              #op= opening(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              #ops = opening_out(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              
              x["account"] = x['account']
              x["amount"]=x['debit']
              x["item_name"]=x['item_code'] + "-" + x['item_name']
              
              #tRow=[['11/12',5, 123, 123, 123, 123, 123, 123,123]]
              #data.extend(month)
              fulllist.append(x)
              
        for x in data2:
              #op= opening(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              #ops = opening_out(x['block_type'],x['good_block_color'],filters.date,x['quarry'])
              
              x["account"] = x['account']
              x["amount"]=x['debit']
              x["item_name"]= x['item_name']
              
              #tRow=[['11/12',5, 123, 123, 123, 123, 123, 123,123]]
              #data.extend(month)
              fulllist.append(x)


   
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
			"fieldname": "item_name",
			"label": _("item name"),
			"fieldtype": "Data",
			"width": 300,
		},
          {
			"fieldname": "amount",
			"label": _("Amount"),
			"fieldtype": "Float",
			"width": 180,
		},
	]
    return columns


def opening_out(block_type,color,date,quarry):
    if block_type:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color = %s AND  bl.arrival_date_at_factory < %s AND bl.quarry = %s 
                    """,(block_type,color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color ='' AND  bl.arrival_date_at_factory < %s AND bl.quarry = %s 
                    """,(block_type,date,quarry), as_dict=1,
                )
    else:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color = %s AND  bl.arrival_date_at_factory < %s AND bl.quarry = %s 
                    """,(color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color IS NULL AND  bl.arrival_date_at_factory < %s AND bl.quarry = %s 
                    """,(date,quarry), as_dict=1,
                )
        
    #data = frappe.db.sql(
            #"""
            # SELECT COUNT(t1.block) total FROM 
            #`tabBlock Movement and Inspection` AS t2  JOIN 
            #`tabBlock Movement Table` AS t1 
            #ON t1.parent = t2.name WHERE t1.type = %s AND t1.color = %s AND t2.date BETWEEN DATE(%s) AND DATE(%s) AND t1.quarry = %s AND t2.docstatus = 1 
            #""",(block_type,color,date,add_to_date(date,days=1), quarry), as_dict=1,
       # )
    
    if data[0]['total']:
            result = data[0]['total']
            return int(result)
    else:
        result = 0
        return int(result)


def opening(block_type,color,date,quarry):
    #data = frappe.db.sql(
    #        """
    #         SELECT SUM(t1.good_blocks_qty) total FROM 
    #        `tabDaily Quarry Production Slip` AS t2  JOIN 
    #        `tabBlock Production Table` AS t1 
    #        ON t1.parent = t2.name WHERE t1.block_type = %s AND t1.good_block_color = %s AND t2.posting_date < %s AND t1.quarry = %s 
    #        """,(block_type,color,date,quarry), as_dict=1,
    #    )
    if block_type:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color = %s AND bl.slip_date < %s AND bl.quarry = %s 
                    """,(block_type,color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color ='' AND bl.slip_date < %s AND bl.quarry = %s
                    """,(block_type,date,quarry), as_dict=1,
                )
    else:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color = %s AND bl.slip_date < %s AND bl.quarry = %s 
                    """,(color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color IS NULL AND bl.slip_date < %s AND bl.quarry = %s 
                    """,(date, quarry), as_dict=1,
                )
   
    if data[0]['total']:
            result = data[0]['total']
            return int(result)
    else:
        result = 0
        return int(result)


def get_out(block_type,color,date,quarry):

    if block_type:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color = %s AND  bl.arrival_date_at_factory = %s AND bl.quarry = %s 
                    """,(block_type,color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color ='' AND  bl.arrival_date_at_factory = %s AND bl.quarry = %s 
                    """,(block_type,date,quarry), as_dict=1,
                )
    else:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color = %s AND  bl.arrival_date_at_factory = %s AND bl.quarry = %s 
                    """,(color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color ='' AND  bl.arrival_date_at_factory = %s AND bl.quarry = %s 
                    """,(date,quarry), as_dict=1,
                )
        
    #data = frappe.db.sql(
            #"""
            # SELECT COUNT(t1.block) total FROM 
            #`tabBlock Movement and Inspection` AS t2  JOIN 
            #`tabBlock Movement Table` AS t1 
            #ON t1.parent = t2.name WHERE t1.type = %s AND t1.color = %s AND t2.date BETWEEN DATE(%s) AND DATE(%s) AND t1.quarry = %s AND t2.docstatus = 1 
            #""",(block_type,color,date,add_to_date(date,days=1), quarry), as_dict=1,
       # )
    
    if data[0]['total']:
            result = data[0]['total']
            return int(result)
    else:
        result = 0
        return int(result)


def get_in(block_type,color,date,quarry):
    if block_type:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color = %s AND  bl.slip_date = %s AND bl.quarry = %s 
                    """,(block_type,color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type = %s AND bl.color IS NULL AND bl.slip_date = %s AND bl.quarry = %s 
                    """,(block_type,date,quarry), as_dict=1,
                )
    else:
        if color:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color = %s AND bl.slip_date = %sAND bl.quarry = %s 
                    """,(color,date,quarry), as_dict=1,
                )
        else:
            data = frappe.db.sql(
                    """SELECT 
                    COUNT(bl.name) as total
                FROM 
                    `tabBlock` bl
                WHERE 
                    bl.type ='' AND bl.color IS NULL AND bl.slip_date = %s AND bl.quarry = %s 
                    """,(date,quarry), as_dict=1,
                )
        
        
        
        
        
    #frappe.throw("""SELECT 
         #   COUNT(bl.name) as total
       # FROM 
          #  `tabBlock` bl
       # WHERE 
         #   bl.type = {type} AND bl.color = {color} AND bl.creation BETWEEN {fromd} AND {tod} AND bl.quarry = {quarry}
         #   """.format(type=block_type,color=color, fromd=add_to_date(date,days=-1), tod=add_to_date(date,days=1), quarry=quarry))
    if data[0]['total']:
            result = data[0]['total']
            return int(result)
    else:
        result = 0
        return int(result)
        


def get_conditions(filters):
    conditions = ""

    if filters.project:
      conditions += " gl.project ='".join(filters.project) +  "'"

    return conditions