# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from . import __version__ as app_version

app_name = "glink"
app_title = "Golden Link"
app_publisher = "watermelonUAE"
app_description = "Golden Links"
app_icon = "octicon octicon-file-directory"
app_color = "grey"
app_email = "shan@watermelonuae.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/glink/css/glink.css"
# app_include_js = "/assets/glink/js/glink.js"

# include js, css files in header of web template
# web_include_css = "/assets/glink/css/glink.css"
# web_include_js = "/assets/glink/js/glink.js"

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Website user home page (by function)
# get_website_user_home_page = "glink.utils.get_home_page"

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Installation
# ------------

# before_install = "glink.install.before_install"
# after_install = "glink.install.after_install"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "glink.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Project": {
 		"before_save": "glink.golden_link.doctype.general.general.project_warehouse"
	}
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"glink.tasks.all"
# 	],
# 	"daily": [
# 		"glink.tasks.daily"
# 	],
# 	"hourly": [
# 		"glink.tasks.hourly"
# 	],
# 	"weekly": [
# 		"glink.tasks.weekly"
# 	]
# 	"monthly": [
# 		"glink.tasks.monthly"
# 	]
# }

# Testing
# -------

# before_tests = "glink.install.before_tests"

# Overriding Whitelisted Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "glink.event.get_events"
# }

fixtures = [
    {
        "doctype": "Custom Field",
        
    },
]