frappe.ui.form.on('Brick Moulding', {
  setup(frm) {
    frm.set_query('soil_preparation', () => ({filters: {docstatus: 1, season: frm.doc.season || ""}}));
  }
});
frappe.ui.form.on("Brick Moulding", {
  moulded_qty(frm) { frm.trigger("preview_output"); },
  rejected_qty(frm) { frm.trigger("preview_output"); },
  preview_output(frm) { frm.set_value("green_qty", Math.max(0, (frm.doc.moulded_qty||0)-(frm.doc.rejected_qty||0))); }
});
