# -*- coding:utf-8 -*-

from odoo import api, fields, models
from ast import literal_eval


class HrContract(models.Model):
    _inherit = 'hr.contract'

    overtime_hourly_rate_holiday = fields.Float(
        'Overtime Hourly rate(Holiday)', compute='get_ot_rate')
    overtime_hourly_rate_working_day = fields.Float(
        'Overtime Hourly rate(Working day)', compute='get_ot_rate')

    @api.multi
    @api.model
    def get_ot_rate(self):
        conf_obj = self.env['ir.config_parameter'].sudo()
        for rec in self:
            overtime_hourly_rate_holiday = 0.00
            overtime_hourly_rate_working_day = 0.00
            manage_boolean = conf_obj.get_param('hr_attendance_overtime.manage_overtime_employees')
            if manage_boolean and rec.employee_id:
                overtime_hourly_rate_holiday = rec.employee_id.overtime_hourly_rate_holiday or 0.00
                overtime_hourly_rate_working_day = rec.employee_id.overtime_hourly_rate_working_day or 0.00
            else:
                overtime_hourly_rate_holiday = literal_eval(conf_obj.get_param(
                    'hr_attendance_overtime.overtime_hourly_rate_holiday',
                    default='False'))
                overtime_hourly_rate_working_day = literal_eval(conf_obj.get_param(
                    'hr_attendance_overtime.overtime_hourly_rate_working_day',
                    default='False'))
            rec.overtime_hourly_rate_holiday = overtime_hourly_rate_holiday
            rec.overtime_hourly_rate_working_day = overtime_hourly_rate_working_day
            
class HrEmployee(models.Model):
    _inherit = "hr.employee"

    overtime_hourly_rate_holiday = fields.Float('Overtime Hourly rate(Holiday)')
    overtime_hourly_rate_working_day = fields.Float('Overtime Hourly rate(Working day)')
    manage_over_time = fields.Boolean(string="Manage OT",compute='get_manage_ot')
    
    @api.multi
    @api.model
    def get_manage_ot(self):
        conf_obj = self.env['ir.config_parameter'].sudo()
        for rec in self:
            rec.manage_over_time = conf_obj.get_param('hr_attendance_overtime.manage_overtime_employees')