from odoo import models, fields, api
from odoo.exceptions import ValidationError

class BudgetHead(models.Model):
    _name = 'budget.head'
    _description = 'Budget Head'
    _rec_name = 'title'

    code = fields.Char(string='Code', required=True)
    title = fields.Char(string='Title', required=True)
    provision = fields.Float(string='Provision', required=True)
    expenditure = fields.Float(string='Expenditure', readonly=True)
    balance = fields.Float(string='Balance', compute='_compute_balance', store=True)

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'The code must be unique.'),
        ('title_unique', 'unique(title)', 'The title must be unique.')
    ]

    @api.depends('provision', 'expenditure')
    def _compute_balance(self):
        for record in self:
            # Ensure balance is never negative
            record.balance = max(record.provision - record.expenditure, 0)

    def name_get(self):
        result = []
        for record in self:
            result.append((record.id, record.title))
        return result

    def _log_action(self, action_type, record_id, changes):
        log_name = f"{action_type.capitalize()} {self._description}"
        self.env['action.log'].create({
            'user_id': self.env.user.id,
            'model_name': self._name,
            'record_id': record_id,
            'name': log_name,
            'action_type': action_type,
            'details': str(changes)
        })

    @api.model
    def create(self, vals):
        record = super(BudgetHead, self).create(vals)
        changes = {'code': record.code, 'title': record.title, 'provision': record.provision, 'expenditure': record.expenditure, 'balance': record.balance}
        self._log_action('create', record.id, changes)
        return record

    def write(self, vals):
        for record in self:
            changes = {field: vals.get(field, record[field]) for field in vals}
            res = super(BudgetHead, record).write(vals)
            self._log_action('write', record.id, changes)
            return res

    def unlink(self):
        for record in self:
            self._log_action('unlink', record.id, {'code': record.code, 'title': record.title})
        return super(BudgetHead, self).unlink()
