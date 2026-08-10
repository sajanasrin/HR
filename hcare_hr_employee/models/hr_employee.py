from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import date,datetime

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    qid_expiry = fields.Date('QID Expiry')
    passport_expiry = fields.Date('Passport Expiry')
    work_permit_expiry = fields.Date('Workpermit Expiry')
    health_card_expiry = fields.Date('Health Expiry')
    health_card = fields.Char('Health Card')
    license_no = fields.Char("License No")
    license_expiry = fields.Date('License Expiry')

    under_expiry_state = fields.Selection([
        ('done', 'Valid'),
        ('blocked', 'Expired')
    ], string='Document Valid', compute='_compute_under_valid_document')

    @api.depends('qid_expiry', 'passport_expiry', 'work_permit_expiry','health_card_expiry','visa_expire','license_expiry')
    def _compute_under_valid_document(self):
        for rec in self:
            rec.under_expiry_state = 'done'
            if rec.passport_expiry:
                if datetime.strptime(rec.passport_expiry, "%Y-%m-%d").date() < date.today():
                    rec.under_expiry_state = 'blocked'
            if rec.qid_expiry:
                if  datetime.strptime(rec.qid_expiry, "%Y-%m-%d").date() < date.today() and rec.under_expiry_state == 'done':
                    rec.under_expiry_state = 'blocked'
            if rec.health_card_expiry:
                if  datetime.strptime(rec.health_card_expiry, "%Y-%m-%d").date() < date.today() and rec.under_expiry_state == 'done':
                    rec.under_expiry_state = 'blocked'
            if rec.work_permit_expiry:
                if  datetime.strptime(rec.work_permit_expiry, "%Y-%m-%d").date() < date.today() and rec.under_expiry_state == 'done':
                    rec.under_expiry_state = 'blocked'
            if rec.visa_expire:
                if  datetime.strptime(rec.visa_expire, "%Y-%m-%d").date() < date.today() and rec.under_expiry_state == 'done':
                    rec.under_expiry_state = 'blocked'
            if rec.license_expiry:
                if  datetime.strptime(rec.license_expiry, "%Y-%m-%d").date() < date.today() and rec.under_expiry_state == 'done':
                    rec.under_expiry_state = 'blocked'



    
    
