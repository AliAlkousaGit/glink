// Copyright (c) 2024, watermelonUAE and contributors
// For license information, please see license.txt

frappe.query_reports["Project Accounts Report"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("company"),
			"fieldtype": "Link",
			"width": "80",
			"options": "Company",
			"reqd": 1,
		},
	]
};
