# Copyright (c) 2013, watermelonUAE and contributors
# For license information, please see license.txt

# import frappe

from __future__ import unicode_literals
import frappe
import datetime
from frappe.utils import flt, cint, nowdate,get_datetime, date_diff, today
from erpnext.accounts.utils import get_currency_precision
from frappe.utils.nestedset import get_descendants_of

def execute(filters=None):
    columns, data = [], []
    columns = get_colums(filters)
    data = get_data(filters)
    return columns, data


def get_colums(filters):

    columns =[     ("Description") + "::280",
                   ("Amount") + ":Float:180",
                   ("Jan (INC)") + "::100",
				   ("Jan (EXP)") + "::100",
				   ("Feb (INC)") + "::100",
				   ("Feb (EXP)") + "::100",
				   ("Mar (INC)") + "::100",
				   ("Mar (EXP)") + "::100",
				   ("Apr (INC)") + "::100",
				   ("Apr (EXP)") + "::100",
				   ("May (INC)") + "::100",
				   ("May (EXP)") + "::100",
				   ("Jun (INC)") + "::100",
				   ("Jun (EXP)") + "::100",
				   ("Jul (INC)") + "::100",
				   ("Jul (EXP)") + "::100",
				   ("Aug (INC)") + "::100",
				   ("Aug (EXP)") + "::100",
				   ("Sep (INC)") + "::100",
				   ("Sep (EXP)") + "::100",
				   ("Oct (INC)") + "::100",
				   ("Oct (EXP)") + "::100",
				   ("Nov (INC)") + "::100",
				   ("Nov (EXP)") + "::100",
				   ("Dec (INC)") + "::100",
				   ("Dec (EXP)") + "::100",
             ]
                    
    return columns
    

def get_data(filters):
     
    data=[]
    conditions = ""                   
    tRow=[]
    get_RecValue = 0.00
    
    if filters.get("project"):
        project = filters.get("project")
        
        doc = frappe.get_doc('Project', project)
        poValue = get_poValue(project)
        get_RecValue = get_ReceiptValue(project)
        poValueWO = get_poValueWO(project)
        piValue = get_piValue(project)

       # frappe.errprint(project)
       # frappe.errprint(get_RecValue[0])
    JanIncome=get_gl_entries("4 - Income - GL", "01-01-2022", "01-31-2022")
    FebIncome=get_gl_entries("4 - Income - GL", "02-01-2022", "02-28-2022")
    MarIncome=get_gl_entries("4 - Income - GL", "03-01-2022", "03-31-2022")
    AprIncome=get_gl_entries("4 - Income - GL", "04-01-2022", "04-30-2022")
    MayIncome=get_gl_entries("4 - Income - GL", "05-01-2022", "05-31-2022")
    JunIncome=get_gl_entries("4 - Income - GL", "06-01-2022", "06-30-2022")
    JulIncome=get_gl_entries("4 - Income - GL", "07-01-2022", "07-31-2022")
    AugIncome=get_gl_entries("4 - Income - GL", "08-01-2022", "08-31-2022")
    SepIncome=get_gl_entries("4 - Income - GL", "09-01-2022", "09-30-2022")
    OctIncome=get_gl_entries("4 - Income - GL", "10-01-2022", "10-31-2022")
    NovIncome=get_gl_entries("4 - Income - GL", "11-01-2022", "11-30-2022")
    DecIncome=get_gl_entries("4 - Income - GL", "12-01-2022", "12-31-2022")

    TotIncome=get_gl_entries("4 - Income - GL", "01-01-2022", "12-31-2022")


    JanPurchase=get_gl_entries("1000 - Direct Expenses - GL", "01-01-2022", "01-31-2022")
    FebPurchase=get_gl_entries("1000 - Direct Expenses - GL", "02-01-2022", "02-28-2022")
    MarPurchase=get_gl_entries("1000 - Direct Expenses - GL", "03-01-2022", "03-31-2022")
    AprPurchase=get_gl_entries("1000 - Direct Expenses - GL", "04-01-2022", "04-30-2022")
    MayPurchase=get_gl_entries("1000 - Direct Expenses - GL", "05-01-2022", "05-31-2022")
    JunPurchase=get_gl_entries("1000 - Direct Expenses - GL", "06-01-2022", "06-30-2022")
    JulPurchase=get_gl_entries("1000 - Direct Expenses - GL", "07-01-2022", "07-31-2022")
    AugPurchase=get_gl_entries("1000 - Direct Expenses - GL", "08-01-2022", "08-31-2022")
    SepPurchase=get_gl_entries("1000 - Direct Expenses - GL", "09-01-2022", "09-30-2022")
    OctPurchase=get_gl_entries("1000 - Direct Expenses - GL", "10-01-2022", "10-31-2022")
    NovPurchase=get_gl_entries("1000 - Direct Expenses - GL", "11-01-2022", "11-30-2022")
    DecPurchase=get_gl_entries("1000 - Direct Expenses - GL", "12-01-2022", "12-31-2022")

    TotPurchase=get_gl_entries("1000 - Direct Expenses - GL", "01-01-2022", "12-31-2022")

    JanLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "01-01-2022", "01-31-2022")
    FebLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "02-01-2022", "02-28-2022")
    MarLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "03-01-2022", "03-31-2022")
    AprLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "04-01-2022", "04-30-2022")
    MayLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "05-01-2022", "05-31-2022")
    JunLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "06-01-2022", "06-30-2022")
    JulLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "07-01-2022", "07-31-2022")
    AugLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "08-01-2022", "08-31-2022")
    SepLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "09-01-2022", "09-30-2022")
    OctLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "10-01-2022", "10-31-2022")
    NovLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "11-01-2022", "11-30-2022")
    DecLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "12-01-2022", "12-31-2022")

    TotLabour=get_gl_entries("1200 - Direct Salaries & Labour Cost - GL", "01-01-2022", "12-31-2022")



    JanIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "01-01-2022", "01-31-2022")
    FebIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "02-01-2022", "02-28-2022")
    MarIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "03-01-2022", "03-31-2022")
    AprIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "04-01-2022", "04-30-2022")
    MayIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "05-01-2022", "05-31-2022")
    JunIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "06-01-2022", "06-30-2022")
    JulIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "07-01-2022", "07-31-2022")
    AugIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "08-01-2022", "08-31-2022")
    SepIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "09-01-2022", "09-30-2022")
    OctIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "10-01-2022", "10-31-2022")
    NovIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "11-01-2022", "11-30-2022")
    DecIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "12-01-2022", "12-31-2022")

    TotIndirect=get_gl_entries("2000 - Indirect Expenses - GL", "01-01-2022", "12-31-2022")


    #frappe.errprint(janIncome[0].credit)
    data=[
            ["Payment Recvd", TotIncome, get_credit(JanIncome), get_debit(JanIncome), get_credit(FebIncome), get_debit(FebIncome), get_credit(MarIncome), get_debit(MarIncome), get_credit(AprIncome), get_debit(AprIncome), get_credit(MayIncome), get_debit(MayIncome), get_credit(JunIncome), get_debit(JunIncome), get_credit(JulIncome), get_debit(JulIncome), get_credit(AugIncome), get_debit(AugIncome), get_credit(SepIncome), get_debit(SepIncome), get_credit(OctIncome), get_debit(OctIncome), get_credit(NovIncome), get_debit(NovIncome), get_credit(DecIncome), get_debit(DecIncome)],
            ["Projects Purchase", TotPurchase, get_credit(JanPurchase), get_debit(JanPurchase), get_credit(FebPurchase), get_debit(FebPurchase), get_credit(MarPurchase), get_debit(MarPurchase), get_credit(AprPurchase), get_debit(AprPurchase), get_credit(MayPurchase), get_debit(MayPurchase), get_credit(JunPurchase), get_debit(JunPurchase), get_credit(JulPurchase), get_debit(JulPurchase), get_credit(AugPurchase), get_debit(AugPurchase), get_credit(SepPurchase), get_debit(SepPurchase), get_credit(OctPurchase), get_debit(OctPurchase), get_credit(NovPurchase), get_debit(NovPurchase), get_credit(DecPurchase), get_debit(DecPurchase)],
            ["Projects Labour", TotLabour, get_credit(JanLabour), get_debit(JanLabour), get_credit(FebLabour), get_debit(FebLabour), get_credit(MarLabour), get_debit(MarLabour), get_credit(AprLabour), get_debit(AprLabour), get_credit(MayLabour), get_debit(MayLabour), get_credit(JunLabour), get_debit(JunLabour), get_credit(JulLabour), get_debit(JulLabour), get_credit(AugLabour), get_debit(AugLabour), get_credit(SepLabour), get_debit(SepLabour), get_credit(OctLabour), get_debit(OctLabour), get_credit(NovLabour), get_debit(NovLabour), get_credit(DecLabour), get_debit(DecLabour)],
            ["Indirect Expenses", TotIndirect, get_credit(JanIndirect), get_debit(JanIndirect), get_credit(FebIndirect), get_debit(FebIndirect), get_credit(MarIndirect), get_debit(MarIndirect), get_credit(AprIndirect), get_debit(AprIndirect), get_credit(MayIndirect), get_debit(MayIndirect), get_credit(JunIndirect), get_debit(JunIndirect), get_credit(JulIndirect), get_debit(JulIndirect), get_credit(AugIndirect), get_debit(AugIndirect), get_credit(SepIndirect), get_debit(SepIndirect), get_credit(OctIndirect), get_debit(OctIndirect), get_credit(NovIndirect), get_debit(NovIndirect), get_credit(DecIndirect), get_debit(DecIndirect)],
            ["Assets expense", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],
            ["Overhead expenses", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""],

    ]
 
    
    return data

def get_credit(Income):
    tot = 0
    try:
        for x in Income:
            tot = tot + x.credit
    except IndexError:
        tot = 0

    return tot

def get_debit(Income):
    tot = 0
    try:
        for x in Income:
            tot = tot + x.debit
    except IndexError:
        tot = 0

    return tot

def get_gl_entries(account, from_date, to_date):
	child_accounts = get_descendants_of("Account", account, ignore_permissions=True)
	child_accounts.append(account)

	return frappe.db.get_all(
		"GL Entry",
		fields=["posting_date", "debit", "credit"],
		filters=[
            dict(posting_date=(">", from_date)),
			dict(posting_date=("<", to_date)),
			dict(account=("in", child_accounts)),
			dict(voucher_type=("!=", "Period Closing Voucher")),
		],
		order_by="posting_date asc",
	)
	
	
def get_projCost(project):
    if project:
        pos = frappe.db.sql("""select `tabPurchase Order`.`supplier_name` from `tabPurchase Order Item` LEFT JOIN `tabPurchase Order` ON (`tabPurchase Order`.`name` = `tabPurchase Order Item`.`parent`)  where `tabPurchase Order Item`.sales_order_item = '{0}' """.format(so_item),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '-'
            

def get_poValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabPurchase Order Item`.`base_net_amount`) from `tabPurchase Order Item` where `tabPurchase Order Item`.project = '{0}' """.format(project),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '0.00'
def get_poValueWO(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabPurchase Order Item`.`base_net_amount` - `tabPurchase Order Item`.`billed_amt` ) from `tabPurchase Order Item` where `tabPurchase Order Item`.project = '{0}' """.format(project),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '0.00'

def get_piValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabPurchase Invoice Item`.`base_net_amount` - `tabPurchase Invoice Item`.`amount` ) from `tabPurchase Invoice Item` where `tabPurchase Invoice Item`.project = '{0}' """.format(project),as_list=1)

        if pos:
            #frappe.errprint(pos[0])
            return pos[0]
        else:
            return '0.00'

def get_ReceiptValue(project):
    if project:
        pos = frappe.db.sql("""select SUM(`tabSales Invoice`.`grand_total`) from `tabSales Invoice` where `tabSales Invoice`.project = '{0}' AND  `tabSales Invoice`.status = 'Paid' """.format(project),as_list=1)

        if pos:
            
            return pos[0]
        else:
            return '0.00'