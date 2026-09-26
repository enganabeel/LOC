# -*- coding: utf-8 -*-
"""
Re-applies the Department Type -> CEO linking (dept_type-driven, no
hardcoded IDs or names) in case the intervening 18.0.1.0.8 migration
already ran on this database and set some committee-typed
department's parent_id back to NULL. Safe to run again either way:
matches purely on current dept_type values, same as the
create()/write() override this version restores.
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
