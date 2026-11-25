// Small PDF inspection tool using macOS PDFKit (no extra software needed).
// Compiled and used by check_volume1_pdf.py.
//
//   pdftool info    <pdf>                      -> page count and page size
//   pdftool text    <pdf> <out.json>           -> JSON list of page texts
//   pdftool outline <pdf>                      -> one line per bookmark: depth<TAB>page<TAB>title
//   pdftool render  <pdf> <page> <out.png> [scale]   (page is 1-based)
//   pdftool links   <pdf>                      -> per page: number of link annotations, internal links without a target

import Foundation
import PDFKit
import AppKit

func fail(_ msg: String) -> Never { FileHandle.standardError.write((msg + "\n").data(using: .utf8)!); exit(1) }

let args = CommandLine.arguments
if args.count < 3 { fail("usage: pdftool info|text|outline|render|links <pdf> ...") }
guard let doc = PDFDocument(url: URL(fileURLWithPath: args[2])) else { fail("cannot open \(args[2])") }

switch args[1] {
case "info":
    let b = doc.page(at: 0)!.bounds(for: .mediaBox)
    print("pages\t\(doc.pageCount)\nwidth_pt\t\(b.width)\nheight_pt\t\(b.height)")
case "text":
    var pages: [String] = []
    for i in 0..<doc.pageCount { pages.append(doc.page(at: i)?.string ?? "") }
    let data = try! JSONSerialization.data(withJSONObject: pages, options: [])
    try! data.write(to: URL(fileURLWithPath: args[3]))
case "outline":
    func walk(_ node: PDFOutline, _ depth: Int) {
        for i in 0..<node.numberOfChildren {
            let c = node.child(at: i)!
            var pageNo = -1
            if let d = c.destination, let p = d.page { pageNo = doc.index(for: p) + 1 }
            print("\(depth)\t\(pageNo)\t\(c.label ?? "")")
            walk(c, depth + 1)
        }
    }
    if let root = doc.outlineRoot { walk(root, 0) }
case "render":
    let n = Int(args[3])! - 1
    let scale = args.count > 5 ? Double(args[5])! : 1.5
    guard let page = doc.page(at: n) else { fail("no page \(n + 1)") }
    let b = page.bounds(for: .mediaBox)
    let w = Int(b.width * scale), h = Int(b.height * scale)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8,
                               samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                               bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    let ctx = NSGraphicsContext(bitmapImageRep: rep)!
    NSGraphicsContext.current = ctx
    ctx.cgContext.setFillColor(NSColor.white.cgColor)
    ctx.cgContext.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.cgContext.scaleBy(x: CGFloat(scale), y: CGFloat(scale))
    page.draw(with: .mediaBox, to: ctx.cgContext)
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[4]))
case "links":
    for i in 0..<doc.pageCount {
        let page = doc.page(at: i)!
        var n = 0, dangling = 0
        for a in page.annotations where a.type == "Link" {
            n += 1
            if a.url == nil && a.destination == nil && a.action == nil { dangling += 1 }
        }
        if n > 0 { print("\(i + 1)\t\(n)\t\(dangling)") }
    }
case "extents":
    // per page: minX, maxX, minY, maxY over all text lines (PDF points, origin bottom-left)
    for i in 0..<doc.pageCount {
        let page = doc.page(at: i)!
        guard let sel = page.selection(for: page.bounds(for: .mediaBox)) else { continue }
        var minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9
        var widest = ""
        for line in sel.selectionsByLine() {
            let r = line.bounds(for: page)
            if r.width <= 0 { continue }
            if Double(r.maxX) > maxX { maxX = Double(r.maxX); widest = line.string ?? "" }
            minX = min(minX, Double(r.minX)); minY = min(minY, Double(r.minY)); maxY = max(maxY, Double(r.maxY))
        }
        let w = widest.replacingOccurrences(of: "\t", with: " ").replacingOccurrences(of: "\n", with: " ")
        print("\(i + 1)\t\(minX)\t\(maxX)\t\(minY)\t\(maxY)\t\(w.prefix(80))")
    }
default:
    fail("unknown command \(args[1])")
}
