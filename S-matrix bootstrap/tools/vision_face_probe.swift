import Foundation
import Vision

let imageURL = URL(fileURLWithPath: CommandLine.arguments[1])
let handler = VNImageRequestHandler(url: imageURL)
let request = VNDetectFaceRectanglesRequest()
try handler.perform([request])
print("faces", request.results?.count ?? 0)

if #available(macOS 12.0, *) {
    let fp = VNGenerateFaceFeaturePrintRequest()
    let fpHandler = VNImageRequestHandler(url: imageURL)
    try fpHandler.perform([fp])
    print("featureprints", fp.results?.count ?? 0)
} else {
    print("featureprints unavailable")
}
