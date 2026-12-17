// Draws the site's generated images: the QR code (SVG) and the link previews (PNG, one per language).
// Usage: swift scripts/make-images.swift <app icon 1024 PNG> <Atkinson Bold TTF> <output folder>
// Runs on macOS with no packages: CoreImage makes the QR code, AppKit draws the previews.

import AppKit
import CoreImage
import CoreText

let downloadURL = "https://itrans.site/get"
let navy = NSColor(srgbRed: 0x0A / 255, green: 0x3A / 255, blue: 0x5C / 255, alpha: 1)
let mist = NSColor(srgbRed: 0xCF / 255, green: 0xE0 / 255, blue: 0xEA / 255, alpha: 1)
let qrQuietZone = 4
let previewSize = NSSize(width: 1200, height: 630)
let previewIconSide: CGFloat = 300
let previewIconCorner: CGFloat = 0.2237
let previewMargin: CGFloat = 96
let previewGap: CGFloat = 64
let titleSize: CGFloat = 76
let subtitleSize: CGFloat = 40
let lineSpacing: CGFloat = 18
let motifAlpha: CGFloat = 0.16
let motifWidth: CGFloat = 6

let subtitles = [
    "en": "Live bus times for A Coruña",
    "es": "Autobuses de A Coruña en vivo",
    "gl": "Autobuses da Coruña en directo",
]

let arguments = CommandLine.arguments
guard arguments.count == 4 else {
    print("Usage: swift make-images.swift <icon.png> <font.ttf> <output folder>")
    exit(1)
}
let iconURL = URL(fileURLWithPath: arguments[1])
let fontURL = URL(fileURLWithPath: arguments[2])
let output = URL(fileURLWithPath: arguments[3])

// MARK: QR code

/// The QR code as SVG: one path of dark modules, with the four-module quiet zone the standard asks for.
func qrSVG(for text: String) -> String {
    let filter = CIFilter(name: "CIQRCodeGenerator")!
    filter.setValue(Data(text.utf8), forKey: "inputMessage")
    filter.setValue("M", forKey: "inputCorrectionLevel")
    let image = filter.outputImage!
    let context = CIContext()
    let cgImage = context.createCGImage(image, from: image.extent)!
    let bitmap = NSBitmapImageRep(cgImage: cgImage)
    let side = bitmap.pixelsWide
    var path = ""
    for row in 0..<side {
        var column = 0
        while column < side {
            guard isDark(bitmap, column, row) else {
                column += 1
                continue
            }
            let start = column
            while column < side, isDark(bitmap, column, row) {
                column += 1
            }
            path += "M\(start + qrQuietZone) \(row + qrQuietZone)h\(column - start)v1h-\(column - start)z"
        }
    }
    let full = side + 2 * qrQuietZone
    return """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 \(full) \(full)" shape-rendering="crispEdges" role="img" aria-label="QR code: \(text)">
    <rect width="\(full)" height="\(full)" fill="#fff"/>
    <path fill="#0A3A5C" d="\(path)"/>
    </svg>

    """
}

func isDark(_ bitmap: NSBitmapImageRep, _ x: Int, _ y: Int) -> Bool {
    (bitmap.colorAt(x: x, y: y)?.brightnessComponent ?? 1) < 0.5
}

// MARK: Link previews

func preview(subtitle: String, icon: NSImage, fontName: String) -> Data {
    let rep = NSBitmapImageRep(
        bitmapDataPlanes: nil, pixelsWide: Int(previewSize.width), pixelsHigh: Int(previewSize.height),
        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
        colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0
    )!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    navy.setFill()
    NSRect(origin: .zero, size: previewSize).fill()

    // The network motif of the app's headers: one thin line sweeping across.
    let motif = NSBezierPath()
    motif.move(to: NSPoint(x: -40, y: 120))
    motif.curve(to: NSPoint(x: 1240, y: 560), controlPoint1: NSPoint(x: 520, y: 40), controlPoint2: NSPoint(x: 760, y: 600))
    motif.lineWidth = motifWidth
    NSColor(white: 1, alpha: motifAlpha).setStroke()
    motif.stroke()

    let iconRect = NSRect(x: previewMargin, y: (previewSize.height - previewIconSide) / 2, width: previewIconSide, height: previewIconSide)
    let corner = previewIconSide * previewIconCorner
    NSGraphicsContext.saveGraphicsState()
    NSBezierPath(roundedRect: iconRect, xRadius: corner, yRadius: corner).addClip()
    icon.draw(in: iconRect)
    NSGraphicsContext.restoreGraphicsState()
    let outline = NSBezierPath(roundedRect: iconRect.insetBy(dx: 1, dy: 1), xRadius: corner, yRadius: corner)
    outline.lineWidth = 2
    NSColor(white: 1, alpha: 0.3).setStroke()
    outline.stroke()

    let textX = iconRect.maxX + previewGap
    let title = NSAttributedString(string: "iTrans-Coruña", attributes: [
        .font: NSFont(name: fontName, size: titleSize)!, .foregroundColor: NSColor.white,
    ])
    let sub = NSAttributedString(string: subtitle, attributes: [
        .font: NSFont(name: fontName, size: subtitleSize)!, .foregroundColor: mist,
    ])
    let block = title.size().height + lineSpacing + sub.size().height
    let top = (previewSize.height + block) / 2
    title.draw(at: NSPoint(x: textX, y: top - title.size().height))
    sub.draw(at: NSPoint(x: textX, y: top - block))
    NSGraphicsContext.restoreGraphicsState()
    return rep.representation(using: .png, properties: [:])!
}

// MARK: Main

try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)
try qrSVG(for: downloadURL).write(to: output.appendingPathComponent("qr-download.svg"), atomically: true, encoding: .utf8)

CTFontManagerRegisterFontURLs([fontURL] as CFArray, .process, true, nil)
let descriptors = CTFontManagerCreateFontDescriptorsFromURL(fontURL as CFURL) as? [CTFontDescriptor] ?? []
let fontName = descriptors.first.flatMap { CTFontDescriptorCopyAttribute($0, kCTFontNameAttribute) as? String } ?? "Helvetica-Bold"
let icon = NSImage(contentsOf: iconURL)!
for (language, subtitle) in subtitles {
    try preview(subtitle: subtitle, icon: icon, fontName: fontName)
        .write(to: output.appendingPathComponent("preview-\(language).png"))
}
print("QR code and previews written to \(output.path)")
