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

Matched by External ID (from the wfp2_import.* namespace that import
created), not by name: hr.department.name is a translatable field,
stored as jsonb, so a plain `name = 'CEO Office'` comparison fails
against it at the SQL level.

It deliberately does NOT try to pin them onto the exact same chart row
CEO Office itself occupies (chart_column) -- that needs the row CEO
Office's own box ends up on, which depends on the whole chart's layout
and is easy to get wrong sight unseen. chart_column is now exposed on
the Department Structure / Jobs by Department views (same field
department_chart_types already shows on the Department form) for
manual fine-tuning once the result is visible.
"""

# CEO Office, Deputy CEO, Audit, Board & Committees Secretary, Cybersecurity
CEO_XMLID = 'd003'
TARGET_XMLIDS = ['d004', 'd001', 'd002', 'd006']


def _res_id(cr, module, name):
    cr.execute(
        "SELECT res_id FROM ir_model_data WHERE module = %s AND name = %s AND model = 'hr.department'",
        (module, name),
    )
    row = cr.fetchone()
    return row[0] if row else None


def migrate(cr, version):
    ceo_id = _res_id(cr, 'wfp2_import', CEO_XMLID)
    if not ceo_id:
        return

    target_ids = [rid for rid in (_res_id(cr, 'wfp2_import', xid) for xid in TARGET_XMLIDS) if rid]
    if target_ids:
        cr.execute(
            "UPDATE hr_department SET parent_id = %s, chart_layout = 'normal' WHERE id = ANY(%s)",
            (ceo_id, target_ids),
        )
    cr.execute("UPDATE hr_department SET chart_layout = 'normal' WHERE id = %s", (ceo_id,))
