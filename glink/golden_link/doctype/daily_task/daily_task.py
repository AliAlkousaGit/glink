# -*- coding: utf-8 -*-
# Copyright (c) 2024, Your Company
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today, add_days, getdate

class DailyTask(Document):
    def validate(self):
        """
        Validate the Daily Task document before saving
        """
        self.validate_task_date()
        self.set_creation_date()
        self.auto_set_employee()
        self.fetch_employee_name()
        self.validate_task_items()
        self.validate_user_permission()
    
    def validate_task_date(self):
        """Ensure task_date is greater than today"""
        if self.task_date and getdate(self.task_date) <= getdate(today()):
            frappe.throw(_("Task Date must be greater than today's date"))
    
    def set_creation_date(self):
        """Set creation date to today if not set"""
        if not self.creation_date:
            self.creation_date = today()
    
    def auto_set_employee(self):
        """Auto-select employee based on logged-in user"""
        if not self.employe and self.is_new():
            employee = frappe.db.get_value('Employee', 
                                         {'user_id': frappe.session.user}, 
                                         'name')
            if employee:
                self.employe = employee
            else:
                frappe.throw(_("No Employee record found for current user. Please link your user account to an Employee."))
    
    def fetch_employee_name(self):
        """Fetch employee name from Employee master"""
        if self.employe and not self.employe_name:
            self.employe_name = frappe.db.get_value('Employee', 
                                                   self.employe, 
                                                   'employee_name')
    
    def validate_task_items(self):
        """Validate that at least one task item exists"""
        if not self.daily_task_items or len(self.daily_task_items) == 0:
            frappe.throw(_("Please add at least one task item"))
    
    def validate_user_permission(self):
        """Ensure Project Users can only modify their own documents"""
        if not self.is_new() and not frappe.has_role('Project Manager'):
            if frappe.has_role('Project User'):
                employee = frappe.db.get_value('Employee', 
                                              {'user_id': frappe.session.user}, 
                                              'name')
                if self.employe != employee:
                    frappe.throw(_("You can only modify your own Daily Tasks"))
    
    def before_submit(self):
        """
        Validation before submitting the document
        """
        self.validate_all_tasks_verified()
        self.validate_project_manager_permission()
    
    def validate_all_tasks_verified(self):
        """Ensure all tasks are verified before submission"""
        if self.daily_task_items:
            unverified_tasks = []
            for idx, item in enumerate(self.daily_task_items, start=1):
                if not item.verified:
                    unverified_tasks.append(f"Row {idx}: {item.task_details[:30]}...")
            
            if unverified_tasks:
                frappe.throw(
                    _("Please verify all tasks before submission.<br><br>Unverified tasks:<br>• {0}").format(
                        "<br>• ".join(unverified_tasks)
                    ),
                    title=_("Verification Required")
                )
    
    def validate_project_manager_permission(self):
        """Only Project Manager can submit"""
        if not frappe.has_role('Project Manager'):
            frappe.throw(_("Only Project Manager can submit Daily Tasks"))
    
    def on_submit(self):
        """
        Actions to perform after successful submission
        """
        self.notify_employee()
        self.create_activity_log()
    
    def notify_employee(self):
        """Send notification to employee"""
        if self.employe:
            employee_user = frappe.db.get_value('Employee', self.employe, 'user_id')
            if employee_user:
                # Create notification
                notification = frappe.get_doc({
                    'doctype': 'Notification Log',
                    'subject': _('Daily Task Approved - {0}').format(self.task_date),
                    'for_user': employee_user,
                    'type': 'Alert',
                    'document_type': self.doctype,
                    'document_name': self.name,
                    'email_content': _('''
                        Your Daily Task for {0} has been approved by the Project Manager.
                        
                        Task Details:
                        - Number of Tasks: {1}
                        - All tasks verified: Yes
                        
                        You can view the details in the system.
                    ''').format(self.task_date, len(self.daily_task_items))
                })
                notification.insert(ignore_permissions=True)
                
                # Real-time notification
                frappe.publish_realtime(
                    event='eval_js',
                    message='frappe.show_alert({message: "Your Daily Task for ' + 
                            str(self.task_date) + ' has been approved", indicator: "green"}, 5);',
                    user=employee_user
                )
    
    def create_activity_log(self):
        """Create activity log entry"""
        frappe.logger().info(f"Daily Task {self.name} submitted by {frappe.session.user} for employee {self.employe_name}")
    
    def on_cancel(self):
        """Actions when document is cancelled"""
        if self.employe:
            employee_user = frappe.db.get_value('Employee', self.employe, 'user_id')
            if employee_user:
                frappe.publish_realtime(
                    event='msgprint',
                    message=_('Your Daily Task for {0} has been cancelled').format(self.task_date),
                    user=employee_user
                )


# Whitelisted Methods
# -------------------

@frappe.whitelist()
def get_next_day():
    """
    Returns tomorrow's date
    """
    return add_days(today(), 1)


@frappe.whitelist()
def check_all_verified(docname):
    """
    Check if all tasks in a Daily Task document are verified
    """
    doc = frappe.get_doc('Daily Task', docname)
    
    if not doc.daily_task_items:
        return {
            'all_verified': False,
            'total_tasks': 0,
            'verified_tasks': 0
        }
    
    verified_count = sum(1 for item in doc.daily_task_items if item.verified)
    total_count = len(doc.daily_task_items)
    
    return {
        'all_verified': verified_count == total_count,
        'total_tasks': total_count,
        'verified_tasks': verified_count
    }


@frappe.whitelist()
def verify_all_tasks(docname):
    """
    Mark all tasks as verified in a Daily Task document
    Only Project Manager can call this
    """
    if not frappe.has_role('Project Manager'):
        frappe.throw(_("Only Project Manager can verify tasks"))
    
    doc = frappe.get_doc('Daily Task', docname)
    
    if doc.docstatus != 0:
        frappe.throw(_("Cannot modify submitted document"))
    
    for item in doc.daily_task_items:
        item.verified = 1
    
    doc.save(ignore_permissions=True)
    
    return {
        'success': True,
        'message': _('All tasks have been verified'),
        'verified_count': len(doc.daily_task_items)
    }


@frappe.whitelist()
def get_employee_tasks_summary(employee=None, from_date=None, to_date=None):
    """
    Get summary of tasks for an employee
    """
    if not employee:
        employee = frappe.db.get_value('Employee', {'user_id': frappe.session.user}, 'name')
    
    filters = {'employe': employee}
    
    if from_date:
        filters['task_date'] = ['>=', from_date]
    if to_date:
        if 'task_date' in filters:
            filters['task_date'] = ['between', [from_date, to_date]]
        else:
            filters['task_date'] = ['<=', to_date]
    
    tasks = frappe.get_all('Daily Task',
                          filters=filters,
                          fields=['name', 'task_date', 'docstatus', 'creation_date'],
                          order_by='task_date desc')
    
    summary = {
        'total_tasks': len(tasks),
        'submitted': len([t for t in tasks if t.docstatus == 1]),
        'draft': len([t for t in tasks if t.docstatus == 0]),
        'cancelled': len([t for t in tasks if t.docstatus == 2]),
        'tasks': tasks
    }
    
    return summary


# Permission Methods
# ------------------

def get_permission_query_conditions(user):
    """
    Return permission query conditions for Daily Task
    This restricts the list view based on user role
    """
    if not user:
        user = frappe.session.user
    
    # System Manager and Administrator can see all
    if user == "Administrator" or "System Manager" in frappe.get_roles(user):
        return None
    
    # Project Managers can see all
    if "Project Manager" in frappe.get_roles(user):
        return None
    
    # Project Users can only see their own
    if "Project User" in frappe.get_roles(user):
        employee = frappe.db.get_value('Employee', {'user_id': user}, 'name')
        if employee:
            return f"`tabDaily Task`.employe = '{employee}'"
    
    # No access by default
    return "1=0"


def has_permission(doc, ptype='read', user=None):
    """
    Check if user has permission on this specific document
    This is checked when opening a document
    """
    if not user:
        user = frappe.session.user
    
    # System Manager and Administrator have full access
    if user == "Administrator" or "System Manager" in frappe.get_roles(user):
        return True
    
    # Project Managers have full access
    if "Project Manager" in frappe.get_roles(user):
        return True
    
    # Project Users can only access their own documents
    if "Project User" in frappe.get_roles(user):
        employee = frappe.db.get_value('Employee', {'user_id': user}, 'name')
        if employee and doc.employe == employee:
            # Can submit own documents
            if ptype == 'submit':
                return doc.docstatus == 0
            return True
    
    return False


def get_dashboard_data(data):
    """
    Add dashboard data for Daily Task
    """
    return {
        'fieldname': 'daily_task',
        'transactions': [
            {
                'label': _('Reference'),
                'items': ['Project', 'Task']
            }
        ]
    }