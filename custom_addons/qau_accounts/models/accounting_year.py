# qau_accounts/models/accounting_year.py
from odoo import models, fields, api, exceptions


class AccountingYear(models.Model):
    _name = 'accounting.year'
    _description = 'Accounting Year'

    name = fields.Char(string='Name', required=True, readonly=True, default=lambda self: self._get_default_name())
    start_date = fields.Date(string='Start Date', required=True, readonly=True,
                             default=lambda self: self._get_default_start_date())
    end_date = fields.Date(string='End Date', required=True, readonly=True,
                           default=lambda self: self._get_default_end_date())
    status = fields.Selection([
        ('active', 'Active'),
        ('sealed', 'Sealed'),
    ], string='Status', required=True, default='active', readonly=True)

    @api.model
    def _get_default_name(self):
        current_year = fields.Date.today().year
        next_year = current_year + 1
        return f'Accounting Year {current_year}-{next_year}'

    @api.model
    def _get_default_start_date(self):
        current_year = fields.Date.today().year
        return fields.Date.to_date(f'{current_year}-07-01')

    @api.model
    def _get_default_end_date(self):
        next_year = fields.Date.today().year + 1
        return fields.Date.to_date(f'{next_year}-06-30')

    def seal_accounting_year(self):
        for record in self:
            if record.status == 'active':
                record.status = 'sealed'

                # Log the action
                self._log_action('write', record.id, {'status': 'sealed'})

                # Update related payments to locked state
                payments = self.env['payment.details'].search([('accounting_year_id', '=', record.id)])
                payments.write({'state': 'locked'})

                # Log the payment updates
                self._log_payment_updates(payments, 'write', {'state': 'locked'})
            else:
                raise exceptions.UserError('Sealed accounting year cannot be activated again.')

    @api.model
    def create(self, vals_list):
        # Check if an active accounting year already exists
        if self.search([('status', '=', 'active')]):
            raise exceptions.UserError(
                'An active accounting year already exists. Please seal it before creating a new one.')

        # Ensure `vals_list` is a list
        if not isinstance(vals_list, list):
            vals_list = [vals_list]

        # Set status to active for all records
        for vals in vals_list:
            vals['status'] = 'active'

        # Create the records
        records = super(AccountingYear, self).create(vals_list)

        # Log the creation
        for record in records:
            self._log_action('create', record.id, vals)

        return records

    def write(self, vals):
        # Log the changes
        for record in self:
            self._log_action('write', record.id, vals)

        # Perform the write
        return super(AccountingYear, self).write(vals)

    def unlink(self):
        # Log the deletion
        for record in self:
            self._log_action('unlink', record.id, {})

        # Perform the deletion
        return super(AccountingYear, self).unlink()

    def _log_action(self, action_type, record_id, changes):
        log_name = f"{action_type.capitalize()} {self._description or self._name} record {record_id}"
        self.env['action.log'].create({
            'name': log_name,
            'user_id': self.env.user.id,
            'model_name': self._name,
            'record_id': record_id,
            'action_type': action_type,
            'details': str(changes)
        })

    def _log_payment_updates(self, payments, action_type, changes):
        for payment in payments:
            log_name = f"{action_type.capitalize()} payment.details record {payment.id}"
            self.env['action.log'].create({
                'name': log_name,
                'user_id': self.env.user.id,
                'model_name': 'payment.details',
                'record_id': payment.id,
                'action_type': action_type,
                'details': str(changes)
            })