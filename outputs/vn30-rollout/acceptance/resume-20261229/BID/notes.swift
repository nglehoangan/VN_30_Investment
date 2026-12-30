import PDFKit
let d=PDFDocument(url:URL(fileURLWithPath:CommandLine.arguments[1]))!
for i in [42,53,56,58] {
let im=d.page(at:i-1)!.thumbnail(of:NSSize(width:840,height:1120),for:.mediaBox)
try NSBitmapImageRep(data:im.tiffRepresentation!)!.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:CommandLine.arguments[2]+"/p\(i).png"))
}
