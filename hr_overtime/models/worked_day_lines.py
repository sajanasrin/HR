# -*- coding: utf-8 -*-

import logging
from datetime import timedelta, datetime
from odoo import models, fields, api, _, exceptions
from datetime import time as datetime_time, date
import time, pytz

from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT as DTF

_logger = logging.getLogger(__name__)


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    @api.multi
    def compute_sheet(self):
        for payslip in self:
            contract_ids = payslip.contract_id.ids or payslip.get_contract(
                payslip.employee_id, payslip.date_from, payslip.date_to)
            contract_ids_list = self.env['hr.contract'].browse(contract_ids)
            payslip.worked_days_line_ids = False
            payslip.input_line_ids = False
            worked_days_line_ids = payslip.get_worked_day_lines(
                contract_ids_list, payslip.date_from, payslip.date_to)
            input_line_ids = payslip.get_inputs(
                contract_ids_list, payslip.date_from, payslip.date_to)
            payslip.worked_days_line_ids = worked_days_line_ids
            payslip.input_line_ids = input_line_ids
            payslip.onchange_employee_id(
                payslip.date_from, payslip.date_to, payslip.employee_id.id,
                payslip.contract_id)
        return super(HrPayslip, self).compute_sheet()

    @api.model
    def get_worked_day_lines(self, contracts, date_from, date_to):
        res = super(HrPayslip, self).get_worked_day_lines(
            contracts, date_from, date_to)
        date_from = fields.Datetime.from_string(date_from)
        date_from += timedelta(days=-1)
        date_from = str(date_from)
        date_to = fields.Datetime.from_string(date_to)
        date_to += timedelta(days=1)
        date_to = str(date_to)
        c_filtered = contracts.filtered(
                lambda contract: contract.resource_calendar_id)
        for contract_val in c_filtered:
            resource_calendar_id = contract_val.resource_calendar_id
            attn_lines_first = self.env['hr.attendance'].search([
                ('check_in', '>=', date_from), ('check_out', '<=', date_to),
                ('employee_id', '=', contract_val.employee_id.id)])

            ovt_hours = self._prepare_overtime_hours(
                attn_lines_first, resource_calendar_id, contract_val)
            res += ovt_hours
        # below code is added to prevent the salary rule computation error
        s_codes = [i['code'] for i in res]
        if not c_filtered and self.employee_id and self.employee_id.contract_id:
            c_filtered = self.employee_id.contract_id
        if 'GLOBAL' not in s_codes:
            res.append({
                'name': 'Global Leaves',
                'sequence': 5,
                'code': 'GLOBAL',
                'number_of_days': 0.0,
                'number_of_hours': 0.0,
                'contract_id': c_filtered and c_filtered[0].id,
            })
        return res

    def _prepare_work_schedule(self, working_time):
        """
        :param working_time: active working schedule
        :return: list of dictionary containing working times
        grouped by day of week
        """
        result = {}
        for att_line in working_time.attendance_ids:
            dow = int(att_line.dayofweek)
            att_data = {
                'start': att_line.hour_from * 60,
                'end': att_line.hour_to * 60,
            }
            if dow not in result:
                result[dow] = []
            result[dow].append(att_data)
        return result

    def _prepare_overtime_hours(self, attendance, working_time, contract):
        result = []

        work_holiday = 0.0  # minutes
        work_normal = 0.0  # minutes
        count_holiday = 0
        count_normal = 0
        work_schedule = self._prepare_work_schedule(working_time)
        # Settings for ot min time
        conf_obj = self.env['ir.config_parameter'].sudo()
        ot_min = int(conf_obj.get_param('hr_attendance_overtime.ot_salary_limit'))
        
        for att_line in attendance:
            check_in = fields.Datetime.context_timestamp(
                att_line, fields.Datetime.from_string(att_line.check_in))
            check_out = fields.Datetime.context_timestamp(
                att_line, fields.Datetime.from_string(att_line.check_out))
            
            tz = pytz.timezone(self.env.user.partner_id.tz) or pytz.utc
            check_in = pytz.utc.localize(datetime.strptime(att_line.check_in, '%Y-%m-%d %H:%M:%S')).astimezone(tz)
            check_out = pytz.utc.localize(datetime.strptime(att_line.check_out, '%Y-%m-%d %H:%M:%S')).astimezone(tz)
            
            dow = check_in.weekday()
            if dow not in work_schedule:
                work_holiday += (check_out - check_in).seconds / 60
                count_holiday += 1
            else:
                minute_from = check_in.hour * 60 + check_in.minute
                minute_to = check_out.hour * 60 + check_out.minute
                to_add = 0
                for interval in work_schedule[dow]:
                    if (minute_from < interval['start'] and
                            minute_from < interval['end']):
                        to_add += interval['start'] - minute_from
                        break
                    if minute_from < interval['end']:
                        #  late for 1st interval
                        break
                active_interval = None
                for interval in work_schedule[dow]:
                    if minute_to > interval['end']:
                        active_interval = interval.copy()
                if active_interval:
                    to_add += minute_to - active_interval['end']
                if to_add > ot_min:
                    work_normal += to_add
                    if to_add > 0:
                        count_normal += 1

        hour_holiday = float(work_holiday) / 60
        hour_normal = float(work_normal) / 60

        result.append({
            'code': 'OVTH',
            'contract_id': contract.id,
            'number_of_days': count_holiday,
            'number_of_hours': hour_holiday,
            'name': 'Holidays Overtime Hours',
        })

        result.append({
            'code': 'OVTW',
            'contract_id': contract.id,
            'number_of_days': count_normal,
            'number_of_hours': hour_normal,
            'name': 'Working days Overtime Hours',
        })

        return result
