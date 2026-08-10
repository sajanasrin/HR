from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from datetime import timedelta
from odoo.tools import float_utils


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    shift_ids = fields.Many2many('hr.shift', string='Preferred Shifts')
