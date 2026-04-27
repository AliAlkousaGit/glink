# -*- coding: utf-8 -*-
# Copyright (c) 2017, watermelonUAE and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
from frappe.utils import flt, getdate, nowdate, fmt_money

class DailyTimesheet(Document):
    
    def before_submit(self):
        for item in self.time_sheets:
            if (item.default_activity == None):
                frappe.msgprint("Invalid Activity Type for " + item.employee)
            if (item.timein!= None):
                TS = frappe.new_doc("Timesheet")
                TS.employee = item.employee
                #activity_details = frappe.db.get_value("Activity Type", "General", ["billing_rate", "costing_rate"])
                #frappe.errprint(activity_details)
                    
                TS.append("time_logs", {
                    "activity_type": item.default_activity,
                    "from_time": item.timein,
                    "to_time": item.timeout,
                    "project": item.project,
                    "hours": item.fhrs,
                    "holiday_over_time": item.fhot,
                    "over_time": item.fot,
                })    
                TS.insert()
                TS.submit()
                item.timesheet = TS.name
           
@frappe.whitelist()
def create_timesheets(employee, from_time, to_time, hours, project=None, costing_rate=0):
	TS = frappe.new_doc("Timesheet")
	TS.employee = employee
	activity_details = frappe.db.get_value("Activity Type", "General", ["billing_rate", "costing_rate"])
	frappe.errprint(activity_details)
	
	if(project != None):
		TS.append("time_logs", {
			"activity_type": "General",
			"from_time": from_time,
			"to_time": to_time,
			"hours": flt(hours),
			"project": project,
			"billable": 1,
			"billing_hours": flt(hours),
			"billing_rate": flt(activity_details[0]),
			"costing_rate": flt(costing_rate),
		})
	else:
		TS.append("time_logs", {
			"activity_type": "General",
			"from_time": from_time,
			"to_time": to_time,
			"hours": flt(hours),
			"billable": 0,
			"billing_hours": flt(hours),
			"billing_rate": flt(activity_details[0]),
			"costing_rate": flt(costing_rate),
		})
		
	TS.insert()
	TS.submit()
	
	return TS.name
