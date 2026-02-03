from odoo import models, fields

class ActionLog(models.Model):
    _name = 'action.log'
    _description = 'Action Log'

    name = fields.Char(string="Name", required=True)
    action_time = fields.Datetime(string="Action Time", default=fields.Datetime.now)
    user_id = fields.Many2one('res.users', string="User", required=True)
    model_name = fields.Char(string="Model", required=True)
    record_id = fields.Integer(string="Record ID")
    action_type = fields.Selection([('create', 'Create'), ('write', 'Write'), ('unlink', 'Unlink')], string="Action Type", required=True)
    details = fields.Text(string="Details")

