import UIKit
import AppShortcutsPlugin

// SwiftUI owns the window. Do not implement scene(_:openURLContexts:) here: it would take URL
// delivery away from App.swift's .onOpenURL. This delegate only forwards Home Screen quick
// actions (long-press on the app icon) to the App Shortcuts plugin.
class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let item = connectionOptions.shortcutItem else { return }
        // Cold start: the bridge and the plugin load after this call, so post a little later.
        // The plugin keeps the event until the web app adds its listener.
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {
            SceneDelegate.post(item)
        }
    }

    func windowScene(_ windowScene: UIWindowScene, performActionFor shortcutItem: UIApplicationShortcutItem, completionHandler: @escaping (Bool) -> Void) {
        SceneDelegate.post(shortcutItem)
        completionHandler(true)
    }

    private static func post(_ item: UIApplicationShortcutItem) {
        NotificationCenter.default.post(
            name: NSNotification.Name(AppShortcutsPlugin.notificationName),
            object: nil,
            userInfo: [AppShortcutsPlugin.userInfoShortcutItemKey: item]
        )
    }
}
