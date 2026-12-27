frappe.ui.form.on('Brick Drying', {
  setup(frm) {
    frm.set_query('moulding', () => ({filters: {docstatus: 1, season: frm.doc.season || ""}}));
  }
});
frappe.ui.form.on("Brick Drying", {
  input_qty(frm) { frm.trigger("preview_output"); },
  loss_qty(frm) { frm.trigger("preview_output"); },
  preview_output(frm) { frm.set_value("dry_qty", Math.max(0,(frm.doc.input_qty||0)-(frm.doc.loss_qty||0))); }
});
