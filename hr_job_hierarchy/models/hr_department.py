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
    job_list_text = fields.Text(
        string='Job Positions (list)', compute='_compute_job_list_text',
        help='Distinct job position titles in this department, with a count for any '
             'title held by more than one job record, one per line. Shown on the '
             '"Jobs by Department" org chart card.',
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

    @api.depends()
    def _compute_job_list_text(self):
        title_data = self.env['hr.job']._read_group(
            [('department_id', 'in', self.ids), ('active', '=', True)],
            ['department_id', 'name'], ['__count'],
        )
        titles_by_dept = {}
        for department, name, count in title_data:
            titles_by_dept.setdefault(department.id, []).append((name or _('(untitled)'), count))
        for department in self:
            titles = sorted(titles_by_dept.get(department.id, []))
            lines = [f'{name} x{count}' if count > 1 else name for name, count in titles]
            department.job_list_text = '\n'.join(f'• {line}' for line in lines)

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

    @api.model_create_multi
    def create(self, vals_list):
        departments = super().create(vals_list)
        departments.filtered(lambda d: d.dept_type == 'committee')._link_committee_to_ceo()
        return departments

    def write(self, vals):
        res = super().write(vals)
        if vals.get('dept_type') == 'committee':
            self.filtered(lambda d: d.dept_type == 'committee')._link_committee_to_ceo()
        return res

    def _link_committee_to_ceo(self):
        """Keep committee-typed departments attached to the CEO, purely by
        Department Type -- no hardcoded department IDs or names. Whenever a
        department is set (or created) with dept_type='committee', it is
        re-parented under whichever department currently has
        dept_type='ceo' (if any) and laid out horizontally alongside it.
        """
        ceo = self.search([('dept_type', '=', 'ceo')], limit=1)
        if not ceo:
            return
        for department in self:
            if department.id == ceo.id:
                continue
            department.write({'parent_id': ceo.id, 'chart_layout': 'normal'})
        if ceo.chart_layout != 'normal':
            ceo.chart_layout = 'normal'
