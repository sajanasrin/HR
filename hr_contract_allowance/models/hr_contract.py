# -*- coding: utf-8 -*-

from odoo import api, fields, models, tools, _


class HrContract(models.Model):
    _inherit = 'hr.contract'

    wage = fields.Monetary(
        'Basic Salary', digits=(16, 2), required=True,
        help="Employee's monthly gross Basic Salary.")
    allowance_contract_ids = fields.One2many(
        'allowance.contract', 'contract_id', string='Allowances')
    
    total_salary = fields.Float(compute='_compute_wage_allow',string='Total Salary',store=True) 
    
    @api.depends('allowance_contract_ids','allowance_contract_ids.allowance_amount','wage')
    def _compute_wage_allow(self):
        for rec in self:
            wage_allowance = 0.00
            wage_allowance += rec.wage
            for allowance in rec.allowance_contract_ids:
                wage_allowance += allowance.allowance_amount
            rec.total_salary = wage_allowance
