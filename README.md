<p align="center"><img src="art/logo/logo.png" width="560" alt="Legal Tenderizer"></p>

Two raccoons broke into a vault holding exactly 1,000,000,000 bundles of cash. Every bill is numbered, so they can't spend any of it. They're feeding it to Gus instead.

**[Play it in your browser](https://nearbycoder.github.io/legal-tenderizer/#play)** · **[Download it for Windows, Mac, Linux or Android](https://github.com/nearbycoder/legal-tenderizer/releases/latest)** · **[Watch the trailer](https://nearbycoder.github.io/legal-tenderizer/#trailer)**

It's free and open source. If you enjoy it, you can [buy me a coffee](https://buymeacoffee.com/nearbycoder).

It recreates the mechanics of *Shred a Billion* with its own vault, art, text, voices and sound, and has no connection to the makers of that game.

## Controls

The game shows the right buttons for a keyboard, an Xbox controller or a touch screen, and you can switch at any time.

| Action | Keyboard and mouse | Controller |
| --- | --- | --- |
| Walk, jump, run | W A S D, Space, Shift | Left stick, A, push the stick all the way |
| Grab cash, use a tool, feed Gus | Left mouse button | Right trigger |
| The tool's special move | Right mouse button | Left trigger |
| Talk, open, use | E | X |
| Crouch | Ctrl or C | B |
| Switch tool | 1 to 5, or the mouse wheel | Bumpers |
| Upgrades | Tab | Y |
| Knacks, ledger | Q, I | D-pad up, D-pad right |
| Pause and settings | Esc | Menu |
| Navigate menus, select, go back | Arrow keys, Enter, Esc | D-pad or left stick, A, B |

In Upgrades and Knacks, move left from the first column to reach the categories. Press A to select one, then move right to browse its items.

Hold jump to use the jetpack, once you own it. The game saves by itself.

## Change the game

You need [Unity 6000.3.29f1](https://unity.com/releases/editor/archive). Open the `game` folder in Unity Hub, open `Assets/Scenes/Game.unity` and press Play. The **Legal Tenderizer** menu builds each version.

To change a model you also need [Blender 5](https://www.blender.org/download/). Every model is made by a Python script:

```sh
blender -b --factory-startup -P art/blender/gus.py
```

Then choose **Legal Tenderizer > Build Game Scene** in Unity. This makes the whole scene again, so edits made to the scene by hand are lost.

| Where | What |
| --- | --- |
| `game/Assets/Scripts/Pile` | Every bundle of cash: where it is, how it slides and how it is drawn |
| `game/Assets/Scripts/Core/Content.cs` | Every upgrade, achievement, hat and treasure |
| `game/Assets/Scripts/Dev` | The robot that plays the whole game, and the rig that filmed the trailer |
| `art/` | Scripts for the models, textures, icons, voices, sound and trailer |
| `site/` | The website |

[docs/DESIGN.md](docs/DESIGN.md) explains how it fits together.

## Release a version

Push a tag such as `v1.1` and GitHub builds every version into a draft release. Those builds don't have the recorded soundtrack, which isn't in the repository, so build on a computer that has it to include it. Unity needs a license to build, so add these secrets under **Settings > Secrets and variables > Actions**.

- `UNITY_LICENSE`: the text inside your `Unity_lic.ulf` file. The [GameCI guide](https://game.ci/docs/github/activation) shows how to get one for free.
- `UNITY_EMAIL` and `UNITY_PASSWORD`: your Unity account.

### iPhone and iPad

**Legal Tenderizer > Build > iPhone and iPad** makes an Xcode project in `Builds/iOS`. From the command line, set `LT_TEAM` to your Apple team ID and `LT_BUILD` to a new build number first:

```sh
LT_TEAM=ABCDE12345 LT_BUILD=2 Unity -batchmode -quit -buildTarget iOS -projectPath game -executeMethod LT.EditorTools.Builder.Ios
```

Archive it in Xcode and upload it to TestFlight from the Organizer. Set `LT_SIM=1` to build for the simulator instead. Phones get their own graphics level, chosen in `Core/Lite.cs`, and the same applies to phones in a browser.

### Android

**Legal Tenderizer > Build > Android** makes `Builds/Android/LegalTenderizer.apk`. Set `LT_BUILD` to a higher number for each release so phones accept it as an update. To sign it with your own key instead of Unity's debug key, also set `LT_KEYSTORE`, `LT_KEY_ALIAS` and `LT_KEYSTORE_PASS`:

```sh
LT_BUILD=2 LT_KEYSTORE=~/keys/lt.keystore LT_KEY_ALIAS=lt LT_KEYSTORE_PASS=... Unity -batchmode -quit -buildTarget Android -projectPath game -executeMethod LT.EditorTools.Builder.Android
```

Upload it to the release as `LegalTenderizer-Android.apk`, the name the website links to. Keep the key safe: Android only installs an update signed with the same key.

### Sign the Mac version

You need a **Developer ID Application** certificate, the Xcode command-line tools and [uv](https://docs.astral.sh/uv/). Extract `mac.tar` from the draft release, or build the app yourself, then run:

```sh
export MAC_SIGN_IDENTITY='Developer ID Application: Your Name (TEAMID)'
bash macos/release.sh 'Builds/LegalTenderizer.app' build/release --keychain-profile YOUR_PROFILE
```

`--keychain-profile` is the Apple sign-in you saved with `xcrun notarytool store-credentials`. Without it the game is signed but not notarized, and Macs warn people the first time they open it.

## License

The code is under the [MIT license](LICENSE). The models, textures, pictures and the music in `game/Assets/Resources/Audio` are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), so you can use them anywhere if you credit Legal Tenderizer. Some things have their own terms:

- **The recorded soundtrack** was made with [ElevenLabs](https://elevenlabs.io/terms-of-use), which allows it in the game but not as separate files, so it isn't in this repository. Without it the game plays simpler tracks. `art/audio/score.py` can record a new one.
- **Voices and sound effects** were made with [ElevenLabs](https://elevenlabs.io/terms-of-use). Use them in this game and versions of it, not as a separate sound library.
- **The logo, icon and poster** in `art/logo` were drawn by an image generator from pictures of the game.
- **Fonts and icons**: Lilita One, Nunito, Londrina Solid and Cabin are under the [Open Font License](https://openfontlicense.org), and most icons are [Phosphor](https://phosphoricons.com) (MIT).

Created in [T3 Code](https://t3.codes).
