# -*- coding: utf-8 -*-

import logging

from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    overtime_hourly_rate_holiday = fields.Float(
        'Overtime Hourly rate(Holiday)')
    overtime_hourly_rate_working_day = fields.Float(
        'Overtime Hourly rate(Working day)')
    manage_overtime_employees = fields.Boolean(string="Different Over Time for Employees")
    ot_salary_limit = fields.Integer(string="OT Salary After (minutes)", default=30,help="Allowed time after for check-out to get OT.")

    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        res.update(
            overtime_hourly_rate_holiday=float(
                self.env['ir.config_parameter'].sudo().get_param(
                    'hr_attendance_overtime.overtime_hourly_rate_holiday')),
            overtime_hourly_rate_working_day=float(
                self.env['ir.config_parameter'].sudo().get_param(
                    'hr_attendance_overtime.overtime_hourly_rate_working_day')),
            manage_overtime_employees= self.env['ir.config_parameter'].sudo().get_param('hr_attendance_overtime.manage_overtime_employees'),
            ot_salary_limit = int(self.env['ir.config_parameter'].sudo().get_param('hr_attendance_overtime.ot_salary_limit',default=30)),
        )
        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        self.env['ir.config_parameter'].sudo().set_param(
            'hr_attendance_overtime.overtime_hourly_rate_holiday',
            self.overtime_hourly_rate_holiday)
        self.env['ir.config_parameter'].sudo().set_param(
            'hr_attendance_overtime.overtime_hourly_rate_working_day',
            self.overtime_hourly_rate_working_day)
        self.env['ir.config_parameter'].sudo().set_param('hr_attendance_overtime.manage_overtime_employees', self.manage_overtime_employees)
        
        self.env['ir.config_parameter'].sudo().set_param('hr_attendance_overtime.ot_salary_limit', self.ot_salary_limit)
