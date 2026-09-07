{
    "name": "Department Chart Types",
    "version": "1.0.0",
    "category": "Tools",
    "summary": "Department hierarchy with chart types, sequence ordering, and type colors.",
    "license": "LGPL-3",
    "depends": ["base", "hr", "web_org"],
    "data": [
        "security/ir.model.access.csv",
        "views/department_views.xml",
        "views/department_org_views.xml",
        "views/menus.xml",
        "data/department_types.xml",
    ],
    'assets': {
            'web.assets_backend': [
                'department_chart_types/static/src/scss/org_view.scss',
            ],
        },
    "installable": True,
    "application": True,
}
