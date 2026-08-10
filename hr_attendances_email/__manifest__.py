# -*- coding: utf-8 -*-
{
    'name': 'HR Attendances Email',
    'version': '11.0.1.0.1',
    'summary': 'HR Attendances Email',
    'description': """
        Employee attendance report and\n
       mail to each employee at last working day of month\n
        
        """,
    'category': 'Human Resources',
    'author': 'Al Khidma Systems',
    'website': 'http://www.alkhidmasystems.com',
    'company': '',
    'depends': ['hr_attendance'],
    'data': [
        'data/cron.xml',
        'reports/report_attendance.xml',
        'reports/reports.xml',
        'wizard/report_employee_attendance_view.xml',
    ],
    'images': [],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
}
