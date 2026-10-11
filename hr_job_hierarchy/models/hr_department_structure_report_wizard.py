# -*- coding: utf-8 -*-
from odoo import fields, models


class HrDepartmentStructureReportWizard(models.TransientModel):
    _name = 'hr.department.structure.report.wizard'
    _description = 'Department Structure Report by Sector'

    department_id = fields.Many2one(
        'hr.department', string='Sector', required=True,
        help='A Sector or any other department. The report prints this '
             'department and everything under it.',
    )

    def action_print_report(self):
        self.ensure_one()
        report = self.env.ref('hr_job_hierarchy.action_report_department_structure')
        return report.report_action(self.department_id)
