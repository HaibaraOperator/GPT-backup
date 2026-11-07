import AVFoundation
import Foundation

func fail(_ message: String) -> Never {
    fputs(message + "\n", stderr)
    exit(1)
}

func seconds(_ value: Double) -> CMTime {
    CMTime(seconds: value, preferredTimescale: 600)
}

if CommandLine.arguments.count < 7 {
    fail("Usage: mux_audio video.mp4 output.mp4 audio1.mp3 audio2.mp3 audio3.mp3 audio4.mp3")
}

let videoURL = URL(fileURLWithPath: CommandLine.arguments[1])
let outputURL = URL(fileURLWithPath: CommandLine.arguments[2])
let audioURLs = CommandLine.arguments.dropFirst(3).map { URL(fileURLWithPath: $0) }
try? FileManager.default.removeItem(at: outputURL)

let composition = AVMutableComposition()
let videoAsset = AVURLAsset(url: videoURL)
let videoDuration = videoAsset.duration

guard let sourceVideoTrack = videoAsset.tracks(withMediaType: .video).first else {
    fail("No video track in \(videoURL.path)")
}
guard let videoTrack = composition.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) else {
    fail("Could not create composition video track.")
}
try videoTrack.insertTimeRange(CMTimeRange(start: .zero, duration: videoDuration), of: sourceVideoTrack, at: .zero)
videoTrack.preferredTransform = sourceVideoTrack.preferredTransform

guard let audioTrack = composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid) else {
    fail("Could not create composition audio track.")
}

let videoSeconds = CMTimeGetSeconds(videoDuration)
let segmentSeconds = videoSeconds / Double(audioURLs.count)
let fadeSeconds = 2.0
let audioMixParameters = AVMutableAudioMixInputParameters(track: audioTrack)

for (index, audioURL) in audioURLs.enumerated() {
    let asset = AVURLAsset(url: audioURL)
    guard let sourceAudioTrack = asset.tracks(withMediaType: .audio).first else {
        fail("No audio track in \(audioURL.path)")
    }

    let assetSeconds = CMTimeGetSeconds(asset.duration)
    let segmentStart = Double(index) * segmentSeconds
    var written = 0.0

    while written < segmentSeconds - 0.05 {
        let remaining = segmentSeconds - written
        let sourceStart: Double
        if index == 0 {
            sourceStart = written == 0 ? 0 : min(assetSeconds * 0.15, max(0, assetSeconds - 1))
        } else {
            let chorusGuess = assetSeconds * 0.42
            sourceStart = min(max(0, chorusGuess), max(0, assetSeconds - min(assetSeconds, remaining)))
        }
        let available = max(0.1, assetSeconds - sourceStart)
        let take = min(remaining, available)
        let at = seconds(segmentStart + written)
        let range = CMTimeRange(start: seconds(sourceStart), duration: seconds(take))
        try audioTrack.insertTimeRange(range, of: sourceAudioTrack, at: at)
        written += take
    }

    let targetStart = seconds(segmentStart)
    let targetEnd = seconds(min(videoSeconds, segmentStart + segmentSeconds))
    if index > 0 {
        audioMixParameters.setVolumeRamp(
            fromStartVolume: 0.0,
            toEndVolume: 1.0,
            timeRange: CMTimeRange(start: targetStart, duration: seconds(fadeSeconds))
        )
    }
    if index < audioURLs.count - 1 {
        audioMixParameters.setVolumeRamp(
            fromStartVolume: 1.0,
            toEndVolume: 0.0,
            timeRange: CMTimeRange(start: targetEnd - seconds(fadeSeconds), duration: seconds(fadeSeconds))
        )
    }
    print("Audio segment \(index + 1): \(audioURL.lastPathComponent)")
}

let audioMix = AVMutableAudioMix()
audioMix.inputParameters = [audioMixParameters]

guard let exporter = AVAssetExportSession(asset: composition, presetName: AVAssetExportPresetHighestQuality) else {
    fail("Could not create exporter.")
}
exporter.outputURL = outputURL
exporter.outputFileType = .mp4
exporter.audioMix = audioMix
exporter.shouldOptimizeForNetworkUse = true
exporter.timeRange = CMTimeRange(start: .zero, duration: videoDuration)

let semaphore = DispatchSemaphore(value: 0)
exporter.exportAsynchronously {
    semaphore.signal()
}
semaphore.wait()

if exporter.status != .completed {
    fail("Export failed: \(exporter.error?.localizedDescription ?? "unknown error")")
}

print("Wrote \(outputURL.path)")
