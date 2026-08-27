from odoo import models, fields, api


class HrDepartment(models.Model):
    _inherit = 'hr.department'
    _order = 'type_sequence, sequence, name'

    dept_type = fields.Selection([
        ('ceo', 'CEO'),
        ('committee', 'Committee'),
        ('sector', 'Sector'),
        ('executive', 'Executive Department'),
        ('department', 'Department'),
        ('function', 'Function'),
    ], string='Department Type', default='department', required=True)

    type_sequence = fields.Integer(
        string='Type Sequence',
        compute='_compute_type_sequence',
        store=True,
        index=True
    )

    sequence = fields.Integer(string='Sequence', default=10)

    dept_color_class = fields.Char(
        string='Color Class',
        compute='_compute_dept_color_class',
        store=True
    )

    @api.depends('dept_type')
    def _compute_type_sequence(self):
        sequence_map = {
            'ceo': 1,
            'committee': 2,
            'sector': 3,
            'executive': 4,
            'department': 5,
            'function': 6,
        }
        for record in self:
            record.type_sequence = sequence_map.get(record.dept_type, 99)

    @api.depends('dept_type')
    def _compute_dept_color_class(self):
        color_map = {
            'ceo': 'o_dept_ceo',
            'committee': 'o_dept_committee',
            'sector': 'o_dept_sector',
            'executive': 'o_dept_executive',
            'department': 'o_dept_department',
            'function': 'o_dept_function',
        }
        for record in self:
            record.dept_color_class = color_map.get(record.dept_type, 'o_dept_department')