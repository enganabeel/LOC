# -*- coding: utf-8 -*-
from odoo import _, api, fields, models


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    job_count = fields.Integer(string='Job Position Count', compute='_compute_job_count')

    hierarchy_level = fields.Integer(
        string='Hierarchy Level', compute='_compute_hierarchy_level', store=True,
        help='Depth in the department tree: 0 for a department with no parent, '
             'parent\'s level + 1 otherwise.',
    )
    chart_color_class = fields.Char(
        string='Chart Color Class', compute='_compute_chart_color_class', store=True,
        help='CSS class for the Department Structure org chart card, derived from '
             'hierarchy_level (capped at 4, so anything 4 levels below a root shares '
             'the deepest color band).',
    )
    is_available = fields.Boolean(
        string='Available',
        help='Marked departments are highlighted light yellow on the Department Structure org chart.',
    )
    @api.depends('parent_id', 'parent_id.hierarchy_level')
    def _compute_hierarchy_level(self):
        for department in self:
            department.hierarchy_level = (
                department.parent_id.hierarchy_level + 1 if department.parent_id else 0
            )

    @api.depends('hierarchy_level')
    def _compute_chart_color_class(self):
        for department in self:
            level = min(department.hierarchy_level or 0, 4)
            department.chart_color_class = f'o_org_dept_level_{level}'

    @api.depends()
    def _compute_job_count(self):
        job_data = self.env['hr.job']._read_group(
            [('department_id', 'in', self.ids), ('active', '=', True)],
            ['department_id'], ['__count'],
        )
        counts = {department.id: count for department, count in job_data}
        for department in self:
            department.job_count = counts.get(department.id, 0)

    def action_view_department_jobs(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Job Positions'),
            'res_model': 'hr.job',
            'view_mode': 'list,form',
            'domain': [('department_id', '=', self.id)],
            'context': {'default_department_id': self.id},
        }
