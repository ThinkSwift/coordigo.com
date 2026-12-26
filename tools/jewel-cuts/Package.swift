// swift-tools-version: 6.0
// Only for tools/jewel-cuts.py: reads the jewel pictures of Arrow Puzzle's package beside this repo, changes nothing there.
import PackageDescription
let package = Package(name: "jewel-cuts", platforms: [.macOS(.v15)],
    dependencies: [.package(path: "../../../WatchApps/ArrowPuzzle/Packages/Gem")],
    targets: [.executableTarget(name: "facets", dependencies: [.product(name: "ArrowKit", package: "Gem")])])
