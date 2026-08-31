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

    @api.model
    def _autotype_pdf_structure(self):
        """Type the EXISTING departments per the LOC Positional Structure PDF.

        Called from data/department_types.xml via <function>. It only *updates*
        dept_type on records that already exist - it never creates a department.

          * Board of Directors / CEO / Deputy CEO            -> ceo
          * Audit, NRC, Cybersecurity, Board Secretary, ...  -> committee
          * the 6 sectors directly under CEO                 -> sector
          * departments directly under a sector              -> department
          * anything deeper under the CEO tree               -> function
          * everything else (e.g. stock 'Administration')    -> left unchanged
        """
        alld = self.with_context(active_test=False).search([])

        ceo_names = {'Board of Directors', 'CEO', 'Deputy CEO'}
        committee = {
            'Audit, Risk & Cybersecurity', 'NRC', 'NRC**', 'Audit',
            'Cybersecurity', 'Board & Committees Secretary',
        }
        sector_nm = {
            'Operations', 'Commercial and Experience', 'Marketing & Communication',
            'Legal', 'Shared Services', 'Planning',
        }

        board = alld.filtered(lambda d: d.name == 'Board of Directors' and not d.parent_id)[:1]
        ceo = alld.filtered(lambda d: d.name == 'CEO' and d.parent_id in board)[:1]
        sectors = alld.filtered(lambda d: d.name in sector_nm and d.parent_id == ceo)
        sector_ids = set(sectors.ids)
        ceo_id = ceo.id if ceo else 0

        for d in alld:
            if d.name in ceo_names:
                new_type = 'ceo'
            elif d.name in committee:
                new_type = 'committee'
            elif d.id in sector_ids:
                new_type = 'sector'
            elif d.parent_id.id in sector_ids:
                new_type = 'department'
            elif (ceo and ('/%d/' % ceo_id) in (d.parent_path or '')) or (d.id == ceo_id):
                new_type = 'function'
            else:
                new_type = None  # unrelated -> keep as-is

            if new_type and d.dept_type != new_type:
                d.dept_type = new_type
        return True