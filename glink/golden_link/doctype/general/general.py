# -*- coding: utf-8 -*-
# Copyright (c) 2017, watermelonUAE and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
import unittest
import datetime
from frappe.utils.make_random import get_random
from frappe.utils import now_datetime, nowdate, add_days
from frappe.desk.reportview import get_filters_cond, get_match_cond
#from erpnext.projects.doctype.timesheet.timesheet import OverlapError
#from erpnext.projects.doctype.timesheet.timesheet import make_salary_slip, make_sales_invoice

class General(Document):
	pass


@frappe.whitelist()
def project_warehouse(doc, method):

	company_abbr = frappe.db.get_value("Company", doc.company, "abbr")

	#if doc.company=='Golden Link':
		#frappe.msgprint(company_abbr)
	if not doc.warehouse:
		ware_name = doc.project_name
		if not frappe.db.exists("Warehouse", ware_name):
			cc = frappe.new_doc("Warehouse")
			cc.warehouse_name = ware_name
			cc.company = doc.company
			cc.is_group = 0
			cc.parent_warehouse = "Projects - " + company_abbr
			cc.insert()
		doc.warehouse=ware_name

@frappe.whitelist()
def get_proj_items(project,item_code):
		return frappe.db.sql(
			"""
			SELECT 
				SUM(item.qty) as qty
			FROM 
				`tabPurchase Order Item` as item 
			JOIN `tabPurchase Order` po ON item.parent = po.name
			WHERE
				item.item_code = %s 
				and po.project = %s
                and po.docstatus = 1 
			""",
			(item_code, project),
			as_dict=1,
		)
@frappe.whitelist()
def get_prev_qty(item_code, project):
    # Fetch the completed purchase orders for the same item and project
    completed_po_items = frappe.db.sql("""
        SELECT poi.custom_total_required_qty  
        FROM `tabPurchase Order Item` poi 
        JOIN `tabPurchase Order` po ON poi.parent = po.name 
        WHERE poi.item_code = %s AND po.project = %s  ORDER BY po.transaction_date DESC LIMIT 1""", (item_code, project), as_dict=True)

    # Check if a completed purchase order exists and return the quantity
    if completed_po_items:
        return completed_po_items[0].custom_total_required_qty
    else:
        return 0  # No previous completed PO found       
@frappe.whitelist()
def make_timesheet(employee, from_time, hours, project=None, billable = 0, activity_type="General",  task=None, company=None, simulate=False):

	
	timesheet = frappe.new_doc("Timesheet")
	timesheet.employee = employee
	timesheet.company = "Adonai Mechanical Construction"
	timesheet_detail = timesheet.append('time_logs', {})
	timesheet_detail.billable = billable
	timesheet_detail.activity_type = activity_type
	timesheet_detail.from_time = from_time
	timesheet_detail.hours = hours
	timesheet_detail.to_time = timesheet_detail.from_time + datetime.timedelta(hours= timesheet_detail.hours)
	timesheet_detail.project = project
	timesheet_detail.task = task
	timesheet_detail.company = company or 'Adonai Mechanical Construction'

	for data in timesheet.get('time_logs'):
		if simulate:
			while True:
				try:
					timesheet.save(ignore_permissions=True)
					break
				except OverlapError:
					data.from_time = data.from_time + datetime.timedelta(minutes=10)
					data.to_time = data.from_time + datetime.timedelta(hours= data.hours)
		else:
			timesheet.save(ignore_permissions=True)

	timesheet.submit()

	return timesheet
    
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def item_query(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
	doctype = "Item"
	conditions = []

	if isinstance(filters, str):
		filters = json.loads(filters)

	# Get searchfields from meta and use in Item Link field query
	meta = frappe.get_meta(doctype, cached=True)
	searchfields = meta.get_search_fields()

	columns = ""
	extra_searchfields = [field for field in searchfields if field not in ["name", "description"]]

	if extra_searchfields:
		columns += ", " + ", ".join(extra_searchfields)

	if "description" in searchfields:
		columns += """, if(length(tabItem.description) > 40, \
			concat(substr(tabItem.description, 1, 40), "..."), description) as description"""

	searchfields = searchfields + [
		field
		for field in [
			searchfield or "name",
			"item_code",
			"item_group",
			"item_name",
		]
		if field not in searchfields
	]
	searchfields = " or ".join([field + " like %(txt)s" for field in searchfields])

	if filters and isinstance(filters, dict):
		if filters.get("customer") or filters.get("supplier"):
			party = filters.get("customer") or filters.get("supplier")
			item_rules_list = frappe.get_all(
				"Party Specific Item", filters={"party": party}, fields=["restrict_based_on", "based_on_value"]
			)

			filters_dict = {}
			for rule in item_rules_list:
				if rule["restrict_based_on"] == "Item":
					rule["restrict_based_on"] = "name"
				filters_dict[rule.restrict_based_on] = []

			for rule in item_rules_list:
				filters_dict[rule.restrict_based_on].append(rule.based_on_value)

			for filter in filters_dict:
				filters[scrub(filter)] = ["in", filters_dict[filter]]

			if filters.get("customer"):
				del filters["customer"]
			else:
				del filters["supplier"]
		else:
			filters.pop("customer", None)
			filters.pop("supplier", None)

	description_cond = ""
	if frappe.db.count(doctype, cache=True) < 50000:
		# scan description only if items are less than 50000
		description_cond = "or tabItem.description LIKE %(txt)s"

	return frappe.db.sql(
		"""select
			tabItem.name {columns}
		from tabItem
		where tabItem.docstatus < 2
			and tabItem.disabled=0
			and tabItem.has_variants=0
			and (tabItem.end_of_life > %(today)s or ifnull(tabItem.end_of_life, '0000-00-00')='0000-00-00')
            and tabItem.item_code IN (SELECT item_code from `tabSales Order Item` WHERE parent=%(txt)s)
		order by
			if(locate(%(_txt)s, name), locate(%(_txt)s, name), 99999),
			if(locate(%(_txt)s, item_name), locate(%(_txt)s, item_name), 99999),
			idx desc,
			name, item_name
		limit %(start)s, %(page_len)s """.format(
			columns=columns,
			scond=searchfields,
			fcond=get_filters_cond(doctype, filters, conditions).replace("%", "%%"),
			mcond=get_match_cond(doctype).replace("%", "%%"),
			description_cond=description_cond,
            txt=txt,
		),
		{
			"today": nowdate(),
			"txt": txt,
			"_txt": txt.replace("%", ""),
			"start": start,
			"page_len": page_len,
		},
		as_dict=as_dict,
	)

@frappe.whitelist()
def get_pending_journal_entries_count():
    return frappe.db.count("Journal Entry", {"workflow_state": "Pending Approval"})
    
@frappe.whitelist()
def get_pending_payment_entries_count():
    return frappe.db.count("Payment Entry", {"workflow_status": "Pending Approval"})