# Copyright (c) 2024, Golden Link and Contributors
# License: GNU General Public License v3. See license.txt

import frappe
from frappe.model.document import Document


class GLWorkOrder(Document):
    def onload(self):
        # Mirror ERPNext Manufacturing Settings onload values
        ms = frappe.get_doc("Manufacturing Settings")
        self.set_onload("material_consumption", ms.material_consumption)
        self.set_onload("backflush_raw_materials_based_on", ms.backflush_raw_materials_based_on)
        self.set_onload("overproduction_percentage", ms.overproduction_percentage_for_work_order)

    def on_doctype_update(self):
        # Ensure standard fields are added; placeholder to align with ERPNext behavior
        pass