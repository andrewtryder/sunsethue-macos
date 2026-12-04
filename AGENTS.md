# Repository instructions

SunsetHue is a macOS 15+ Swift 6 app and WidgetKit extension. Shared business logic lives in the local `SunsetHueCore` Swift package (`Sources` and `Tests`); `SharedUI` is compiled into both app and widget. Preserve strict concurrency, app/widget integration, privacy and Keychain behavior. Never commit credentials, build output, or local configuration.

`project.yml` is the XcodeGen source of truth. Do not hand-edit `SunsetHue.xcodeproj`; regenerate it with `xcodegen generate` when project configuration changes and include the generated diff. Keep app and widget buildable and preserve unsigned universal release builds.

- Fast staged checks: `./scripts/quality.sh --staged`. Format/lint all Swift: `swiftformat --lint .` and `swiftlint lint --strict --quiet`.
- Targeted tests: `swift test --filter <test>`; full suite: `swift test`.
- App and embedded widget: `xcodebuild -project SunsetHue.xcodeproj -scheme SunsetHue -configuration Debug -destination 'platform=macOS' CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO build`. Widget scheme: replace the scheme with `SunsetHueWidget`.
- Full local quality gate: `./scripts/quality.sh --full`, then generate and verify the project and run the unsigned app build above. CI additionally checks metadata, secrets, and the bundle.
- Release metadata: `python3 scripts/verify_release_metadata.py`; release readiness and packaging: see `RELEASE_READINESS.md` and `scripts/release-local.sh`. Do not create releases or publish without authorization.

Use focused tests during iteration and the full relevant checks before submission. Avoid redundant builds and unrelated changes. Follow Conventional Commits and Release Please; synchronize version declarations through the existing release configuration, not ad hoc edits to generated project files. Keep SwiftFormat and SwiftLint rules intact.
