# -*- coding: utf-8 -*-
"""
Undoes what the Department Type -> CEO auto-linking (18.0.1.0.7 and the
hr.department create()/write() override it shipped with) did: any
committee-typed department that got re-parented under a ceo-typed
department is set back to a top-level department (parent_id = NULL).

This whole feature -- the auto-linking override and the column_field
wiring on Department Structure -- is reverted alongside this
migration, as a suspected contributor to the Positional
Structure / Jobs by Department chart getting stuck on a permanent
loading spinner. Only rows matching the exact pattern the override
created are touched, to avoid disturbing anything else in the tree.
"""


def migrate(cr, version):
    cr.execute(
        """
        UPDATE hr_department AS d
        SET parent_id = NULL
        FROM hr_department AS ceo
        WHERE d.dept_type = 'committee'
          AND ceo.dept_type = 'ceo'
          AND d.parent_id = ceo.id
        """
    )
