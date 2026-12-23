People should be able to save any block and reuse it on other pages: add a "Convert to Shared Block" button to the menu that opens on each block.

Add `convert_to_shared(db, block_id)`, which the button calls and which returns the new shared block's id, and `insert_shared(db, page_id, shared_id)`, which puts that shared block on a page and returns the new block's id.
