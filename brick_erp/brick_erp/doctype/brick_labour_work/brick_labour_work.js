frappe.ui.form.on('Brick Labour Work', {
  setup(frm) {
    frm.set_query('moulding', () => ({filters: {docstatus: 1, season: frm.doc.season || ""}}));
  }
});
frappe.ui.form.on("Brick Labour Work", {
  wage_basis(frm) {
    if (frm.doc.wage_basis==="Piece Rate") frm.set_value("days",0);
    else frm.set_value("piece_qty",0);
    frm.trigger("preview_wage");
  },
  piece_qty(frm) { frm.trigger("preview_wage"); },
  days(frm) { frm.trigger("preview_wage"); },
  rate(frm) { frm.trigger("preview_wage"); },
  preview_wage(frm) {
    const qty=frm.doc.wage_basis==="Piece Rate"?(frm.doc.piece_qty||0)/1000:(frm.doc.days||0);
    frm.set_value("amount",Math.round(qty*(frm.doc.rate||0)*100)/100);
  }
});
