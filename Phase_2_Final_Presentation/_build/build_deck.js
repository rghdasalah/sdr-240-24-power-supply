// build_deck.js - Phase 2 final presentation. Run: NODE_PATH=<Presentation/deck_src/node_modules> node build_deck.js
const path = require("path"), fs = require("fs");
const pptxgen = require("pptxgenjs");
const { mk, FIG, ROOT, USED, COL } = require("./deck_lib");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "SDR-240-24 project team";
pres.title = "SDR-240-24-Type 240 W Power Supply - Phase 2 Final Presentation";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };
pres.defineSlideMaster({ title: "MAIN", background: { color: "FFFFFF" },
  slideNumber: { x: 12.35, y: 7.04, w: 0.6, h: 0.3, fontSize: 10, color: COL.faint, align: "right" } });
pres.defineSlideMaster({ title: "DARK", background: { color: "15202B" } });
const L = mk(pres);
require("./deck_a")(pres, L, FIG);
require("./deck_b")(pres, L, FIG);
const OUT = path.join(ROOT, "SDR240_Phase_2_Final_Presentation.pptx");
pres.writeFile({ fileName: OUT }).then(() => {
  fs.writeFileSync(path.join(__dirname, "used_figures.json"), JSON.stringify(USED, null, 1));
  console.log("slides", L.count(), "->", OUT);
});
