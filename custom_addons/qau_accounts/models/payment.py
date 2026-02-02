from odoo import models, fields, api, SUPERUSER_ID
from odoo.exceptions import ValidationError

class PaymentDetails(models.Model):
    _name = 'payment.details'
    _description = 'Payment Details'

    mode_of_payment = fields.Selection([
        ('imprest', 'Imprest'),
        ('reimbursement', 'Reimbursement')
    ], string='Mode of Payment', required=True)

    title_of_account = fields.Many2one('budget.head', string='Title of Account', required=True)
    code_of_account = fields.Char(string='Code of Account', compute='_compute_code_of_account', store=True)
    budget_provision = fields.Float(string='Budget Provision', compute='_compute_budget_provision', store=True)
    accounting_year_id = fields.Many2one('accounting.year', string='Accounting Year', default=lambda self: self._get_active_accounting_year(), required=True)
    faculty_id = fields.Many2one('qau.faculty', string='Faculty', required=True)
    department_id = fields.Many2one('qau.dep', string='Department', domain="[('faculty_id', '=', faculty_id)]", required=True)
    favouring = fields.Char(string='Favouring')
    narration = fields.Text(string='Narration')
    amount_of_supplies = fields.Float(string='Amount of Supplies')
    amount_of_services = fields.Float(string='Amount of Services')
    total_amount = fields.Float(string='Total Amount', compute='_compute_total_amount', store=True)
    income_tax_on_supplies = fields.Float(string='Income Tax on Supplies')
    income_tax_on_services = fields.Float(string='Income Tax on Services')
    gst = fields.Float(string='GST')
    penalty = fields.Float(string='Penalty')
    security = fields.Float(string='Security')
    total_deduction = fields.Float(string='Total Deduction', compute='_compute_total_deduction', store=True)
    net_payable = fields.Float(string='Net Payable', compute='_compute_net_payable', store=True)
    total_tax = fields.Float(compute='_compute_total_tax')
    total_security = fields.Float(compute='_compute_total_security')
    state = fields.Selection([
        ('editable', 'Editable'),
        ('locked', 'Locked')
    ], string='State', default='editable', readonly=True)

    @api.depends('title_of_account')
    def _compute_code_of_account(self):
        for record in self:
            record.code_of_account = record.title_of_account.code if record.title_of_account else ''

    @api.depends('title_of_account')
    def _compute_budget_provision(self):
        for record in self:
            record.budget_provision = record.title_of_account.provision if record.title_of_account else 0.0

    @api.depends('amount_of_supplies', 'amount_of_services')
    def _compute_total_amount(self):
        for record in self:
            record.total_amount = record.amount_of_supplies + record.amount_of_services

    @api.depends('income_tax_on_supplies', 'income_tax_on_services', 'gst', 'penalty', 'security')
    def _compute_total_deduction(self):
        for record in self:
            record.total_deduction = (
                record.income_tax_on_supplies +
                record.income_tax_on_services +
                record.gst +
                record.penalty +
                record.security
            )

    @api.depends('income_tax_on_supplies', 'income_tax_on_services', 'gst', 'penalty', 'security')
    def _compute_total_tax(self):
        for record in self:
            record.total_tax = (
                    record.income_tax_on_supplies +
                    record.income_tax_on_services +
                    record.gst
            )

    @api.depends('penalty', 'security')
    def _compute_total_security(self):
        for record in self:
            record.total_security = (
                    record.penalty +
                    record.security
            )

    @api.depends('total_amount', 'total_deduction')
    def _compute_net_payable(self):
        for record in self:
            record.net_payable = record.total_amount - record.total_deduction

    @api.model
    def _get_active_accounting_year(self):
        active_year = self.env['accounting.year'].search([('status', '=', 'active')], limit=1)
        if not active_year:
            raise ValidationError("No active accounting year found. Payment cannot be made.")
        return active_year.id

    def action_make_payment(self):
        for record in self:
            if record.net_payable <= 0:
                raise ValidationError('Net Payable amount cannot be less than zero or zero.')

            # Ensure there is an active accounting year
            active_year = self._get_active_accounting_year()
            if not active_year:
                raise ValidationError("No active accounting year found. Payment cannot be made.")

            # Subtract the net total from the selected budget head
            if record.title_of_account:
                # Update the balance and expenditure directly
                record.title_of_account.write({
                    'balance': record.title_of_account.balance - record.total_amount,
                    'expenditure': record.title_of_account.expenditure + record.total_amount,
                })

                # After updating the title_of_account, update the tax balance
                self.update_tax_balance_with_taxes(record)
                self.update_security(record)

    def update_tax_balance_with_taxes(self, record):
        """
        Retrieves the 'tax' budget.head object and updates its balance with the sum of income tax on supplies,
        income tax on services, and GST.
        """
        # Retrieve the 'tax' budget.head object
        tax = self.env['budget.head'].search([('title', '=', 'Tax')], limit=1)

        if not tax:
            raise ValueError("Tax budget.head object not found.")

        # Update the balance of the tax object
        tax.write({'balance': tax.balance + record.total_tax})

    def update_security(self, record):
        """
        Retrieves the 'security' budget.head object
        """
        # Retrieve the 'security' budget.head object
        security = self.env['budget.head'].search([('title', '=', 'Security')], limit=1)

        if not security:
            raise ValueError("Security budget.head object not found.")

        # Update the balance of the security object
        security.write({'balance': security.balance + record.total_security})

    def create(self, vals_list):
        res = super(PaymentDetails, self).create(vals_list)
        for record in res:
            record.action_make_payment()
            self._log_action('create', record.id, vals_list)
        return res

    def write(self, vals, soft=True):
        # Check if any record is in 'locked' state
        if any(record.state == 'locked' for record in self):
            raise ValidationError("You cannot edit a locked payment.")

        # Proceed with the normal write operation
        res = super(PaymentDetails, self).write(vals)

        # Determine if action_make_payment should be called
        # For example, only call it if the 'state' field is changed to 'editable'
        if 'state' in vals and vals.get('state') == 'editable':
            # After successful write, trigger action_make_payment for each record
            for record in self:
                record.action_make_payment()
        self._log_action('write', self.id, vals)
        return res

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
