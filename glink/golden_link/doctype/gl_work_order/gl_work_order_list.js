frappe.listview_settings["GL Work Order"] = {
    get_indicator: function (doc) {
        if (doc.status === "Closed") {
            return [__("Closed"), "gray", "status,=,Closed"];
        } else if (doc.status === "Completed") {
            return [__("Completed"), "green", "status,=,Completed"];
        } else if (doc.status === "Stopped") {
            return [__("Stopped"), "red", "status,=,Stopped"];
        } else if (doc.status === "In Process") {
            return [__("In Process"), "orange", "status,=,In Process"];
        } else {
            return [__("Pending"), "blue", "status,=,Pending"];
        }
    },
};