frappe.ui.form.on('Brick Dispatch', {
  setup(frm) {
    frm.set_query('grading', () => ({filters: {docstatus: 1, season: frm.doc.season || ""}}));
  }
});
