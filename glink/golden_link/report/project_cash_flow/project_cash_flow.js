// Copyright (c) 2023, watermelonUAE and contributors
// For license information, please see license.txt
/* eslint-disable */


frappe.require("assets/erpnext/js/financial_statements.js", function() {
	frappe.query_reports["Project Cash Flow"] = $.extend({},
		erpnext.financial_statements);

	erpnext.utils.add_dimensions('Cash Flow', 10);

	// The last item in the array is the definition for Presentation Currency
	// filter. It won't be used in cash flow for now so we pop it. Please take
	// of this if you are working here.

	frappe.query_reports["Project Cash Flow"]["filters"].splice(8, 1);

	frappe.query_reports["Project Cash Flow"]["filters"].push(
		{
			"fieldname": "project",
			"label": __("Project"),
			"fieldtype": "LInk",
			"options": "project"
		}
	);
});
