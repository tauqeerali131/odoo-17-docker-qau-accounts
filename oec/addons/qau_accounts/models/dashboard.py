# qau_accounts/models/dashboard.py
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class QAUDashboard(models.Model):
    _name = 'qau.dashboard'
    _description = 'QAU Dashboard'

    name = fields.Char(string="Dashboard Name")
    accounting_year_id = fields.Many2one('accounting.year', string='Accounting Year')
