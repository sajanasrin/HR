# -*- coding: utf-8 -*-
{
    'name': 'HR Late Salary Cut',
    'version': '10.0.1.0.2',
    'summary': 'Late Salary Deduction Based On Attendance',
    'category': 'Human Resources',
    'author': 'Al Kidhma Systems',
    'company': '',
    'website': 'http://www.alkhidmasystems.com',
    'depends': ['hr_payroll', 'hr_attendance','hr_contract_allowance'],
    'data': [
        'data/salary_rule.xml',
        'views/res_config_settings_views.xml',
    ],
    'images': [],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
