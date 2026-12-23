People on a call should be able to choose whether their own camera picture is mirrored or shown as the camera captured it, so they can look at themselves whichever way feels right. What the others in the call receive stays as it is.

Please add `set_mirror_camera(db, account_id, on)`: mirrors (`True`) or does not mirror (`False`) that account's own picture. Returns nothing. `local_preview` follows it: mirrored means every row of the frame is flipped left to right.
