# -*- coding: utf-8 -*-
from odoo import models, api, _


class HrPayslip(models.Model):
    _inherit = "hr.payslip"

    @api.model
    def get_inputs(self, contracts, date_from, date_to):
        result = super(HrPayslip, self).get_inputs(contracts, date_from, date_to)
        for rec in result:
            if rec['code'] == 'COMMISSION':
                contract = self.env['hr.contract'].search([('id', '=', rec['contract_id'])])
                employee = contract.employee_id
                commission_final = 0.0
                doctor = self.env['medical.physician'].search([('name.user_id', '=', employee.user_id.id)])
                if employee.user_id and doctor:
                    dom = [('date_invoice', '>=', date_from),
                           ('date_invoice', '<=', date_to),
                           ('is_patient', '=', True),
                           ('type', '=', 'out_invoice'),
                           ('dentist', '=', doctor.id),
                           ('state', 'in', ['open', 'paid'])]
                    invoice_ids = self.env['account.invoice'].search(dom)
                    income_sale_price = 0.0
                    material_cost = 0.0
                    for each_record in invoice_ids:
                        income_sale_price += each_record.amount_total
                        # for line in each_record.invoice_line_ids:
                        #     for consumable in line.product_id.consumable_ids:
                        #         x = (consumable.consu_product_id.lst_price * consumable.quantity) * line.quantity
                        #         material_cost += x
                    profit = income_sale_price - material_cost
                    dom_lab = [('date_invoice', '>=', date_from),
                               ('date_invoice', '<=', date_to),
                               ('company_id', '=', employee.company_id.id),
                               ('is_laboratory', '=', True),
                               ('dentist', '=', doctor.id),
                               ('type', '=', 'in_invoice'),
                               ('state', 'in', ['open', 'paid'])]
                    lab_bill_ids = self.env['account.invoice'].search(dom_lab)
                    lab_cost = sum(lab_bill.amount_total for lab_bill in lab_bill_ids)
                    profit -= lab_cost
                    dom_refund = [('date_invoice', '>=', date_from),
                                  ('date_invoice', '<=', date_to),
                                  ('company_id', '=', employee.company_id.id),
                                  ('is_patient', '=', True),
                                  ('dentist', '=', doctor.id),
                                  ('type', '=', 'out_refund'),
                                  ('state', 'in', ['open', 'paid'])]
                    refund_bill_ids = self.env['account.invoice'].search(dom_refund)
                    refund_cost = sum(refund_bill.amount_total for refund_bill in refund_bill_ids)
                    profit -= refund_cost
                    for commission in doctor.commission_ids:
                        from_amt = commission.from_amt
                        to_amt = commission.to_amt
                        commission_perc = commission.commission
                        c_between = from_amt <= profit <= to_amt
                        c_last = from_amt <= profit and not to_amt
                        if c_between:
                            commission_calc_amt = profit - from_amt
                            calculated_comm = (commission_calc_amt * commission_perc) / 100
                            if calculated_comm > 0:
                                commission_final += calculated_comm
                        if c_last:
                            commission_calc_amt = profit - from_amt
                            calculated_comm = (commission_calc_amt * commission_perc) / 100
                            if calculated_comm > 0:
                                commission_final += calculated_comm
                        if not c_between and not c_last and from_amt <= profit:
                            commission_calc_amt = to_amt - from_amt
                            calculated_comm = (commission_calc_amt * commission_perc) / 100
                            if calculated_comm > 0:
                                commission_final += calculated_comm
                rec['amount'] = commission_final

        return result
