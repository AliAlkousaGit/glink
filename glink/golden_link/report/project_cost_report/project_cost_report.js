// Copyright (c) 2016, watermelonUAE and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Project Cost Report"] = {
	"filters": [
		{
			"fieldname": "project",
			"label": __("Project"),
			"fieldtype": "Link",
			"width": "80",
			"options": "Project",
			"reqd": 1,
		},
	]
};
