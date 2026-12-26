// facets <out.json> ids…: the cut of each jewel picture, so that a page can light it itself
import ArrowKit
import Foundation
import GemKit
func r(_ v: Double, _ k: Double = 100) -> Double { (v * k).rounded() / k }
var all: [String: Any] = [:]
for id in CommandLine.arguments.dropFirst(2) {
    guard let b = ArrowBoard.shelf.picture(id) else { print("no picture", id); continue }
    let w = b.whole
    func pt(_ p: CGPoint) -> [Double] { [r(p.x - w.midX), r(p.y - w.midY)] }
    let jewels: [[String: Any]] = b.areas.map { a in
        let c = b.pal[a.c].jewel, cut = Cut(a.r, holes: a.h)
        var j: [String: Any] = ["c": [Int(c.r), Int(c.g), Int(c.b)], "o": ([a.r] + a.h).map { $0.points.flatMap(pt) }]
        if a.s != 1 { j["m"] = pt(cut.heart); j["d"] = r(cut.depth)
            j["f"] = cut.facets.map { pt($0.p) + pt($0.q) + [r($0.normal, 1000), r($0.jitter)] } }
        return j
    }
    all[id] = ["t": b.title, "w": r(w.width), "h": r(w.height), "j": jewels, "l": b.wires.map { $0.line.flatMap(pt) }, "b": b.beads.map { pt($0.at) }]
}
try JSONSerialization.data(withJSONObject: all, options: [.sortedKeys, .withoutEscapingSlashes]).write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
