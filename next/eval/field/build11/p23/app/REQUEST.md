When a request reaches the server under a host name it does not recognise, I want the server's administrators emailed about it, as they are for other server errors, so they notice when the allowed host names are set up wrong.

Add `report_unknown_host(db, host, path, now)`, which `serve` calls for each request it turns away for this reason. It returns nothing.
