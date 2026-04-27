// Copyright (c) 2022, watermelonUAE and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.require("assets/erpnext/js/financial_statements.js", function() {
	frappe.query_reports["Receipts Report"] = $.extend({}, erpnext.financial_statements);

	erpnext.utils.add_dimensions('Receipts Report', 10);

	frappe.query_reports["Receipts Report"]["filters"].push({
		"fieldname": "accumulated_values",
		"label": __("Accumulated Values"),
		"fieldtype": "Check",
		"default": 1
	});

	frappe.query_reports["Receipts Report"]["filters"].push({
		"fieldname": "include_default_book_entries",
		"label": __("Include Default Book Entries"),
		"fieldtype": "Check",
		"default": 1
	});
});
