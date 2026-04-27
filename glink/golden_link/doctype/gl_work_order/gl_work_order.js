// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.ui.form.on("GL Work Order", {
    setup: function (frm) {
        frm.custom_make_buttons = {
            "Stock Entry": "Start",
            "Pick List": "Create Pick List",
            "Job Card": "Create Job Card",
        };

        frm.ignore_doctypes_on_cancel_all = ["Serial and Batch Bundle"];

        // Set query for warehouses
        frm.set_query("wip_warehouse", function () {
            return {
                filters: {
                    company: frm.doc.company,
                },
            };
        });

        frm.set_query("source_warehouse", function () {
            return {
                filters: {
                    company: frm.doc.company,
                },
            };
        });

        frm.set_query("source_warehouse", "required_items", function () {
            return {
                filters: {
                    company: frm.doc.company,
                },
            };
        });

        frm.set_query("sales_order", function () {
            return {
                filters: {
                    status: ["not in", ["Closed", "On Hold"]],
                },
            };
        });

        frm.set_query("fg_warehouse", function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0,
                },
            };
        });

        frm.set_query("scrap_warehouse", function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0,
                },
            };
        });

        // Set query for BOM
        frm.set_query("bom_no", function () {
            if (frm.doc.production_item) {
                return {
                    query: "erpnext.controllers.queries.bom",
                    filters: { item: cstr(frm.doc.production_item) },
                };
            } else {
                frappe.msgprint(__("Please enter Production Item first"));
            }
        });

        // Set query for FG Item
        frm.set_query("production_item", function () {
            return {
                query: "erpnext.controllers.queries.item_query",
                filters: {
                    is_stock_item: 1,
                },
            };
        });

        // Set query for FG Item
        frm.set_query("project", function () {
            return {
                filters: [["Project", "status", "not in", "Completed, Cancelled"]],
            };
        });

        frm.set_query("operation", "required_items", function () {
            return {
                query: "erpnext.manufacturing.doctype.work_order.work_order.get_bom_operations",
                filters: {
                    parent: frm.doc.bom_no,
                    parenttype: "BOM",
                },
            };
        });

        frm.set_query("sales_order", function () {
            if (frm.doc.production_item) {
                return {
                    query: "erpnext.manufacturing.doctype.work_order.work_order.query_sales_order",
                    filters: {
                        production_item: frm.doc.production_item,
                    },
                };
            }
        });

        // formatter for work order operation
        frm.set_indicator_formatter("operation", function (doc) {
            return frm.doc.qty == doc.completed_qty ? "green" : "orange";
        });
    },

    onload: function (frm) {
        if (!frm.doc.status) frm.doc.status = "Draft";

        frm.add_fetch("sales_order", "project", "project");

        if (frm.doc.__islocal) {
            frm.set_value({
                actual_start_date: "",
                actual_end_date: "",
            });
            erpnext.work_order.set_default_warehouse(frm);
        }

        if (frm.doc.docstatus == 0 && frm.doc.bom_no) {
            frappe.call({
                method: "erpnext.manufacturing.doctype.work_order.work_order.check_if_scrap_warehouse_mandatory",
                args: {
                    bom_no: frm.doc.bom_no,
                },
                callback: function (r) {
                    if (r.message["set_scrap_wh_mandatory"]) {
                        frm.toggle_reqd("scrap_warehouse", true);
                    }
                },
            });
        }
    },

    source_warehouse: function (frm) {
        let transaction_controller = new erpnext.TransactionController();
        transaction_controller.autofill_warehouse(
            frm.doc.required_items,
            "source_warehouse",
            frm.doc.source_warehouse
        );
    },

    allow_alternative_item: function (frm) {
        let has_alternative = false;
        if (frm.doc.required_items) {
            has_alternative = frm.doc.required_items.find((i) => i.allow_alternative_item === 1);
        }

        if (frm.doc.allow_alternative_item && frm.doc.docstatus === 0 && has_alternative) {
            frm.add_custom_button(__("Alternate Item"), () => {
                erpnext.utils.select_alternate_items({
                    frm: frm,
                    child_docname: "required_items",
                    warehouse_field: "source_warehouse",
                    child_doctype: "Work Order Item",
                    original_item_field: "original_item",
                    condition: (d) => {
                        if (d.allow_alternative_item) {
                            return true;
                        }
                    },
                });
            });
        } else {
            frm.remove_custom_button(__("Alternate Item"));
        }
    },

    refresh: function (frm) {
        erpnext.toggle_naming_series();
        erpnext.work_order.set_custom_buttons(frm);
        frm.set_intro("");

        if (frm.doc.docstatus === 0 && !frm.is_new()) {
            frm.set_intro(__("Submit this Work Order for further processing."));
        } else {
            frm.trigger("show_progress_for_items");
            frm.trigger("show_progress_for_operations");
        }

        if (frm.doc.status != "Closed") {
            if (
                frm.doc.docstatus === 1 &&
                frm.doc.status !== "Completed" &&
                frm.doc.operations &&
                frm.doc.operations.length
            ) {
                const not_completed = frm.doc.operations.filter((d) => {
                    if (d.status != "Completed") {
                        return true;
                    }
                });

                if (not_completed && not_completed.length) {
                    frm.add_custom_button(__("Create Job Card"), () => {
                        frm.trigger("make_job_card");
                    }).addClass("btn-primary");
                }
            }
        }

        if (frm.doc.status == "Completed") {
            if (frm.doc.__onload.backflush_raw_materials_based_on == "Material Transferred for Manufacture") {
                frm.add_custom_button(
                    __("BOM"),
                    () => {
                        frm.trigger("make_bom");
                    },
                    __("Create")
                );
            }
        }

        if (
            frm.doc.docstatus === 1 &&
            ["Closed", "Completed"].includes(frm.doc.status) &&
            frm.doc.produced_qty > 0
        ) {
            frm.add_custom_button(
                __("Disassemble Order"),
                () => {
                    frm.trigger("make_disassembly_order");
                },
                __("Create")
            );
        }

        frm.trigger("add_custom_button_to_return_components");
        frm.trigger("allow_alternative_item");
    },

    add_custom_button_to_return_components: function (frm) {
        if (frm.doc.docstatus === 1 && ["Closed", "Completed"].includes(frm.doc.status)) {
            let non_consumed_items = frm.doc.required_items.filter((d) => {
                return flt(d.consumed_qty) < flt(d.transferred_qty - d.returned_qty);
            });
            if (non_consumed_items.length > 0) {
                frm.add_custom_button(__("Return Components"), () => frm.trigger("return_components"));
            }
        }
    },
});