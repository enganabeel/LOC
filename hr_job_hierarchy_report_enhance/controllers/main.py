# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

from .tree import build_nodes, prune_by_level, totals, without_ceo_office


class PositionalStructureReport(http.Controller):

    @staticmethod
    def _to_int(value):
        try:
            return int(value)
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _descendants(root):
        """``root`` plus every job reporting to it, directly or not (cycle safe)."""
        result = root
        frontier = root
        while frontier:
            frontier = request.env['hr.job'].search(
                [('parent_id', 'in', frontier.ids)]) - result
            result |= frontier
        return result

    @http.route('/positional_structure_report', type='http', auth='user')
    def positional_structure_report(self, department_id=None, job_id=None, ceo_office='1', level='5', **kw):
        env = request.env
        job_id = self._to_int(job_id)
        department_id = self._to_int(department_id)
        show_ceo_office = str(ceo_office).lower() not in ('0', 'false', '')
        max_rank = self._to_int(level)
        max_rank = max_rank if 1 <= max_rank <= 5 else 5
        parent_of = lambda j: j.parent_id.id  # noqa: E731

        if job_id:
            # A job: show it and everybody below it, down to the lowest position.
            root_job = env['hr.job'].browse(job_id).exists()
            if not root_job:
                return request.not_found()
            jobs = self._descendants(root_job)
            if not show_ceo_office:
                jobs = without_ceo_office(jobs, parent_of, keep=root_job)
            roots = prune_by_level(build_nodes(jobs, parent_of, top=root_job), max_rank)
        elif department_id:
            # A department: show it with every job of it and of its sub-departments.
            department = env['hr.department'].browse(department_id).exists()
            if not department:
                return request.not_found()
            departments = env['hr.department'].search([('id', 'child_of', department.id)])
            jobs = env['hr.job'].search([('department_id', 'in', departments.ids)])
            if not show_ceo_office:
                jobs = without_ceo_office(jobs, parent_of)
            roots = [{
                'name': department.name or '',
                'sub': '',
                'css': 'dsr_ceo',
                'children': prune_by_level(build_nodes(jobs, parent_of), max_rank),
            }]
        else:
            return request.not_found()

        return request.render(
            'hr_job_hierarchy_report_enhance.positional_structure_report_page',
            {'roots': roots, 'totals': totals(roots)},
        )
