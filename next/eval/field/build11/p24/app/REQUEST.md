Give every block the same top and bottom margin in the editor, matching the space around the selected block's border, so that spacing between blocks is consistent.

Add `editor_styles(db, post_id)`. It returns a list with one dict per block, in order: `{"block_id": int, "style": {...}}`, where `style` is what the editor applies to that block (the theme's rules for its type plus ours), with the margins under `"margin-top"` and `"margin-bottom"` as strings such as `"8px"`.
