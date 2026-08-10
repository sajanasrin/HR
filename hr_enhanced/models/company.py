from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    shift_ids = fields.One2many('hr.shift', 'company_id', 'Shifts Available')
