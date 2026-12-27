frappe.ui.form.on('Brick Firing', {
  setup(frm) {
    frm.set_query('drying', () => ({filters: {docstatus: 1, season: frm.doc.season || ""}}));
  }
});
frappe.ui.form.on("Brick Firing", {
  loaded_qty(frm) { frm.trigger("preview_output"); },
  firing_loss(frm) { frm.trigger("preview_output"); },
  preview_output(frm) { frm.set_value("fired_qty", Math.max(0,(frm.doc.loaded_qty||0)-(frm.doc.firing_loss||0))); }
});
