{
    "name" : "Qau_Accounts",
    "version" : "1.0",
    "website" : "",
    "description" : """
        QAU accounting software
    """,
    "category" : "Accounting",
    "depends" : ["base"],
    "data" : [
        'security/ir.model.access.csv',
        'security/res_groups.xml',
        'security/model_access.xml',
        'views/qau_faculty_view.xml',
        'views/dashboard_view.xml',
        'views/accounting_year_view.xml',
        'views/qau_dep_view.xml',
        'views/budget_head_view.xml',
        'views/reappropriation_view.xml',
        'views/logs_view.xml',
        'views/payment_form_view.xml',
        'views/menu_items.xml',
    ],

    "installable" : True,
    "application" : True,
    "default_home_action_id": "qau_accounts.action_qau_dashboard",
    "license" : "LGPL-3"
}
