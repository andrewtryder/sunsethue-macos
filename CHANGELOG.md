# Changelog

## [1.6.1](https://github.com/andrewtryder/sunsethue-macos/compare/v1.6.0...v1.6.1) (2026-12-04)


### Performance Improvements

* **ci:** avoid unnecessary CodeQL scans ([#30](https://github.com/andrewtryder/sunsethue-macos/issues/30)) ([973fa07](https://github.com/andrewtryder/sunsethue-macos/commit/973fa0789cc342a6f4293c53c27d42fa92f223d8))
* **ci:** select arm64 for hosted builds ([#28](https://github.com/andrewtryder/sunsethue-macos/issues/28)) ([4df1814](https://github.com/andrewtryder/sunsethue-macos/commit/4df181455550c575482c1fa91833251d3ae616d5))

## [1.6.0](https://github.com/andrewtryder/sunsethue-macos/compare/v1.5.0...v1.6.0) (2026-11-20)


### Features

* use Sunsethue model run metadata to avoid redundant forecast requests ([b67f813](https://github.com/andrewtryder/sunsethue-macos/commit/b67f8130841e7c15868e6818c6ce755a6b702a05))


### Performance Improvements

* **ci:** skip redundant macOS builds on release chores and add path filters ([5179059](https://github.com/andrewtryder/sunsethue-macos/commit/517905915384651fe0b98b92b5da3059827d19ec))

## [1.5.0](https://github.com/andrewtryder/sunsethue-macos/compare/v1.4.3...v1.5.0) (2026-11-18)


### Features

* migrate to Swift 6 and add quality-based menu bar colors ([#23](https://github.com/andrewtryder/sunsethue-macos/issues/23)) ([c7a8b41](https://github.com/andrewtryder/sunsethue-macos/commit/c7a8b41bb72cd7964afa682c7d2da03b5d9ae5f2))

## [1.4.3](https://github.com/andrewtryder/sunsethue-macos/compare/v1.4.2...v1.4.3) (2026-11-16)


### Bug Fixes

* unify menu bar button bar and prevent main window dismissal ([#21](https://github.com/andrewtryder/sunsethue-macos/issues/21)) ([098a930](https://github.com/andrewtryder/sunsethue-macos/commit/098a930305f1865e7d086ece11038a549e0eb2cd))

## [1.4.2](https://github.com/andrewtryder/sunsethue-macos/compare/v1.4.1...v1.4.2) (2026-11-16)


### Bug Fixes

* fix menu bar popup quitting the app and add quality gates ([#19](https://github.com/andrewtryder/sunsethue-macos/issues/19)) ([c912520](https://github.com/andrewtryder/sunsethue-macos/commit/c912520f8d32a1cc637924b68634c662de92c17d))

## [1.4.1](https://github.com/andrewtryder/sunsethue-macos/compare/v1.4.0...v1.4.1) (2026-11-13)


### Bug Fixes

* update CI dependencies, Node runtime, and build number ([#17](https://github.com/andrewtryder/sunsethue-macos/issues/17)) ([458b969](https://github.com/andrewtryder/sunsethue-macos/commit/458b96943b51cd006ca44bffc85cbcc8d2a9f54e))

## [1.4.0](https://github.com/andrewtryder/sunsethue-macos/compare/v1.3.2...v1.4.0) (2026-11-12)


### Features

* add generation-aware cache cleanup on location identity edits ([#15](https://github.com/andrewtryder/sunsethue-macos/issues/15)) ([710574c](https://github.com/andrewtryder/sunsethue-macos/commit/710574c37c2492e789cfa2fb3ada34e78b4c9106))

## [1.3.2](https://github.com/andrewtryder/sunsethue-macos/compare/v1.3.1...v1.3.2) (2026-11-12)


### Bug Fixes

* close persistence deletion race and add repo hygiene ([#9](https://github.com/andrewtryder/sunsethue-macos/issues/9)) ([efd3673](https://github.com/andrewtryder/sunsethue-macos/commit/efd36739f139353349382cbbbf09516a6097fb29))

## [1.3.1](https://github.com/andrewtryder/sunsethue-macos/compare/v1.3.0...v1.3.1) (2026-11-12)


### Bug Fixes

* maintenance, reliability, and usability improvements ([#7](https://github.com/andrewtryder/sunsethue-macos/issues/7)) ([35767d1](https://github.com/andrewtryder/sunsethue-macos/commit/35767d12abbf6d78165191d7f176ee8e4d26f549))

## [1.3.0](https://github.com/andrewtryder/sunsethue-macos/compare/v1.2.0...v1.3.0) (2026-08-21)


### Features

* add local notifications and unify app UI ([9e342eb](https://github.com/andrewtryder/sunsethue-macos/commit/9e342eb0e2c5cf5349d0200776de4a7b835640c0))
* add local notifications and unify app UI ([ff16fb1](https://github.com/andrewtryder/sunsethue-macos/commit/ff16fb16684ccc0d34bf73ad6fbf71c201b3feb2))
* add place search and polish location sidebar UX ([3161f5d](https://github.com/andrewtryder/sunsethue-macos/commit/3161f5dae1e9bb22fa34a6f424541e4b78d31795))
* app-owned refresh and read-only widget ([7123f47](https://github.com/andrewtryder/sunsethue-macos/commit/7123f478ddc4b3de55e1e7bebd7c831577ff9f6c))
* **diagnostics:** add refresh activity recorder, background status, and storage observability ([bbe13d2](https://github.com/andrewtryder/sunsethue-macos/commit/bbe13d2e541d96174c90f17a381aff3d8979e0d9))
* **forecast:** add multi-day forecast sections, opportunity highlights, and DST-safe relative day formatting ([a083120](https://github.com/andrewtryder/sunsethue-macos/commit/a0831200c596acf8d66f584eeb3e6c10eae2ba1b))
* initial SunsetHue macOS app with unsigned DMG releases ([baf6b49](https://github.com/andrewtryder/sunsethue-macos/commit/baf6b49cd605ef8bb59c55b25bbb553f7afa77e8))
* **locations:** add location reordering, menu bar context actions, and per-location notification rules ([6bbc6c2](https://github.com/andrewtryder/sunsethue-macos/commit/6bbc6c25d6d3c4c52a39850b218e6d369758987f))
* make app own API key and refresh; widget read-only ([9178ab3](https://github.com/andrewtryder/sunsethue-macos/commit/9178ab39a223b8655aff1a484e54bac433f2f362))
* redesign widgets with Next Events and polish app UX ([df0c10f](https://github.com/andrewtryder/sunsethue-macos/commit/df0c10f921c9d5af3eaa84218069756fb33cff8e))
* redesign widgets with Next Events and polish app UX ([9314818](https://github.com/andrewtryder/sunsethue-macos/commit/9314818d651e65699d6e93e85249f379c1e0986d))
* refine menu bar popover presentation and refresh coordinator race handling ([f897ff7](https://github.com/andrewtryder/sunsethue-macos/commit/f897ff73be81d11f15b69ceea9f32e8f95516fb8))
* stabilize main branch, add background forecast refresh, and ensure authoritative cache persistence ([5fbde33](https://github.com/andrewtryder/sunsethue-macos/commit/5fbde3326cd14cd04ea6d3935467033737c586f8))


### Bug Fixes

* **ci:** pass SwiftPM --sanitize flags instead of -Xlinker ([e1995d3](https://github.com/andrewtryder/sunsethue-macos/commit/e1995d365fe271c29fcff110bcfc9689a257f879))
* **diagnostics:** accurately resolve launch-at-login status in diagnostics ([732acf2](https://github.com/andrewtryder/sunsethue-macos/commit/732acf2e4b54edc983ebc17a82bed59b802faeff))
* disambiguate settings status foregroundStyle colors ([9fd0628](https://github.com/andrewtryder/sunsethue-macos/commit/9fd06283e702e1246972603913ebfef5a148d35b))
* eliminate legacy App Group probing to prevent macOS privacy prompts ([b14d310](https://github.com/andrewtryder/sunsethue-macos/commit/b14d3102a90bb229f9725893e6795f5556b2cc59))
* fetch minimum 2-day operational forecast horizon to prevent post-sunset rollover gaps ([7be76ef](https://github.com/andrewtryder/sunsethue-macos/commit/7be76efb30819fabdd04272c7a047eb1815797e4))
* harden per-location notifications, diagnostics, and multi-day presentation ([a871e2b](https://github.com/andrewtryder/sunsethue-macos/commit/a871e2b4786d3b31bd891f108502cdde13bbfccf))
* replace manual settings button in CommandGroup with SettingsLink to prevent duplicate menu items ([f036480](https://github.com/andrewtryder/sunsethue-macos/commit/f03648013243ce48cc6da25184edb00d56cb129a))
* resolve menu bar location list collapse and duplicate settings menu item ([d749592](https://github.com/andrewtryder/sunsethue-macos/commit/d749592f2127c579e4050cd93d7dc42e487fdca5))

## [1.1.0](https://github.com/andrewtryder/sunsethue-macos/compare/v1.0.0...v1.1.0) (2026-08-02)


### Features

* initial SunsetHue macOS app with unsigned DMG releases ([baf6b49](https://github.com/andrewtryder/sunsethue-macos/commit/baf6b49cd605ef8bb59c55b25bbb553f7afa77e8))
