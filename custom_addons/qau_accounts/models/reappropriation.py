from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Reappropriation(models.Model):
    _name = 'reappropriation.budget'
    _description = 'Reappropriation of Budget'

    debit_budget_head = fields.Many2one('budget.head', string='Debit Budget Head', required=True)
    debit_balance = fields.Float(string='Debit Balance', compute='_compute_debit_balance', store=True)
    credit_budget_head = fields.Many2one('budget.head', string='Credit Budget Head', required=True)
    credit_balance = fields.Float(string='Credit Balance', compute='_compute_credit_balance', store=True)
    amount = fields.Float(string='Amount', required=True)
    date = fields.Date(string='Date', default=fields.Date.today, required=True)
    accounting_year_id = fields.Many2one('accounting.year', string='Accounting Year', required=True, readonly=True, default=lambda self: self._get_default_accounting_year())

    @api.depends('debit_budget_head')
    def _compute_debit_balance(self):
        for record in self:
            record.debit_balance = record.debit_budget_head.balance if record.debit_budget_head else 0.0

    @api.depends('credit_budget_head')
    def _compute_credit_balance(self):
        for record in self:
            record.credit_balance = record.credit_budget_head.balance if record.credit_budget_head else 0.0

    @api.constrains('debit_budget_head', 'credit_budget_head', 'amount')
    def _check_constraints(self):
        active_accounting_year = self.env['accounting.year'].search([('status', '=', 'active')], limit=1)
        if not active_accounting_year:
            raise ValidationError("There is no active accounting year. Reappropriation cannot happen.")

        for record in self:
            if record.debit_budget_head and record.credit_budget_head and record.debit_budget_head == record.credit_budget_head:
                raise ValidationError("The debit budget head and credit budget head cannot be the same.")
            if record.amount <= 0:
                raise ValidationError("The reappropriated amount must be greater than zero.")
            if record.amount > record.debit_balance:
                raise ValidationError("The reappropriated amount cannot exceed the debit budget head balance.")

    @api.model
    def _get_default_accounting_year(self):
        active_year = self.env['accounting.year'].search([('status', '=', 'active')], limit=1)
        if not active_year:
            raise ValidationError("No active accounting year found. Reappropriation cannot be made.")
        return active_year.id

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
        active_year_id = self._get_default_accounting_year()
        if not active_year_id:
            raise ValidationError("No active accounting year found. Reappropriation cannot be made.")
        vals['accounting_year_id'] = active_year_id
        record = super(Reappropriation, self).create(vals)
        changes = {
            'debit_budget_head': record.debit_budget_head.id,
            'credit_budget_head': record.credit_budget_head.id,
            'amount': record.amount,
            'date': record.date,
            'accounting_year_id': record.accounting_year_id
        }
        self._log_action('create', record.id, changes)
        record._update_balances()
        return record

    def write(self, vals):
        changes = {field: vals.get(field, getattr(self, field)) for field in vals}
        result = super(Reappropriation, self).write(vals)
        for record in self:
            self._log_action('write', record.id, changes)
            record._update_balances()
        return result

    def unlink(self):
        for record in self:
            changes = {
                'debit_budget_head': record.debit_budget_head.id,
                'credit_budget_head': record.credit_budget_head.id,
                'amount': record.amount,
                'date': record.date,
                'accounting_year_id': record.accounting_year_id
            }
            self._log_action('unlink', record.id, changes)
        return super(Reappropriation, self).unlink()

    def _update_balances(self):
        for record in self:
            if record.debit_budget_head and record.credit_budget_head:
                if record.amount > 0 and record.amount <= record.debit_balance:
                    record.debit_budget_head.balance -= record.amount
                    record.credit_budget_head.balance += record.amount
