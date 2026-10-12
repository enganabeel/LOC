# HR Job Hierarchy – Department Structure Report Enhancements (Odoo 18)

Extends `hr_job_hierarchy` by inheritance (base module untouched).

- Fixes overlapping cards (CEO assistants / committee) and misaligned connectors
- Card colours follow level order N-1..N-4 (matches the legend)
- Cards 30px wider (tune with `--dsr-grow` in `static/src/css/dsr_report_enhance.css`)
- Header: logo + company name (Settings > Companies) + report title

## Install
1. Copy the folder to your addons path, restart Odoo.
2. Apps > Update Apps List > install "HR Job Hierarchy - Department Structure Report Enhancements".
3. If you previously edited views 735/736/737/738 by hand in the UI, open each in developer mode
   and use "Reset View Architecture" first (the module specs are idempotent but this keeps things clean).
4. Hard-refresh the report (Ctrl+F5).

Not covered: the PDF report templates (they still colour by department type).
Replace `static/src/img/dsr_logo.png` to change the logo.
