frappe.ui.form.on('Brick Grading', {
  setup(frm) {
    frm.set_query('firing', () => ({filters: {docstatus: 1, season: frm.doc.season || ""}}));
  }
});
frappe.ui.form.on("Brick Grading", {
  grade_a(frm) { frm.trigger("preview_output"); },
  grade_b(frm) { frm.trigger("preview_output"); },
  grade_c(frm) { frm.trigger("preview_output"); },
  preview_output(frm) { frm.set_value("saleable_qty",(frm.doc.grade_a||0)+(frm.doc.grade_b||0)+(frm.doc.grade_c||0)); }
});
