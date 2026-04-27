// Copyright (c) 2024, PrismaticSoft and contributors
// For license information, please see license.txt
/* eslint-disable */

	frappe.query_reports["Profit And Loss By Project"] = $.extend({}, erpnext.financial_statements);

	erpnext.utils.add_dimensions("Profit And Loss By Project", 10);
	
	
	

	frappe.query_reports["Profit And Loss By Project"]["filters"].push(
		{
			"fieldname": "include_default_book_entries",
			"label": __("Include Default Book Entries"),
			"fieldtype": "Check",
			"default": 1
		}
	);



