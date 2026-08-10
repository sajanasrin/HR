# -*- coding: utf-8 -*-
from odoo import models, api, fields, _
from datetime import datetime
from odoo import SUPERUSER_ID
import time,  pytz,base64
from dateutil.relativedelta import relativedelta
from datetime import timedelta, date
import calendar

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    def attendance_report_alert_employee(self):
        
        date_start = datetime.now().replace(day=1 ,hour=0, minute=0, second=0, microsecond=0)
        date_stop = datetime.now().replace(hour=23, minute=59, second=59, microsecond=0)
        date_from1 = date_start.date()
        date_start = date_start - timedelta(hours=3)
        date_stop = date_stop - timedelta(hours=3)
        
        print_start = datetime.strptime(str(date_start), '%Y-%m-%d %H:%M:%S').date().strftime("%d/%m/%Y")
        print_stop = datetime.strptime(str(date_stop), '%Y-%m-%d %H:%M:%S').date().strftime("%d/%m/%Y")
        
        data = {'date_start': str(date_start), 'date_stop': str(date_stop), 'employee_id': [self.id,self.name]}
        data.update({'form': data})
        REPORT_ID = 'hr_attendances_email.action_report_employee_attendancee'
        pdf = self.env.ref(REPORT_ID).render_qweb_pdf(self.ids, data=data)
        b64_pdf = base64.b64encode(pdf[0])
        ATTACHMENT_NAME = 'Attendance Report: ' + print_start+"-"+print_stop
        attachment_id = self.env['ir.attachment'].create({
            'name': ATTACHMENT_NAME,
            'type': 'binary',
            'datas': b64_pdf,
            'datas_fname': ATTACHMENT_NAME + '.pdf',
            # 'store_fname': ATTACHMENT_NAME + '.pdf',
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/x-pdf'
        })
        # mail_to_hr = self.env['ir.config_parameter'].sudo().get_param('hr_complete_solution.mail_to_hr')
        # from_email = mail_to_hr
        mail_values = {
            'reply_to': self.work_email,
            'email_to': self.work_email,
            'subject': ATTACHMENT_NAME,
            'body_html': """<div>
                                                <p>Hello,</p>
                                                <p>This email was created automatically.
                                                Please find the attached Attendance report.</p>
                                            </div>
                                            <div>Thank You</div>""",
            'attachment_ids': [(4, attachment_id.id)]
        }
        mail_id = self.env['mail.mail'].create(mail_values)
        mail_id.send()
        if mail_id.state == 'exception':
            message = mail_id.failure_reason
            self.env.user.notify_warning(message, title='Mail Delivery Failed !!!', sticky=True)
        else:
            message = "Attendance Report mail sent successfully."
            self.env.user.notify_info(message, title='Email sent', sticky=True)

    @api.model
    def employee_attendance_report_alert_mail(self, cron_mode=True):
        last_day_of_month = calendar.monthrange(date.today().year,date.today().month)[1]
        if last_day_of_month == date.today().day:
            employees = self.env['hr.employee'].search([('work_email','!=',False)])
            for employee in employees:
                employee.attendance_report_alert_employee()
