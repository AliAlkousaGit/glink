frappe.ui.form.on('Daily Task', {
    refresh: function(frm) {
        // Set date restrictions and formatting
        set_date_filters(frm);
        
        // Set employee field based on user role
        set_employee_restrictions(frm);
        
        // Control verified checkbox based on role
        control_verified_checkbox(frm);
        
        // Add custom button for Project Manager to verify all
        if (frappe.user.has_role('Project Manager') && frm.doc.docstatus === 0) {
            frm.add_custom_button(__('Verify All Tasks'), function() {
                verify_all_tasks(frm);
            });
        }
        
        // Show/hide submit button based on verification status
        control_submit_button(frm);
    },
    
    onload: function(frm) {
        // Auto-select logged-in user's employee on new document
        if (frm.is_new()) {
            frappe.call({
                method: 'frappe.client.get_value',
                args: {
                    doctype: 'Employee',
                    filters: {
                        user_id: frappe.session.user
                    },
                    fieldname: ['name', 'employee_name']
                },
                callback: function(r) {
                    if (r.message) {
                        frm.set_value('employe', r.message.name);
                        frm.set_value('employe_name', r.message.employee_name);
                    }
                }
            });
            
            // Set default task date to tomorrow
            let tomorrow = frappe.datetime.add_days(frappe.datetime.get_today(), 1);
            frm.set_value('task_date', tomorrow);
            
            // Set creation date to today
            frm.set_value('creation_date', frappe.datetime.get_today());
        }
    },
    
    before_submit: function(frm) {
        // Check if all tasks are verified before submission (for Project Manager)
        if (frappe.user.has_role('Project Manager')) {
            let all_verified = check_all_verified(frm);
            if (!all_verified) {
                frappe.throw(__('All tasks must be verified before submission'));
            }
        }
    },
    
    employe: function(frm) {
        // Fetch employee name when employee is selected
        if (frm.doc.employe) {
            frappe.db.get_value('Employee', frm.doc.employe, 'employee_name', function(r) {
                if (r && r.employee_name) {
                    frm.set_value('employe_name', r.employee_name);
                }
            });
        }
    }
});

// Child table events
frappe.ui.form.on('Daily Task Item', {
    verified: function(frm, cdt, cdn) {
        // Refresh to update submit button visibility
        control_submit_button(frm);
    }
});

// Helper Functions
function set_date_filters(frm) {
    // Set filter for task_date to only allow future dates
    frm.set_query('task_date', function() {
        return {
            filters: {
                'date': ['>', frappe.datetime.get_today()]
            }
        };
    });
    
    // Set date picker options
    frm.fields_dict['task_date'].$input.datepicker({
        minDate: new Date(frappe.datetime.add_days(frappe.datetime.get_today(), 1))
    });
}

function set_employee_restrictions(frm) {
    // Project Users can only select their own employee record
    if (!frappe.user.has_role('Project Manager') && !frm.is_new()) {
        frm.set_df_property('employe', 'read_only', 1);
    }
}

function control_verified_checkbox(frm) {
    // Only Project Manager can check verified checkbox
    if (!frappe.user.has_role('Project Manager')) {
        frm.fields_dict['daily_task_items'].grid.update_docfield_property(
            'verified', 'read_only', 1
        );
    }
}

function verify_all_tasks(frm) {
    // Mark all tasks as verified
    if (frm.doc.daily_task_items && frm.doc.daily_task_items.length > 0) {
        frm.doc.daily_task_items.forEach(function(item) {
            frappe.model.set_value(item.doctype, item.name, 'verified', 1);
        });
        frm.refresh_field('daily_task_items');
        frappe.show_alert({
            message: __('All tasks marked as verified'),
            indicator: 'green'
        });
    } else {
        frappe.msgprint(__('No tasks to verify'));
    }
}

function check_all_verified(frm) {
    // Check if all tasks are verified
    if (!frm.doc.daily_task_items || frm.doc.daily_task_items.length === 0) {
        return false;
    }
    
    for (let i = 0; i < frm.doc.daily_task_items.length; i++) {
        if (!frm.doc.daily_task_items[i].verified) {
            return false;
        }
    }
    return true;
}

function control_submit_button(frm) {
    // Show submit button only if all tasks are verified (for Project Manager)
    if (frappe.user.has_role('Project Manager') && frm.doc.docstatus === 0) {
        let all_verified = check_all_verified(frm);
        
        if (!all_verified) {
            frm.page.clear_primary_action();
            frm.page.set_primary_action(__('Submit'), function() {
                frappe.msgprint({
                    title: __('Cannot Submit'),
                    message: __('All tasks must be verified before submission'),
                    indicator: 'red'
                });
            });
        }
    }
}