# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class HrJobPositionalReportWizard(models.TransientModel):
    _name = 'hr.job.positional.report.wizard'
    _description = 'Positional Structure By Sector'

    department_id = fields.Many2one('hr.department', string='Department')
    job_id = fields.Many2one('hr.job', string='Job Position')
    show_ceo_office = fields.Boolean(
        string='CEO Office', default=True,
        help="Checked: show the CEO office and the jobs reporting to it. "
             "Unchecked: the report is drawn without them.")

    max_level = fields.Selection(
        [('1', 'N-1'), ('2', 'N-2'), ('3', 'N-3'), ('4', 'N-4'), ('5', 'Below N-4')],
        string='Level', default='5', required=True,
        help="Show the report down to this level only: N-1 = first level, N-2 = up to the "
             "second, ... Below N-4 = everything.")

    @api.onchange('department_id')
    def _onchange_department_id(self):
        if self.department_id:
            self.job_id = False

    @api.onchange('job_id')
    def _onchange_job_id(self):
        if self.job_id:
            self.department_id = False

    def action_show_report(self):
        self.ensure_one()
        if self.job_id:
            url = '/positional_structure_report?job_id=%d' % self.job_id.id
        elif self.department_id:
            url = '/positional_structure_report?department_id=%d' % self.department_id.id
        else:
            raise UserError(_('Please select a department or a job position.'))
        url += '&ceo_office=%d' % (1 if self.show_ceo_office else 0)
        url += '&level=%s' % (self.max_level or '5')
        return {'type': 'ir.actions.act_url', 'url': url, 'target': 'new'}
