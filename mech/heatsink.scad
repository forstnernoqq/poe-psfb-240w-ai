// 48V_Supply2 heatsink (natural convection, 60 C ambient): aluminium base plate + vertical fins.
// The PCB (114 x 80 x 1.6 mm, all parts on top) sits on a 1.0 mm insulating gap pad (>= 3 W/mK, >= 4 kV,
// e.g. Bergquist GP3000S30 / t-Global TG-A3000) on the flat top face of this heatsink.
// Board origin = board top-left corner (KiCad board coordinates minus 100/100), y down in KiCad -> y up here (mirrored),
// i.e. this model is the heatsink seen from the top with the PCB lying on it (PCB bottom face down).
//
// Mounting: 4 x M3 NPTH holes in the PCB (copper keep-out r = 4 mm, the screws float electrically). M3 tapped
// holes in the base, nylon shoulder washers under the screw heads, torque <= 0.4 Nm (FR4 + gap pad).
// Machined from 6061-T6 (or cut from an extrusion with 2.5 mm fins), black anodised (emissivity ~0.85).
// Mount the assembly with the fins VERTICAL (board vertical, air rises along the fins).
//
// Render: openscad -o heatsink.stl heatsink.scad      (set part = "pad" for the gap-pad cutting outline)

part = "heatsink";      // "heatsink" | "pad" | "assembly"

// ---------------------------------------------------------------- board data (from pcb/gen/placement.py)
board_w = 114.0;
board_h = 80.0;
holes = [[3.8, 76.2], [110.4, 47.8], [42.0, 3.8], [66.0, 3.8]];       // M3 NPTH, board coordinates
// THT connector pins that protrude below the PCB (pin positions in board coordinates, keep-out radius)
tht = [
    [13.0, 5.8, 3.2], [13.0, 13.0, 3.2],          // J1 XT60PW-M pins (+ / -)
    [7.0, 2.65, 1.6], [7.0, 16.15, 1.6],          // J1 mounting pegs (body overhangs the left edge)
    [103.2, 57.0, 2.8], [103.2, 62.0, 2.8],        // J2 XT30PW-F pins (SGND / VOUT)
    [108.2, 54.0, 1.6], [108.2, 65.0, 1.6]         // J2 mounting pegs
];

// ---------------------------------------------------------------- heatsink parameters
base_t   = 5.0;     // base plate thickness (spreads the FET / T1 heat)
fin_h    = 28.0;    // fin height below the base
fin_t    = 2.0;     // fin thickness
fin_pitch = 7.5;    // fin pitch (5.5 mm gap: near-optimal for 80 mm long fins in still air)
pocket_d = 2.6;     // depth of the clearance pockets under THT pins
pocket_extra = 1.0; // extra pocket radius: >= 2 mm air from pin solder to aluminium
pad_t    = 1.0;     // gap pad thickness (uncompressed)
edge     = 0.0;     // heatsink outline = board outline (rounded corners r = 2)
corner_r = 2.0;

n_fins = floor((board_w - fin_t) / fin_pitch) + 1;
fin_x0 = (board_w - ((n_fins - 1) * fin_pitch + fin_t)) / 2;

function by(y) = board_h - y;      // board y (down) -> model y (up)

module rounded_rect(w, h, r, t) {
    hull() for (x = [r, w - r], y = [r, h - r]) translate([x, y, 0]) cylinder(r = r, h = t, $fn = 40);
}

module heatsink() {
    difference() {
        union() {
            // base (top face at z = 0, fins below)
            translate([0, 0, -base_t]) rounded_rect(board_w, board_h, corner_r, base_t);
            // vertical fins along y (air flows along the 80 mm board height when the board stands vertical)
            for (i = [0 : n_fins - 1])
                translate([fin_x0 + i * fin_pitch, 0, -base_t - fin_h]) cube([fin_t, board_h, fin_h]);
        }
        // M3 tapped holes (tap drill 2.5 mm, 8 mm deep)
        for (h = holes) translate([h[0], by(h[1]), -8]) cylinder(d = 2.5, h = 8.1, $fn = 24);
        // pockets under THT pins / pegs (no contact, no hipot path through the pad hole)
        for (p = tht) translate([p[0], by(p[1]), -pocket_d]) cylinder(r = p[2] + pocket_extra, h = pocket_d + 0.1, $fn = 32);
    }
}

module gap_pad() {
    // gap pad outline: whole board minus screw holes (5 mm clearance) and THT pin pockets
    difference() {
        rounded_rect(board_w - 1.0, board_h - 1.0, corner_r, pad_t);
        for (h = holes) translate([h[0] - 0.5, by(h[1]) - 0.5, -0.1]) cylinder(d = 7.0, h = pad_t + 0.2, $fn = 32);
        for (p = tht) translate([p[0] - 0.5, by(p[1]) - 0.5, -0.1]) cylinder(r = p[2] + 0.5, h = pad_t + 0.2, $fn = 32);
    }
}

module pcb_ghost() {
    color("green", 0.5) translate([0, 0, pad_t * 0.8]) difference() {
        rounded_rect(board_w, board_h, corner_r, 1.6);
        for (h = holes) translate([h[0], by(h[1]), -0.1]) cylinder(d = 3.2, h = 2, $fn = 24);
    }
}

if (part == "heatsink") heatsink();
else if (part == "pad") gap_pad();
else {
    color("silver") heatsink();
    color("DimGray") translate([0.5, 0.5, 0]) gap_pad();
    pcb_ghost();
}
