# -*- coding: utf-8 -*-
"""
In the department tree built from the WFP Org Design import, Audit,
Board & Committees Secretary, Cybersecurity and Deputy CEO all came in
as top-level Sectors (no parent) -- siblings of CEO Office, not linked
to it. The reference org chart (LOC Positional Structure PDF) shows
them as a committee/leadership block attached to the CEO.

This migration re-parents those four under CEO Office and lays CEO
Office's children out horizontally (chart_layout = 'normal'), so they
render as a row of siblings directly under/beside the CEO instead of
being disconnected roots.

It deliberately does NOT try to pin them onto the exact same chart row
CEO Office itself occupies (chart_column) -- that needs the row CEO
Office's own box ends up on, which depends on the whole chart's layout
and is easy to get wrong sight unseen. chart_column is now exposed on
the Department Structure / Jobs by Department views (same field
department_chart_types already shows on the Department form) for
manual fine-tuning once the result is visible.
"""

TARGET_NAMES = ['Deputy CEO', 'Audit', 'Board & Committees Secretary', 'Cybersecurity']


def migrate(cr, version):
    cr.execute("SELECT id FROM hr_department WHERE name = 'CEO Office' AND parent_id IS NULL LIMIT 1")
    row = cr.fetchone()
    if not row:
        return
    ceo_id = row[0]

    cr.execute(
        """
        UPDATE hr_department
        SET parent_id = %s, chart_layout = 'normal'
        WHERE name = ANY(%s) AND parent_id IS NULL
        """,
        (ceo_id, TARGET_NAMES),
    )
    cr.execute("UPDATE hr_department SET chart_layout = 'normal' WHERE id = %s", (ceo_id,))
