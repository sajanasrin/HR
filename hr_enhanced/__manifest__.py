# -*- coding: utf-8 -*-
{
    'name': 'HR Enhanced - Shifts',
    'version': '11.0.1.0.0',
    'summary': 'HR Management',
    'sequence': 1,
    'description': """ 
        """,
    'category': 'Human Resources',
    'author': 'Al Khidma Systems',
       'website': 'http://www.alkhidmasystems.com',
    'company': '',
    'depends': [
                'hr', 'hr_payroll'
                ],
    'data': [
        'security/ir.model.access.csv',
        'views/employee.xml',
        'views/res_company.xml',
    ],
    'images': [],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
}
