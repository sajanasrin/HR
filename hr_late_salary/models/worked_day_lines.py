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

            # add late hours - start
            late_hours = self._prepare_late_hours(
                attn_lines_first,
                resource_calendar_id)
            late_hours['contract_id'] = contract_val.id
            res.append(late_hours)
            # add late hours - end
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

    def _prepare_late_hours(self, attendance, working_time):
        """Prepare the late hours(for salary deduction)
        based on the attendance and working time"""
        work_schedule = self._prepare_work_schedule(working_time)
        late_hours = 0
        late_days = 0
        for att_line in attendance.filtered(lambda a_l: a_l.check_in):
            check_in = fields.Datetime.context_timestamp(
                att_line, fields.Datetime.from_string(att_line.check_in))
            tmp = self.fetch_late_hours(check_in, work_schedule)
            late_hours += tmp
            if tmp > 0:
                late_days += 1
        return {
            'code': 'LATE',
            'number_of_days': late_days,
            'number_of_hours': late_hours,
            'name': 'Late Hours',
        }

    def fetch_late_hours(self, date_val, schedule, operation="check_in"):
        late_hours = 0
        dow = date_val.weekday()
        # minute of date
        m_od = date_val.hour * 60 + date_val.minute
        ICPSudo = self.env['ir.config_parameter'].sudo()
        late_max = ICPSudo.get_param('late_salary_limit', default=10)  # minutes
        late_max = late_max and int(late_max) or 10
        schedule_time = schedule.get(dow, [])
        if operation == 'check_in':
            for time_line in schedule_time:
                if m_od <= time_line['end'] and m_od - time_line['start'] > 0:
                    time_diff = m_od - time_line['start']
                    late_hours += time_diff if time_diff > late_max else 0
        return float(late_hours) / 60
