from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Department(models.Model):
    _name = 'qau.dep'
    _description = 'Qau Department Name'

    name = fields.Char(string="Department Name", required=True)
    imprest = fields.Integer(string="Imprest", required=True)
    faculty_id = fields.Many2one('qau.faculty', string='Faculty Name', required=True)

    _sql_constraints = [
        ('unique_department_name_within_faculty', 'unique(name, faculty_id)',
         'A department with the same name already exists in this faculty!')
    ]

    @api.model
    def create(self, vals):
        record = super(Department, self).create(vals)
        self._log_action('create', record.id, vals)
        return record

    def write(self, vals):
        result = super(Department, self).write(vals)
        for record in self:
            self._log_action('write', record.id, vals)
        return result

    def unlink(self):
        for record in self:
            self._log_action('unlink', record.id, {})
        result = super(Department, self).unlink()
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
