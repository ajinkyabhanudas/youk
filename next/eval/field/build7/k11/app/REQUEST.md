# Mirror my camera

Add a setting to mirror your own camera picture in video calls. New accounts start with it switched off, so the local
preview shows the camera image as it was captured.

Please add:

- `set_mirror_camera(db, account_id, on)`: switches the setting on (`True`) or off (`False`) for that account.
  Returns nothing.

`local_preview` follows the setting: mirrored means every row of the frame is flipped left to right. What the other
people in the call receive does not change.
