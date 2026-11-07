import AVFoundation
import AppKit
import Foundation

struct Slide: Decodable {
    let image: String
    let source: String
    let title: String
    let kind: String
}

struct Manifest: Decodable {
    let width: Int
    let height: Int
    let fps: Int
    let seconds_per_slide: Double
    let slides: [Slide]
}

func fail(_ message: String) -> Never {
    fputs(message + "\n", stderr)
    exit(1)
}

func pixelBuffer(from imagePath: String, adaptor: AVAssetWriterInputPixelBufferAdaptor, width: Int, height: Int) -> CVPixelBuffer {
    guard let pool = adaptor.pixelBufferPool else {
        fail("Pixel buffer pool is unavailable.")
    }
    var maybeBuffer: CVPixelBuffer?
    CVPixelBufferPoolCreatePixelBuffer(nil, pool, &maybeBuffer)
    guard let buffer = maybeBuffer else {
        fail("Could not create pixel buffer.")
    }
    CVPixelBufferLockBaseAddress(buffer, [])
    defer { CVPixelBufferUnlockBaseAddress(buffer, []) }

    guard let context = CGContext(
        data: CVPixelBufferGetBaseAddress(buffer),
        width: width,
        height: height,
        bitsPerComponent: 8,
        bytesPerRow: CVPixelBufferGetBytesPerRow(buffer),
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue
    ) else {
        fail("Could not create drawing context.")
    }

    context.setFillColor(NSColor.black.cgColor)
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))

    guard
        let nsImage = NSImage(contentsOfFile: imagePath),
        let cgImage = nsImage.cgImage(forProposedRect: nil, context: nil, hints: nil)
    else {
        fail("Could not read slide image: \(imagePath)")
    }
    context.draw(cgImage, in: CGRect(x: 0, y: 0, width: width, height: height))
    return buffer
}

if CommandLine.arguments.count != 3 {
    fail("Usage: swift encode_slides.swift manifest.json output.mp4")
}

let manifestURL = URL(fileURLWithPath: CommandLine.arguments[1])
let outputURL = URL(fileURLWithPath: CommandLine.arguments[2])

let data = try Data(contentsOf: manifestURL)
let manifest = try JSONDecoder().decode(Manifest.self, from: data)
try? FileManager.default.removeItem(at: outputURL)

let writer = try AVAssetWriter(outputURL: outputURL, fileType: .mp4)
let settings: [String: Any] = [
    AVVideoCodecKey: AVVideoCodecType.h264,
    AVVideoWidthKey: manifest.width,
    AVVideoHeightKey: manifest.height,
    AVVideoCompressionPropertiesKey: [
        AVVideoAverageBitRateKey: 7_500_000,
        AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel
    ]
]
let input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
input.expectsMediaDataInRealTime = false

let attributes: [String: Any] = [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String: manifest.width,
    kCVPixelBufferHeightKey as String: manifest.height
]
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: attributes)

guard writer.canAdd(input) else {
    fail("Cannot add video input.")
}
writer.add(input)
guard writer.startWriting() else {
    fail("Could not start writing: \(writer.error?.localizedDescription ?? "unknown error")")
}
writer.startSession(atSourceTime: .zero)

let fps = manifest.fps
let framesPerSlide = max(1, Int((manifest.seconds_per_slide * Double(fps)).rounded()))
var frameIndex: Int64 = 0

for (slideIndex, slide) in manifest.slides.enumerated() {
    while !input.isReadyForMoreMediaData {
        Thread.sleep(forTimeInterval: 0.01)
    }
    let buffer = pixelBuffer(from: slide.image, adaptor: adaptor, width: manifest.width, height: manifest.height)
    for _ in 0..<framesPerSlide {
        while !input.isReadyForMoreMediaData {
            Thread.sleep(forTimeInterval: 0.01)
        }
        let time = CMTime(value: frameIndex, timescale: CMTimeScale(fps))
        if !adaptor.append(buffer, withPresentationTime: time) {
            fail("Could not append frame: \(writer.error?.localizedDescription ?? "unknown error")")
        }
        frameIndex += 1
    }
    if (slideIndex + 1) % 20 == 0 || slideIndex + 1 == manifest.slides.count {
        print("Encoded \(slideIndex + 1)/\(manifest.slides.count) slides")
    }
}

input.markAsFinished()
let group = DispatchGroup()
group.enter()
writer.finishWriting {
    group.leave()
}
group.wait()

if writer.status != .completed {
    fail("Writer failed: \(writer.error?.localizedDescription ?? "unknown error")")
}
print("Wrote \(outputURL.path)")
