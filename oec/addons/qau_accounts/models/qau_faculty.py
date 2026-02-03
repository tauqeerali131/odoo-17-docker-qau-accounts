from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Faculty(models.Model):
    _name = 'qau.faculty'
    _description = 'Qau Faculty Name'

    name = fields.Char(string="Faculty Name", required=True)
    department_ids = fields.One2many('qau.dep', 'faculty_id', string='Departments')
    department_count = fields.Integer(string='Number of Departments', compute='_compute_department_count', store=True)

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'The faculty name must be unique!')
    ]

    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            existing = self.search([('name', '=', record.name), ('id', '!=', record.id)])
            if existing:
                raise ValidationError('The faculty name already exists!')

    @api.depends('department_ids')
    def _compute_department_count(self):
        for faculty in self:
            faculty.department_count = len(faculty.department_ids)

    @api.model
    def create(self, vals):
        record = super(Faculty, self).create(vals)
        self._log_action('create', record.id, vals)
        return record

    def write(self, vals):
        result = super(Faculty, self).write(vals)
        for record in self:
            self._log_action('write', record.id, vals)
        return result

    def unlink(self):
        for record in self:
            self._log_action('unlink', record.id, {})
        result = super(Faculty, self).unlink()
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
