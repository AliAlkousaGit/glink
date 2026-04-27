// Copyright (c) 2024, watermelonUAE and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Project Income Expense Report"] = {
	filters: [
    {
      fieldname: "company",
      label: __("Company"),
      fieldtype: "Data",
      width: "100px",
      default: "Golden Link Industries LLC (One Person)",
      reqd: 1,
    },
    {
      fieldname: "project",
      label: __("Project "),
      fieldtype: "Link",
      options: "Project",
      width: "100px",
    },
  ],
};
