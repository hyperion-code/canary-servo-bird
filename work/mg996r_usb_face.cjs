// Node 24, replicad 1.2.2 and replicad-opencascadejs 1.2.1. Dimensions in mm.
// The installed sleeve STEP is the reference for the flange and corner posts.
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
const cad = require("replicad");
const init = require("replicad-opencascadejs");

const name = "Canary-91-USB-Face";
const out = path.resolve(__dirname, "../outputs/concepts");
const tmp = path.join(os.tmpdir(), "canary-usb-face");
const face = Math.sqrt(45.5 ** 2 - 8 ** 2);
const depth = 18, skin = 0.40, gap = 0.13, wall = 0.14;
const radius = 3; // Provisional ends of the measured 11 x 6 adapter.
const opening = [9.0, 3.4]; // Check against the actual socket and cable before bonding.

// Local Y increases from the exterior flat toward the board. Z points away
// from the rear cover. The USB2 housing and insert share the same STEP datum.
async function local(base, dz = 0) {
    const file = await fs.readFile(path.join(out, base + ".step"));
    return (await cad.importSTEP(new Blob([file]))).translate([0, face, 53.82 + dz]);
}

function rounded(w, h, r, y0, y1) {
    return cad.drawRoundedRectangle(w, h, r).sketchOnPlane("XZ", [0, y0, 0]).extrude(y0 - y1);
}

const oval = (w, h, start, end) => rounded(w, h, h/2, start, end);
const adapter = (start, end) => rounded(11, 6, radius, start, end);
const nose = (start, end) => rounded(11+2*(gap+wall), 6+2*(gap+wall), .35, start, end);

function build(sleeve) {
    // Overlap all four pegs into the relieved lower shoulder. Recut the bore
    // to its existing size, stopping one face thickness short of the outside.
    return sleeve.fuse(nose(0, 4.6))
        .cut(oval(...opening, -1, 1))
        .cut(rounded(11+2*gap, 6+2*gap, radius+gap, skin, 5));
}

function valid(oc, obj) {
    const check = new oc.BRepCheck_Analyzer(obj.wrapped, true, false, false);
    assert(check.IsValid(obj.wrapped));
    check.delete();
    assert.equal([...cad.iterTopo(obj.wrapped, "solid")].length, 1);
}

function clear(label, a, b, minimum, touch = false) {
    const overlap = cad.measureVolume(a.intersect(b));
    const distance = cad.measureDistanceBetween(a, b);
    console.log(label, distance.toFixed(4), "mm,", overlap.toFixed(6), "mm^3");
    assert(Math.abs(overlap) < 1e-5 && distance >= minimum - 1e-5, label);
    if (touch) assert(distance < 1e-5, label);
}

function validate(part, old, shell, cover) {
    const box = cad.makeBox;
    assert(Math.abs(cad.measureVolume(old.cut(part))) < 1e-5);
    clear("housing seat", part, shell, 0, true);
    clear("rear cover", part, cover, .13);
    clear("slide through port", nose(0, 10.1), shell, .10);
    // As for the open sleeve, drop through the back 5.5 mm inboard first.
    clear("rear entry", box([-7.2,5.5,-18],[7.2,23.5,4.8]), shell, .5);
    clear("flange entry", box([-14,7.09,-18],[14,21.1,8.8]), shell, .5);
    // The left end of this swept volume sits on the new internal stop.
    clear("adapter from inside", part, adapter(skin, 42), 0, true);
    clear("adapter along bore", part, adapter(skin+.2, 42), gap);
    clear("adapter to shell", shell, adapter(skin, 42), .40);
    clear("board end", part, box([-15,24+skin,-5],[15,25+skin,12]), 6+skin);
    // Use the previous socket illustration's throat as a provisional gauge.
    clear("plug through face", part, oval(8.65, 3.05, -8, 6), .175);
    const plug = box([-6.5,-14,-3.25],[6.5,0,3.25]);
    clear("plug shoulder", part, plug, 0, true);
    clear("plug to shell", shell, plug, 0, true);
    const stop = part.intersect(box([-1,-1,2.1],[1,1,2.8]));
    assert(Math.abs(cad.measureVolume(stop) - 2*.7*skin) < 1e-6);
    for (const strip of [box([-1,.5,2.95],[1,1.5,3.5]), box([-1,.5,-3.5],[1,1.5,-2.95])]) {
        assert(Math.abs(cad.measureVolume(part.intersect(strip)) - 2*wall) < 1e-5);
    }
}

async function stl(obj, file) {
    const blob = obj.blobSTL({binary:true, tolerance:.003, angularTolerance:.04});
    await fs.writeFile(file, Buffer.from(await blob.arrayBuffer()));
}

async function illustration(part, old, shell, cover) {
    // Socket details are schematic and do not appear in the part exports.
    await fs.mkdir(tmp, {recursive:true});
    const body = adapter(0,24).cut(oval(9.2,3.6,-.2,6));
    const liner = oval(9.1,3.5,.06,6).cut(oval(8.65,3.05,-.2,7));
    const tongue = rounded(6.7,.65,.25,.68,6.1);
    for (const [key, obj] of Object.entries({part,old,shell,cover,body,liner,tongue})) {
        await stl(obj, path.join(tmp, key+".stl"));
    }
}

async function main() {
    const oc = await init();
    cad.setOC(oc);
    const old = await local("Canary-91-USB-Sleeve");
    const part = build(old);
    valid(oc, part);
    const shell = await local("Canary-91-USB2");
    const cover = await local("Canary-91-Cover", -59.7);
    const step = part.clone().translate([0,-face,-53.82]).blobSTEP();
    await fs.writeFile(path.join(out, name+".step"), Buffer.from(await step.arrayBuffer()));
    const readback = await local(name);
    valid(oc, readback);
    assert(Math.abs(cad.measureVolume(part) - cad.measureVolume(readback)) < .001);
    validate(readback, old, shell, cover);
    console.log("One STEP solid,", cad.measureVolume(part).toFixed(4), "mm^3");
    const bed = part.clone().rotate(-90,[0,0,0],[1,0,0]).translate([0,0,depth]);
    await stl(bed, path.join(out, name+".stl"));
    await illustration(part, old, shell, cover);
}

main().catch(error => { console.error(error); process.exitCode = 1; });
