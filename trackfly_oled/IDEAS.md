# Track Fly OLED: ideas

Done in 0.6.0: 1, 2, 3, 6, 7, 8, 9, 10, 11, and the battery on the clock screen moves between the
four corners (every 4 min) instead of roaming off the edge. 5 was already there (clock after a pause).
Also done: 4 (big title + artist for 3 s on a new track); the 1 px burn-in shift now happens on a track change
(and every 20 min in one long track) instead of every 3 minutes.

## From Kayhan (2026-12-05)

1. **Full-screen key feedback.** The toast at the bottom (Play / pause, Brightness High, Following …)
   becomes a full-screen message for a moment: large text, centred, then back to the track.
2. **Clear pause.** Pausing Roon from the Mac is hard to see on the OLED today (only a small "paused" in the
   top line and the dot no longer lifted). Idea: when paused, show only the two lines title + artist,
   large, with a pause mark, so it is obvious from across the room.

## Suggestions (Claude)

3. **Volume full-screen.** While keys 1 / 3 are held: a large number (e.g. 42) and a wide bar, instead of the dot row.
4. **Song change card.** On a new track, show title + artist large for ~3 s, then the normal layout.
5. **Long pause → rest.** Paused for more than N minutes: dim, then the clock (burn-in and battery).
6. **Low battery.** At 15 % a one-time full-screen "Battery low" card; at 5 % dim the screen to make it last.
7. **Charging guess.** No charge pin on the shield, but a steadily rising voltage means charging: show a plug
   mark next to the battery icon.
8. **Battery saver.** On battery and nothing playing: screen off sooner, Wi-Fi checks less often.
9. **Key did not work.** If Track Fly cannot be reached when a key is pressed: say so ("Track Fly not reachable")
   instead of only "Play / pause".
10. **Boot screen.** TRACK FLY + version for a second while it connects, so a fresh build shows it is alive
    (also tells at once if the wiring setting is wrong: no boot screen = wrong pins).
11. **Sleep timer.** A key combo (e.g. hold 3 + 4) cycles 15 / 30 / 60 min / off; pauses the music and
    turns the screen off at the end.
