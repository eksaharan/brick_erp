frappe.pages["brick-erp-dashboard"].on_page_load = function(wrapper) {
  const page = frappe.ui.make_app_page({parent:wrapper,title:"BrickERP",single_column:true});
  const root = $("<div class='brickerp-dashboard'></div>").appendTo(page.main);
  const style = document.createElement("style");
  style.textContent = `
  .brickerp-dashboard {--brick-accent:#b85c36; padding:12px 0 36px; color:var(--text-color);}
  .brickerp-dashboard * {box-sizing:border-box}
  .brickerp-dashboard .be-hero{border-radius:14px;background:#23382f;color:#f8f5eb;padding:22px;margin-bottom:18px;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
  .brickerp-dashboard .be-hero h2{color:inherit;margin:0 0 6px;font-size:24px}
  .brickerp-dashboard .be-hero p{margin:0;color:#c8d6cd}
  .brickerp-dashboard .be-select{background:#fff;color:#263a31;border:1px solid #cad4cd;padding:8px 12px;border-radius:7px;min-width:180px;max-width:100%}
  .brickerp-dashboard .be-metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-bottom:20px}
  .brickerp-dashboard .be-card{border:1px solid var(--border-color);background:var(--card-bg);border-radius:12px;padding:16px;min-width:0}
  .brickerp-dashboard .be-value{font-size:26px;font-weight:650;margin:8px 0 2px;line-height:1.1;overflow-wrap:anywhere}
  .brickerp-dashboard .be-muted{color:var(--text-muted);font-size:12px}
  .brickerp-dashboard .be-panels{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:14px;margin-bottom:22px}
  .brickerp-dashboard h3{font-size:16px;margin:0 0 14px;font-weight:600}
  .brickerp-dashboard .be-bars{height:152px;display:flex;gap:8px;align-items:flex-end}
  .brickerp-dashboard .be-day{flex:1;display:flex;flex-direction:column;align-items:center;min-width:0;gap:5px}
  .brickerp-dashboard .be-bar{background:#b85c36;width:80%;max-width:44px;border-radius:5px 5px 0 0}
  .brickerp-dashboard .be-strip{height:7px;border-radius:12px;background:var(--subtle-fg);overflow:hidden;margin:6px 0 12px}
  .brickerp-dashboard .be-strip span{display:block;height:100%;background:#69927a;border-radius:12px}
  .brickerp-dashboard .be-line{display:flex;justify-content:space-between;gap:10px}
  .brickerp-dashboard .be-groups{display:grid;grid-template-columns:repeat(auto-fit,minmax(225px,1fr));gap:14px}
  .brickerp-dashboard .be-entry{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:9px 0;border-top:1px solid var(--border-color)}
  .brickerp-dashboard .be-link{border:0;background:transparent;text-align:left;color:var(--text-color);font:inherit;padding:6px 0;cursor:pointer}
  .brickerp-dashboard .be-link:hover{text-decoration:underline}
  .brickerp-dashboard .be-new{padding:6px 10px;border:1px solid var(--border-color);border-radius:7px;background:var(--subtle-fg);color:var(--text-color);cursor:pointer;white-space:nowrap}
  @media(max-width:650px){.brickerp-dashboard .be-panels{grid-template-columns:1fr}.brickerp-dashboard .be-metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.brickerp-dashboard .be-card{padding:12px}.brickerp-dashboard .be-value{font-size:22px}.brickerp-dashboard .be-hero{padding:16px}.brickerp-dashboard .be-select{width:100%}}
  `;
  root[0].append(style);
  const body=document.createElement("div"); root[0].append(body);
  let selected=null;
  const fmt=(n)=>Number(n||0).toLocaleString("en-IN",{maximumFractionDigits:2});
  const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
  function render(data){
    body.replaceChildren();
    const hero=el("div","be-hero"); const intro=el("div");
    intro.append(el("h2",null,data.plant||"BrickERP Operations"),el("p",null,"Manual moulding · Zig-zag kiln · "+data.date));
    hero.append(intro);
    const select=el("select","be-select");select.setAttribute("aria-label","Manufacturing season");
    if(!data.seasons.length){const op=el("option",null,"No seasons configured");select.append(op);select.disabled=true;}
    else for(const s of data.seasons){const op=el("option",null,s.name+" · "+s.status);op.value=s.name;op.selected=s.name===data.season;select.append(op);}
    select.onchange=()=>{selected=select.value;load();};hero.append(select);body.append(hero);
    if(!data.season){const m=el("div","be-card","Create a manufacturing season to start recording production. No demo transactions have been inserted.");body.append(m);}
    const metrics=el("div","be-metrics");
    for(const m of data.metrics){const card=el("div","be-card");card.append(el("div","be-muted",m.label),el("div","be-value",(m.unit==="INR"?"₹":"")+fmt(m.value)),el("div","be-muted",m.unit==="INR"?"Recorded amount":m.unit));metrics.append(card);}
    body.append(metrics);
    const panels=el("div","be-panels");
    if(data.trend.length){const card=el("div","be-card");card.append(el("h3",null,"Green bricks · last 7 days"));
      const bars=el("div","be-bars");const max=Math.max(1,...data.trend.map(x=>x.quantity));
      for(const item of data.trend){const day=el("div","be-day");const bar=el("div","be-bar");bar.style.height=Math.max(2,item.quantity/max*105)+"px";bar.title=fmt(item.quantity)+" bricks";bar.setAttribute("aria-label",item.date+": "+fmt(item.quantity)+" bricks");
        day.append(el("div","be-muted",fmt(item.quantity)),bar,el("div","be-muted",item.date.slice(5)));bars.append(day);}
      card.append(bars);panels.append(card);
    }
    if(data.stock.length){const card=el("div","be-card");card.append(el("h3",null,"Finished brick stock"));
      const sum=Math.max(1,...data.stock.map(x=>x.quantity));
      for(const x of data.stock){const line=el("div","be-line");line.append(el("span",null,x.grade),el("strong",null,fmt(x.quantity)));const strip=el("div","be-strip");const fill=el("span");fill.style.width=Math.max(0,x.quantity/sum*100)+"%";strip.append(fill);card.append(line,strip);}
      panels.append(card);}
    body.append(panels);
    const title=el("h3",null,"Registers & actions");body.append(title);
    const groups=el("div","be-groups");const map={};
    for(const q of data.quick){if(!map[q.group]){const box=el("div","be-card");box.append(el("h3",null,q.group));map[q.group]=box;groups.append(box);}
      const row=el("div","be-entry");const link=el("button","be-link",q.label);link.onclick=()=>q.single?frappe.set_route("Form",q.doctype):frappe.set_route("List",q.doctype);row.append(link);
      if(q.create&&!q.single){const button=el("button","be-new","New");button.setAttribute("aria-label","New "+q.label);button.onclick=()=>frappe.new_doc(q.doctype,data.season&&q.doctype.startsWith("Brick ")&&!["Brick Season","Brick Labour Contractor","Brick Worker"].includes(q.doctype)?{season:data.season}:{});row.append(button);}
      map[q.group].append(row);}
    body.append(groups);
  }
  async function load(){
    const reply=await frappe.call({method:"brick_erp.api.dashboard",args:{season:selected},freeze:true,freeze_message:"Loading BrickERP…"});
    if(reply.message){selected=reply.message.season;render(reply.message);}
  }
  page.set_primary_action("Refresh",load);
  wrapper.brick_erp_reload=load;load();
};
frappe.pages["brick-erp-dashboard"].on_page_show=function(wrapper){if(wrapper.brick_erp_reload)wrapper.brick_erp_reload();};
