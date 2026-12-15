// Prints the text of a PDF, one page at a time, using macOS's built-in
// PDFKit (nothing to install). Each page starts with a line "=== PAGE n ===".
//
// Used by check_sources.py. Run by hand with:
//   swift backend/scripts/pdf_text.swift path/to/report.pdf
import Foundation
import PDFKit

guard CommandLine.arguments.count == 2 else {
    FileHandle.standardError.write("usage: swift pdf_text.swift <file.pdf>\n".data(using: .utf8)!)
    exit(2)
}
guard let document = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])) else {
    FileHandle.standardError.write("could not open PDF\n".data(using: .utf8)!)
    exit(1)
}
for index in 0..<document.pageCount {
    print("=== PAGE \(index + 1) ===")
    print(document.page(at: index)?.string ?? "")
}
