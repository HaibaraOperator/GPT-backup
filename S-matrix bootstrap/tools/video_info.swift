import AVFoundation
import Foundation

let url = URL(fileURLWithPath: CommandLine.arguments[1])
let asset = AVURLAsset(url: url)
let duration = CMTimeGetSeconds(asset.duration)
let tracks = asset.tracks(withMediaType: .video)
if let track = tracks.first {
    let size = track.naturalSize.applying(track.preferredTransform)
    print("duration=\(duration)")
    print("width=\(abs(Int(size.width)))")
    print("height=\(abs(Int(size.height)))")
    print("videoTracks=\(tracks.count)")
} else {
    print("videoTracks=0")
}
print("audioTracks=\(asset.tracks(withMediaType: .audio).count)")
