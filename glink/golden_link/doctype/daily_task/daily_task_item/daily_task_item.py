# -*- coding: utf-8 -*-
# Copyright (c) 2024, watermelonUAE and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document

class DailyTaskItem(Document):
    """Child table for Daily Task items"""

    def validate(self):
        self.validate_required_fields()
        self.normalize_select_fields()

    def validate_required_fields(self):
        # Ensure task details is present
        if not self.task_details:
            frappe.throw("Task Details is mandatory")
        # Validate priority and status options if set
        valid_priorities = {"Low", "Medium", "High", "Urgent"}
        valid_statuses = {"Pending", "In Progress", "Completed", "On Hold"}
        if self.priority and self.priority not in valid_priorities:
            frappe.throw("Invalid Priority value: {0}".format(self.priority))
        if self.status and self.status not in valid_statuses:
            frappe.throw("Invalid Status value: {0}".format(self.status))

    def normalize_select_fields(self):
        # Strip whitespace to avoid mismatches
        if self.priority:
            self.priority = self.priority.strip()
        if self.status:
            self.status = self.status.strip()
        if self.selection:
            self.selection = self.selection.strip()
        if self.note:
            self.note = self.note.strip()

@frappe.whitelist()
def mark_item_verified(docname):
    """Mark a Daily Task Item row as verified"""
    # Child table rows are not standalone docs; typically edited via parent
    # This helper expects full parent doctype update.
    frappe.throw("Please update the 'Verified' field via the parent Daily Task document.")