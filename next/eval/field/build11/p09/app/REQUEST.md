People should be able to format their chat messages with the standard Markdown syntax: **bold**, *italics*, `code`, [links](http://example.com), and reference links, where the link text goes in the sentence (`[the guide][1]`) and its address is listed on a separate line below (`[1]: http://example.com`).

Add `render_message(db, message_id)`. It returns the message body as HTML.
