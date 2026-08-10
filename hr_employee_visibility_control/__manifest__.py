# -*- coding: utf-8 -*-
{
    'name': 'Employee Visibility Control',
    'version': '11.0.1.0.1',
    'summary': 'Manage Employee visibility Control',
    'description': """
        User can only see own employee and contracts
        """,
    'category': 'Human Resources',
    'author': 'Al Khidma Systems',
       'website': 'http://www.alkhidmasystems.com',
    'company': '',
    'depends': ['hr_contract'],
    'data': [
        'security/employee_security.xml',
    ],
    'demo': [],
    'images': [],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
