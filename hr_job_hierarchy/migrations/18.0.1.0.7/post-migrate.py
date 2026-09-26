# -*- coding: utf-8 -*-
"""
One-time catch-up for departments that already have Department Type
set to Committee (or CEO) by the time this module is upgraded: links
every committee-typed department to whichever department is typed
CEO, and lays that CEO department's children out horizontally.

Driven entirely by dept_type (from department_chart_types) -- no
hardcoded department IDs or names. Going forward, hr_department.py's
create()/write() override applies the same rule live whenever a
department's Department Type is set to Committee, so this migration
only matters for departments tagged before this version was installed.
"""


def migrate(cr, version):
    cr.execute("SELECT id FROM hr_department WHERE dept_type = 'ceo' LIMIT 1")
    row = cr.fetchone()
    if not row:
        return
    ceo_id = row[0]

    cr.execute(
        """
        UPDATE hr_department
        SET parent_id = %s, chart_layout = 'normal'
        WHERE dept_type = 'committee' AND id != %s
        """,
        (ceo_id, ceo_id),
    )
    cr.execute("UPDATE hr_department SET chart_layout = 'normal' WHERE id = %s", (ceo_id,))
