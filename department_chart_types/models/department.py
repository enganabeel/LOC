from odoo import _, models, fields, api
from odoo.exceptions import UserError

# Shared by dept_type and its search-only companion dept_type_branch, so the
# two always offer exactly the same options.
DEPT_TYPE_SELECTION = [
    ('ceo', 'CEO'),
    ('committee', 'Committee'),
    ('sector', 'Sector'),
    ('executive', 'Executive Department'),
    ('department', 'Department'),
    ('function', 'Function'),
]


class HrDepartment(models.Model):
    _inherit = 'hr.department'
    _order = 'type_sequence, sequence, name'

    dept_type = fields.Selection(
        DEPT_TYPE_SELECTION,
        string='Department Type', default='department', required=True)

    # Search-only companion to dept_type. Filtering on dept_type alone returns
    # bare boxes - pick 'Sector' and the chart loses every department and
    # function hanging under those sectors. This one matches a type *and*
    # everything below it, so a filtered chart is still a chart.
    dept_type_branch = fields.Selection(
        DEPT_TYPE_SELECTION,
        string='Type & Everything Below',
        compute='_compute_dept_type_branch',
        search='_search_dept_type_branch',
        help="Like Department Type, but a match also pulls in every department "
             "underneath it, so filtering keeps each matched box together with "
             "its whole sub-tree.")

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

    chart_layout = fields.Selection([
        ('normal', 'Horizontal'),
        ('hanging', 'Vertical'),
    ], string='Chart Layout',
        compute='_compute_chart_layout',
        store=True,
        readonly=False,
        help="How this department's CHILDREN are arranged in the org chart.\n"
             "Horizontal: children sit side by side in the row below.\n"
             "Vertical: children are stacked and progressively indented under "
             "this box. Vertical is inherited by the whole sub-tree unless a "
             "descendant is set back to Horizontal.\n"
             "Changing the Department Type recomputes this and discards a "
             "manual override.")

    chart_column = fields.Integer(
        string='Chart Row (pin)',
        default=0,
        help="0 = automatic. A value > 0 pins this box to that row of the org "
             "chart AND removes it from its parent's vertical stack. Used to "
             "keep one child horizontal while its siblings hang.")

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

    @api.depends('dept_type')
    def _compute_chart_layout(self):
        # 'department' and 'function' would inherit 'hanging' from their sector
        # anyway; setting it explicitly makes 'normal' a meaningful override -
        # flipping one department to Horizontal spreads *its* functions side by
        # side while the department itself still hangs under its sector.
        layout_map = {
            'ceo': 'normal',         # Board / CEO / Deputy CEO: horizontal row
            'committee': 'hanging',  # 'Audit, Risk & Cybersecurity' stacks 'Audit'
            'sector': 'hanging',     # PDF N-1 -> N-2 vertical indented list
            'executive': 'hanging',
            'department': 'hanging',
            'function': 'hanging',
        }
        for record in self:
            record.chart_layout = layout_map.get(record.dept_type, 'normal')

    @api.depends('dept_type')
    def _compute_dept_type_branch(self):
        # Not stored and never written: the field exists to carry the sub-tree
        # search below. Mirroring dept_type keeps it meaningful if it is read.
        for record in self:
            record.dept_type_branch = record.dept_type

    def _search_dept_type_branch(self, operator, value):
        """Expand a type into that type plus its whole sub-tree.

        ``[('dept_type_branch', '=', 'sector')]`` becomes
        ``[('id', 'in', <every sector and every descendant of one>)]``.
        """
        if operator not in ('=', '!=', 'in', 'not in'):
            raise UserError(_(
                'Unsupported operator %s for "Type & Everything Below".',
                operator,
            ))
        values = value if isinstance(value, (list, tuple)) else [value]
        values = [v for v in values if v]
        negate = operator in ('!=', 'not in')

        if not values:
            # dept_type is required, so "no type" matches nothing.
            return [('id', '!=' if negate else '=', False)]

        # Expand with active_test off: an archived department must still relay
        # its children, and a search for archived records has to find them. The
        # caller's own domain decides which of these ids survive.
        all_departments = self.with_context(active_test=False)
        roots = all_departments.search([('dept_type', 'in', values)])
        branch = all_departments.search([('id', 'child_of', roots.ids)]) if roots else roots
        return [('id', 'not in' if negate else 'in', branch.ids)]

    def _loc_hanging_span(self, parent, skip=None):
        """Number of chart rows the hanging descendants of ``parent`` occupy.

        Mirrors the Highcharts organization ``setNodeColumn`` arithmetic: every
        hanging descendant is given a column of its own, so the span is simply
        the size of the sub-tree - excluding ``skip``, which is column-pinned
        and therefore not part of the stack.
        """
        total = 0
        for child in parent.with_context(active_test=False).child_ids:
            if skip and child.id == skip.id:
                continue
            total += 1 + self._loc_hanging_span(child)
        return total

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

        It then seeds the chart geometry that dept_type alone cannot express:
        the Board hangs (so its committees stack vertically beside it) while
        the CEO / Deputy CEO row is pinned back out of that stack.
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

        # --- chart geometry (PDF page 3) ------------------------------------
        # chart_layout is a stored editable compute keyed on dept_type, so the
        # sectors, committees and departments are already right by the time we
        # get here. Only the Board needs an exception: its committees must stack
        # vertically while the CEO branch stays a horizontal row, and the
        # Highcharts `layout` option is parent-level only. So the Board hangs,
        # and the CEO is lifted back out of that stack with an explicit column
        # pin (Highcharts skips its whole hanging block for a pinned node).
        if board and ceo:
            board.chart_layout = 'hanging'
            ceo.chart_layout = 'normal'

            # The committees that hang off the Board are stacked by the chart
            # itself. The live data parents some of them under the CEO instead,
            # where they would land in the sector row - pin those onto the rows
            # continuing the Board's stack so the whole set still reads as one
            # committee column, as it does in the PDF.
            row = self._loc_hanging_span(board, skip=ceo)
            strays = alld.filtered(
                lambda d: d.dept_type == 'committee'
                and ('/%d/' % ceo_id) in (d.parent_path or '')
            ).sorted(lambda d: (d.type_sequence, d.sequence, d.name or ''))
            for stray in strays:
                row += 1
                # Non-clobbering, unlike the dept_type loop above: re-running
                # -u keeps whatever row the user tuned by hand.
                if not stray.chart_column:
                    stray.chart_column = row
            if not ceo.chart_column:
                ceo.chart_column = row + 1

            # Deputy CEO sits on the CEO's own row in the PDF; without a pin it
            # would drop into the sector row below.
            deputy = alld.filtered(lambda d: d.name == 'Deputy CEO')[:1]
            if deputy and not deputy.chart_column:
                deputy.chart_column = ceo.chart_column
        return True