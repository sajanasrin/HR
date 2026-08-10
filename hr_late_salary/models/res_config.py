# -*- coding: utf-8 -*-

from odoo import api, fields, models, _


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    late_salary_limit = fields.Integer(
        string="Late Salary Limit (minutes)", default=10,
        help="Allowed time limit for check-in without salary deduction.")

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        ICPSudo = self.env['ir.config_parameter'].sudo()
        late_salary_limit = ICPSudo.get_param('late_salary_limit', default=10)
        res.update({'late_salary_limit': int(late_salary_limit)})
        return res

    @api.multi
    def set_values(self):
        super(ResConfigSettings, self).set_values()
        ICPSudo = self.env['ir.config_parameter'].sudo()
        ICPSudo.set_param("late_salary_limit", self.late_salary_limit)
