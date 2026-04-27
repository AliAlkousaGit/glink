// Copyright (c) 2024, watermelonUAE and contributors
// For license information, please see license.txt

frappe.ui.form.on('Daily Task Item', {
    daily_task_item_add: function(frm, cdt, cdn) {
        // Set sensible defaults on new row
        const row = locals[cdt][cdn];
        if (!row.priority) frappe.model.set_value(cdt, cdn, 'priority', 'Medium');
        if (!row.status) frappe.model.set_value(cdt, cdn, 'status', 'Pending');
        if (row.verified === undefined) frappe.model.set_value(cdt, cdn, 'verified', 0);
    },

    task_details: function(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (row.task_details) {
            const text = row.task_details.toLowerCase();
            // Auto-adjust priority based on keywords
            if (text.includes('urgent') || text.includes('critical') || text.includes('asap')) {
                frappe.model.set_value(cdt, cdn, 'priority', 'Urgent');
            } else if (text.includes('high')) {
                frappe.model.set_value(cdt, cdn, 'priority', 'High');
            } else if (text.includes('low')) {
                frappe.model.set_value(cdt, cdn, 'priority', 'Low');
            }
        }
    },

    status: function(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        // If completed, auto-set verified checkbox for convenience
        if (row.status === 'Completed' && !row.verified) {
            frappe.model.set_value(cdt, cdn, 'verified', 1);
        }
    },

    verified: function(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        // If someone un-verifies a completed item, keep status consistent
        if (!row.verified && row.status === 'Completed') {
            frappe.model.set_value(cdt, cdn, 'status', 'In Progress');
        }
    },

    project: function(frm, cdt, cdn) {
        // Placeholder hook in case project selection needs cross-field updates later
    },

    note: function(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (row.note) {
            // Trim and enforce brief notes
            const trimmed = row.note.trim();
            if (trimmed.length > 140) {
                frappe.msgprint(__('Please keep the note under 140 characters'));
            }
            frappe.model.set_value(cdt, cdn, 'note', trimmed);
        }
    }
});