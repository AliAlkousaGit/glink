frappe.views.calendar["GL Work Order"] = {
    field_map: {
        start: "planned_start_date",
        end: "planned_end_date",
        id: "name",
        title: "name",
        allDay: "allDay",
        color: "color",
    },
    get_events_method: "erpnext.manufacturing.doctype.work_order.work_order.get_events",
    filters: [{ fieldname: "company", fieldtype: "Link", options: "Company", default_value: frappe.defaults.get_user_default("Company") }],
};