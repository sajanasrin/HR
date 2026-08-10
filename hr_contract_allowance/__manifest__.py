# -*- coding: utf-8 -*-
{
    'name': 'Allowance in Contract',
    'version': '10.0.1.0.0',
    'summary': 'HR Management',
    'description': """ 
        """,
    'category': 'Human Resources',
    'author': 'Al Khidma Systems',
    'website': 'http://www.alkhidmasystems.com',
    'company': '',
    'depends': ['hr_contract','hr_payroll'],
    'data': [
        'data/hr_payroll_demo.xml',
        'security/ir.model.access.csv',
        'views/hr_contract.xml',
    ],
    'images': [],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
    'demo': ['hr_payroll_demo.xml'],
}
