# -*- coding: utf-8 -*-
from odoo import fields, models


class HrJob(models.Model):
    _inherit = 'hr.job'

    region = fields.Selection(
        selection=[
            ('riyadh', 'Riyadh'),
            ('makkah', 'Makkah'),
            ('madinah', 'Madinah'),
            ('qassim', 'Qassim'),
            ('eastern_province', 'Eastern Province'),
            ('asir', 'Asir'),
            ('tabuk', 'Tabuk'),
            ('hail', 'Hail'),
            ('northern_borders', 'Northern Borders'),
            ('jazan', 'Jazan'),
            ('najran', 'Najran'),
            ('al_bahah', 'Al Bahah'),
            ('al_jouf', 'Al Jouf'),
        ],
        string='Region',
    )
