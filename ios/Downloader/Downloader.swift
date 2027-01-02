import BackgroundAssets
import ExtensionFoundation
import StoreKit

/// Apple's own downloader, as it is: it fetches the recordings also while the app is closed, and keeps them up to date. What there is to fetch is decided in Store.swift.
@main struct Downloader: StoreDownloaderExtension {}
