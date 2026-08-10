from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class HrShift(models.Model):
    _name = "hr.shift"

    name = fields.Char('Name', required=True)
    hour_from = fields.Float(string='Work from', required=True, index=True,
                             help="Start and End time of working.\n"
                                  "A specific value of 24:00 is interpreted as 23:59:59.999999.")
    hour_to = fields.Float(string='Work to', required=True)
    company_id = fields.Many2one('res.company', 'Employee', required=True)

    @api.model
    def name_get(self):
        res = []
        for each in self:
            hr = each.hour_from
            minute = round(60 * (hr % 1), 2)
            if minute < 10:
                min = '0' + str(int(minute))
            else:
                min = str(int(minute))
            hr_from = str(int(hr)) + ":" + min
            hr = each.hour_to
            minute = round(60 * (hr % 1), 2)
            if minute < 10:
                min = '0' + str(int(minute))
            else:
                min = str(int(minute))
            hr_to = str(int(hr)) + ":" + min
            name = each.name + " (" + hr_from + ' - ' + hr_to + ')'
            res.append((each.id, name))
        return res
